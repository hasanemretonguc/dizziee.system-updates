#!/usr/bin/env python3
"""Run a command on a pty that only takes passwords and yes/no answers."""
import fcntl
import os
import pty
import re
import select
import signal
import sys
import termios
import tty

TOKEN = re.compile(rb"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1bP.*?\x1b\\|\x1bO.|\x1b.|.", re.S)
# What the terminal itself answers when a program asks it something.
REPLY = re.compile(rb"\x1b(\[[0-?]*[ -/]*[Rcynt]|\[\?[0-9;]*u|[\]P].+)", re.S)
# Yes/no (English and Turkish), Enter, Backspace, Ctrl+C (both encodings), plus
# digits for "pick a provider" menus and q to leave a diff pager.
ANSWERS = {bytes([c]) for c in b"yYnNeEhHqQ0123456789\r\x7f\x03"} | {b"\x1b[99;5u"}
ANSI = re.compile(rb"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
PASSWORD = re.compile(rb"password|passphrase|parola", re.I)


def asks_password(output, echo):
    """True while input is hidden and the last line on screen asks for a secret."""
    lines = [line for line in re.split(rb"[\r\n]+", ANSI.sub(b"", output)) if line.strip()]
    return not echo and bool(lines) and bool(PASSWORD.search(lines[-1]))


def filter_input(data, password):
    if password:
        return data
    return b"".join(t for t in TOKEN.findall(data) if t in ANSWERS or REPLY.fullmatch(t))


def copy_size(master):
    fcntl.ioctl(master, termios.TIOCSWINSZ, fcntl.ioctl(0, termios.TIOCGWINSZ, bytes(8)))


def main(command):
    pid, master = pty.fork()
    if pid == 0:
        os.execvp(command[0], command)
    signal.signal(signal.SIGWINCH, lambda *_: copy_size(master))
    saved = termios.tcgetattr(0)
    tty.setraw(0)
    output = b""
    try:
        copy_size(master)
        while True:
            ready = select.select([0, master], [], [])[0]
            if master in ready:
                try:
                    chunk = os.read(master, 4096)
                except OSError:
                    break
                if not chunk:
                    break
                os.write(1, chunk)
                output = (output + chunk)[-500:]
            if 0 in ready:
                data = os.read(0, 4096)
                if not data:
                    break
                echo = bool(termios.tcgetattr(master)[3] & termios.ECHO)
                os.write(master, filter_input(data, asks_password(output, echo)))
    finally:
        termios.tcsetattr(0, termios.TCSADRAIN, saved)
    return os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

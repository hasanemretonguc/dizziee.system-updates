import QtQuick
import Quickshell
import Quickshell.Wayland
import qs.Commons
import qs.Commons as Commons

// Carries the panel card over to the updater strip: a surface starts where the
// card stood, resizes into the strip's rectangle and stays there until the
// terminal has opened underneath, then fades away.
PanelWindow {
  id: root

  property rect from
  property rect to
  property real progress: 0

  function start(onScreen, fromRect, toRect) {
    exit.stop()
    screen = onScreen
    from = fromRect
    to = toRect
    progress = 0
    surface.opacity = 1
    visible = true
    enter.restart()
    // A terminal that never opens must not leave the surface behind.
    giveUp.restart()
  }

  // The terminal window is open. Hold while Hyprland slides it in under the
  // surface, then reveal it.
  function land() {
    if (!visible) return
    giveUp.stop()
    exit.restart()
  }

  function mix(a, b) { return a + (b - a) * progress }

  visible: false
  color: "transparent"
  exclusionMode: ExclusionMode.Ignore
  // Shares the panel's namespace for Omarchy's no-animation layer rule.
  WlrLayershell.namespace: "omarchy-keyboard-panel"
  WlrLayershell.layer: WlrLayer.Overlay
  WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
  // Never takes clicks.
  mask: Region {}
  anchors { top: true; bottom: true; left: true; right: true }

  Rectangle {
    id: surface
    x: root.mix(root.from.x, root.to.x)
    y: root.mix(root.from.y, root.to.y)
    width: root.mix(root.from.width, root.to.width)
    height: root.mix(root.from.height, root.to.height)
    radius: root.mix(Style.cornerRadius, 0)
    color: Qt.tint(Commons.Color.popups.background,
      Qt.alpha(Commons.Color.background, root.progress))
    border.color: Commons.Color.popups.border
    border.width: Math.round(root.mix(Math.max(1, Style.space(2)), 0))
  }

  NumberAnimation {
    id: enter
    target: root; property: "progress"; to: 1
    duration: Style.duration(320)
    easing.type: Easing.InOutCubic
  }

  SequentialAnimation {
    id: exit
    PauseAnimation { duration: Style.duration(340) }
    NumberAnimation {
      target: surface; property: "opacity"; to: 0
      duration: Style.duration(180)
    }
    ScriptAction { script: root.visible = false }
  }

  Timer {
    id: giveUp
    interval: 4000
    onTriggered: exit.restart()
  }
}

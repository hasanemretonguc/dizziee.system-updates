# SystemUpdates playbook

## genel
- Kapı: `.hangar/verify` (~2 sn, hepsini koş). qmllint tam yolla: `/usr/lib/qt6/bin/qmllint`; çıplak `qmllint` başka sürüm, çıktısız 255 verir.
- Çalışma ağacı canlı eklentidir (plugins dizinindeki sembolik bağ): kırık QML ya da yarım iş bırakma; bir sonraki kabuk açılışında çubuk onu yükler.
- Yapma: `omarchy restart shell`, Hangar'daki "Kabuğu yeniden başlat" (`systemupdates.shell`), `omarchy update`, `pacman -Syu`, `omarchy plugin update`; canlı çubuğu ve sistemi değiştirir.
- Yapma: `scripts/updater-window`'u elle çalıştırma; çubuğu opak yapar, Hyprland kuralı ekler, odak çalan Ghostty şeridi açar.
- ssh'tan kabuğa IPC için `OMARCHY_PATH=/usr/share/omarchy` ver (ssh'ta tanımsız, `omarchy-shell` onsuz düşer).
- Commit'te `(#N)` yaz ama dikkat: upstream merge'leri de `#3`, `#4`, `#5`, `#7`, `#8`, `#9`, `#12` taşıyor; fork issue'su bunlarla çakışır, makbuzdaki commit listesini kontrol et.

## hata
- Tekrar: tarayıcı için `tests/test_check_updates.py` kalıbı; `check_updates` fonksiyonlarını ve `shutil.which`'i lambda ile değiştirip geri yükler, ağ ve gerçek pacman gerekmez.
- Tekrar: ayrıştırma, bağlantı süzgeci, Update All sırası `Model.js`'te; `tests/model.test.js`'e `node --test` testi ekle.
- Tekrar: klavye süzgecinin saf fonksiyonları (`filter_input`, `asks_password`) `scripts/updater_input.py`'de, testi `tests/test_updater_input.py`.
- Kanıt: canlı tarama (~2 sn) `python3 scripts/check_updates.py | python3 -m json.tool`; checkupdates geçici db kullanır, eklenti depolarında `git fetch` yapar, `~/.cache/omarchy/dizziee.system-updates-pkgcounts.json` yazar.
- Kanıt: tarayıcı her taramada yeniden başlatılır, kabuk restart'ı gerekmez: `OMARCHY_PATH=/usr/share/omarchy omarchy-shell dizziee.system-updates refresh`, ardından `~/.cache/omarchy/dizziee.system-updates.json` içeriği.
- Kanıt: çubuğun logu `qs log --pid $(pgrep -xf "quickshell -n -p /usr/share/omarchy/shell") -t 4000 | grep -i system-updates`; tarama hatası `system-updates: scanner exited` diye düşer.
- Adım: "eski sayı" hatasında önce `~/.cache/omarchy/dizziee.system-updates.json`'a bak (çubuk ilk çizimi oradan yapar); silmeyi/düzenlemeyi kullanıcıya sor.
- Sen: `Panel.qml` / `Model.js` düzeltmesi çubukta ancak kullanıcı kabuğu yeniden başlatınca görünür.

## ozellik
- Adım: yeni kaynak = `scripts/check_updates.py` (`check_*` + `collect_repo`) + `Model.js` `KNOWN_REPO_IDS` (yoksa satır sessizce düşer) + `Panel.qml` `iconSource` + `assets/*.svg`.
- Adım: panelde yeni metin için `strings.t("...")` anahtarını `i18n/en.json`'a ekle; verify'daki i18n satırı eksikte kırmızı olur.
- Adım: yeni ayar = `manifest.json` `barWidget.schema` + `defaults`; `omarchy plugin validate .` ve README yapılandırma tablosu.
- Adım: güncelleme komutu `Panel.qml` `repoUpdateCommands`'ta üretilir (önbellekten okunmaz); değişirse README "How updates work" de güncellenir.
- Yapma: IPC `open`/`toggle` paneli kullanıcının ekranında açar; önce sor. `refresh` görünmez, serbest.
- Yapma: güncelleme akışını "deneme" için tetikleme; zararsız komutla bile kullanıcının ekranında şerit penceresi açar, önce sor.

## arayuz
- Kanıt: qmllint + i18n satırı yeşil, `Model.js` mantığı node testinde. QML'in tür/çizim denetimi yok; qmllint yalnız sözdizimi.
- Canlı çubuk eski QML'i çalıştırır; `grim` görüntüsü ancak kullanıcı kabuğu yeniden başlattıktan sonra yeni kodu gösterir.
- Adım: bitince kullanıcıdan `omarchy restart shell` iste (kendin çalıştırma), sonra `grim -g` ile çubuk/panel bölgesinin görüntüsünü al.
- Adım: panel→şerit dönüşümü `UpdaterMorph.qml`, şerit boyutu `scripts/updater-window` (`--window-width=90 --window-height=4`) ve `Panel.qml`'deki Hyprland kuralı birlikte değişir.
- Yapma: sabit renk; `Commons.Color.*` / `root.fg` kullan. Paket metadatası düz metin kalmalı (`tests/model.test.js` markup testi).
- Sen: çubukta görünüm, panel açılışı, şeride dönüşüm animasyonu, opak/şeffaf bar geçişi.

## arastirma
- Kabuk API'si (Panel, PluginRegistry, `qs.Commons`, `qs.Ui`) kaynağı: `/usr/share/omarchy/shell/`; diğer eklenti örnekleri `/usr/share/omarchy/shell/plugins/`.
- Upstream ile karşılaştırma: `git fetch upstream` + `git log master..upstream/master`; upstream'e merge/push etme.

# SubsSupportPro

**SubsSupportPro** is an all-in-one Enigma2 subtitle suite built for **OpenSource** images (OpenATV, OpenPLi, OpenViX, OpenBH, Egami, Pure2 — Python 2 & Python 3) and **DreamOS / Merlin4** images across **HD (720p)**, **FHD (1080p)**, **2K/WQHD (1440p)**, and **4K/UHD (2160p)** resolutions.

---

## Included Plugins (4-in-1 Suite)

1. **SubsSupportPro Settings**
   - General, External, Embedded, Search, and DVB Player configuration.
   - Multi-theme skin engine (`Ember`, `Arctic`, `Royal`, `Graphite`, `Aurora`, `Neon`, `Sunset`).
   - Settings Backup & Restore (`/etc/enigma2/subssupportpro/settings_backup.json`).
   - Configurable **Online Update Check** toggle in General settings.

2. **SubsSupportPro Downloader**
   - Multi-provider subtitle search (`OpenSubtitles2`, `Subdl`, `Subdl2`, `Subscene`, `Subf2m`, `Subsource`, `Ytssubs`, `Wyzie`, `Moviesubtitles`, `Justsubtitles`, `Subtitlesmora`, `Novalermora`, `LocalDrive`).
   - Supports 1st, 2nd, and 3rd preferred subtitle languages (including **Arabic**, **Albanian**, **Croatian**, **Serbian**, **English**, and 40+ languages with country flags).
   - TMDB poster & metadata scraping, smart TV/movie title normalization, and subtitle translation support.
   - Built-in **WebUI** for browser-based management.

3. **SubsSupportPro DVB Player**
   - Live broadcast external subtitle playback with real-time time sync, FPS conversion, chapter/line jumping, and channel delay memory.
   - Live subtitle styling (font family, size, color, transparency, border/shadow, dynamic/static/fixed background) with full **Arabic Unicode font** support (including `ArabicSavior` compatibility).
   - Optional Auto Text-to-Speech (TTS).

4. **SubsSupportPro SRT Editor**
   - Embedded interactive line-by-line SRT subtitle editor & batch cleaner.
   - Auto-backup (`.bak`) and instant restore.
   - Arabic subtitle cleanup (strips BiDi marks, stray symbols, optional Tashkeel/Tatweel removal).
   - Removes HTML/ASS/SSA tags, Hearing Impaired (`[Music]`, `♪`) notes, speaker labels, ads, and fixes overlapping timecodes.
   - Time shift (delay/advance), FPS conversion, and Windows-1256 / UTF-8 encoding support.

---

## Quick Installation (Recommended)

Run the following command in Telnet / SSH on **any** OpenSource or DreamOS/Merlin4 receiver. It automatically checks and installs required dependencies and downloads `main.tar.gz` from the **latest GitHub release**:

```sh
wget -qO - --no-check-certificate https://raw.githubusercontent.com/popking159/SubsSupportPro/main/myinstaller.sh | sh
```

---

## Manual Package Installation

Download the latest `.ipk` or `.deb` from the [Releases](https://github.com/popking159/SubsSupportPro/releases/latest) page:

- **OpenSource (OpenATV, OpenPLi, OpenViX, OpenBH, etc. — `.ipk`):**
  ```sh
  opkg update && opkg install --force-overwrite /tmp/enigma2-plugin-extensions-subssupportpro_*_all.ipk
  ```

- **DreamOS / Merlin4 (`.deb`):**
  ```sh
  apt-get update && dpkg -i --force-overwrite /tmp/enigma2-plugin-extensions-subssupportpro_*_all.deb || apt-get -f install -y
  ```

---

## Automated Builds & Releases

Every push to `main` automatically runs the [Build & Release SubsSupportPro Packages](.github/workflows/release.yml) workflow to:
- Read `PLUGIN_VERSION` from `src/version.py`
- Package `main.tar.gz`, `.ipk`, and `.deb`
- Publish/update the corresponding GitHub Release with full changelog and assets

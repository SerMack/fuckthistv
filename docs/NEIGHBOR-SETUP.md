# Install on your own TV

## Requirements

Use an eligible rooted LG webOS TV with Homebrew Channel and working key-based root SSH. Use macOS, Linux, or Windows with Git Bash for `deploy.sh`. The artwork helper requires Python 3 on your computer and standard OpenSSH. It never connects until you run a TV command.

Verify the exact model, firmware and internal webOS version under TV Information. Check current [webOS Homebrew rooting guidance](https://www.webosbrew.org/rooting/) and [firmware eligibility](https://cani.rootmy.tv/). Rooting happens before this installer. Check the risk and recovery guidance for the selected method. Avoid firmware downgrades and hardware modifications.

## 1. Save your baseline

Record picture and game settings, HDMI labels and app names. Make sure you can open LG Home, stream an app and use your console before starting.

From the repository root, replacing `TV_ADDRESS` with your TV's address and using a private directory outside this repository, run

```bash
python3 neighbor/tv.py backup --tv TV_ADDRESS --output ../private-tv-backup
```

First connect with `ssh root@TV_ADDRESS` and verify the TV host-key fingerprint through a trusted local method. The helper requires an already-trusted host key and never accepts a new one automatically.

The helper verifies key-based SSH, saves existing `/var/lib/tvweb` and known webOS Homebrew startup hooks, captures model/version information and validates the downloaded archive. A new TV may have no Glasshouse state. That result is recorded. Backups can contain credentials and must stay private. If Glasshouse already runs, also export its Settings backup through the dashboard. That portable settings file omits security credentials, some per-input picture/game settings and whether experimental Home takeover is enabled.

## 2. Install the service

```bash
cd server
bash deploy.sh TV_ADDRESS --no-persist
cd ..
```

Start with `--no-persist` on a fresh installation. It skips creating a boot hook. An existing boot hook remains unchanged, so this flag does not disable persistence on a previous installation. The upstream installer may fall back to insecure telnet if key-based SSH fails. Configure SSH first and keep telnet disabled. See [upstream security guidance](SECURITY.md).

Open `http://TV_ADDRESS:8080/`. Using your existing root SSH connection, edit `/var/lib/tvweb/config.json` and set `"token"` to a unique secret. Preserve every other field. Restart with `/var/lib/tvweb/tvwebctl restart`. Token is a file-only setting. Open the dashboard with `?k=YOUR_TOKEN` appended to its URL before uploading executable launcher code. Keep its value out of Git. Enter your own access token on remote clients. TV QR codes may omit it. Keep the dashboard on a trusted network, with no router port forwarding.

## 3. Import the paintings

Download the archive and its checksum from [Releases](https://github.com/SerMack/fuckthistv/releases). On macOS, verify with `shasum -a 256 -c fuckthistv-art.sha256`. On Linux, use `sha256sum -c fuckthistv-art.sha256`. On Windows, compare `Get-FileHash -Algorithm SHA256` with the published checksum. Extract the release asset beside your checkout. It contains `fuckthistv-art/` with displays, originals, glass images, thumbnails, labels and catalogue.json.

```bash
python3 neighbor/tv.py verify-art --art ../fuckthistv-art
python3 neighbor/tv.py import-art --tv TV_ADDRESS --art ../fuckthistv-art --backup ../private-art-backup
```

The importer backs up existing state before writing, checks free space and collisions, transfers display JPEGs, labels, small glass images and thumbnails, verifies SHA-256 on the TV, and shares each display between Home and screensaver using hardlinks. It refuses conflicting existing files. High-resolution source originals stay on your computer. Allow at least the display pack size plus 100 MB free on the TV. This is approximately 500 MB for this collection. Low-storage sets should use a smaller personal selection through the dashboard instead of this all-415 importer.

In the Screensaver tab, select Picture frame, your own pictures, 15 seconds, fill screen and Always for labels. Turn museum/network collections off if you want only this curated collection. Set a modest brightness and Power off after for OLED use. Keep OLED Care protections enabled.

## 4. Choose Art Home

In the Home tab, upload `launcher/index.html` as your custom launcher. Choose the uploaded launcher, then enable Glasshouse Home. Keep the stock LG Home button available. Use More apps for everything outside the favorite row. Only installed apps appear. Regional app IDs and availability can differ.

In `launcher/index.html`, the `favorites` array sets the favorite order. It includes Netflix, Prime Video, YouTube TV, YouTube, Hulu, Apple TV and Disney+. Xbox targets HDMI 2. Change the `hdmi2` special handling to your console's input if needed. All inputs remains available regardless.

## 5. Test before persistence

Check every app you use, all HDMI inputs, HDR/VRR/game mode, audio/eARC, Bluetooth remote, AirPlay/casting, sleep and wake. Leave streaming and console playback running long enough to catch interruptions. Test the screensaver clock and information controls with the physical remote. Information defaults closed and the clock defaults open. The clock symbol is hidden while the clock is expanded.

After those checks, run the installer again without `--no-persist` to create its boot hook

```bash
cd server
bash deploy.sh TV_ADDRESS
```

Enable Start on Glasshouse Home in the Home tab if the TV offers it. Keep Hide LG Home at start off if you rely on the in-app LG Home button. On webOS 9 or 11, the LG Home button can become unavailable when that control is enabled. Turn it off and restart to recover the button. The dashboard remains the recovery path. Older versions expose different controls. Do not force unavailable settings. Test an ordinary power-off/on and a cold start when you can safely interrupt viewing. A software restart alone does not prove cold-boot behavior.

Upstream updates can replace these customizations. Keep automatic Glasshouse updates off for this fork. Firmware updates can remove root or restore LG Home. Evaluate security updates against compatibility before applying them.

## Optional cleanup

Use the dashboard's supported privacy and promotion controls. Disable recommendations, automatic preview playback and unused AI/home features when offered. Hide unwanted tiles before uninstalling ordinary optional apps. Change one setting group at a time and retain its previous state.

Preserve DRM and streaming accounts, networking, Bluetooth/HID, HDMI/CEC, audio/display services, casting/AirPlay, voice/LG Account, Quick Start and OLED protections. Never delete unknown system files or broadly kill services. The custom Home has no promotional placements, but ads inside streaming services and all LG telemetry are outside any guaranteed removal claim. Physical remote faults and video input lag need separate measurements.

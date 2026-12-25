# Contributing to fuckthistv

Keep TV credentials, backups, logs, addresses and account data out of Git. Use synthetic fixtures. Keep upstream and third-party license notices.

Server code must parse as ES5 on old LG Node runtimes. QML must respect each supported QtQuick version. Test newer custom-launcher browser features separately on older TVs. Preserve stock LG Home, minimal launcher and stock screensaver recovery.

Run npm test, npm run typecheck, scripts/check-es5.py, scripts/check-screensavers.py and neighbor Python tests. Report failures and skipped coverage. Use a branch and pull request for ongoing changes. Initial publication is a fresh-history source export.

Do not contact a TV from offline tests. Real TV changes require the owner's authorization and a private backup. Preserve streaming app data, DRM, networking, Bluetooth/HID, HDMI/CEC, audio/display, casting, voice/LG Account and OLED protection. Never copy another TV's service-disable list or claim firmware recovery from application-state backups.

Current packaging and custom UI checks do not establish universal TV compatibility, physical remote performance or cold-boot behavior. Read docs/VERIFICATION.md before making such claims.

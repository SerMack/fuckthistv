# fuckthistv

A painting-filled Home screen for rooted LG webOS TVs, built on [Glasshouse](https://github.com/rorygallagher2024/glasshouse).

![LG Home and Art Home](docs/images/before-after.jpg)

Your usual streaming apps, connected inputs and an offline collection of 415 paintings. White vector app marks sit on translucent glass tiles. The screensaver has optional descriptions and a clock. Stock LG Home stays available.

## Start here

1. Check [TV compatibility](docs/OTHER-TVS.md). The source customization was exercised on an LG G4 running webOS 11.2. The neighbor installer has offline validation only. Exact firmware determines rooting eligibility.
2. Follow [installation](docs/NEIGHBOR-SETUP.md), starting with your own backup.
3. Download `fuckthistv-art.tar.gz` from [Releases](https://github.com/SerMack/fuckthistv/releases) for the complete offline art collection.
4. Keep [recovery instructions](docs/RECOVERY.md) on your computer.

The project keeps LG's existing OS and native apps. Their existing app data is left in place. Account sessions can still expire, and individual services can require sign-in again. Samsung, Google TV and Roku require a separate implementation.

## What ships

- `launcher/index.html` is the custom Art Home launcher.
- `server/` contains the customized Glasshouse service and QML painting screensaver.
- `art-catalogue.json` records sources, credits, declared licenses, dimensions and SHA-256 checksums for 415 paintings.
- `neighbor/tv.py` backs up TV state and imports checked artwork over key-based SSH.
- `test/` and `scripts/` contain offline regression and compatibility checks.

This experimental release passes 308 offline test suites. Neighbor installation and final cross-model audit concurrence remain unverified. See [release audit](docs/AUDIT.md).

See [verification and limits](docs/VERIFICATION.md), [privacy](docs/PRIVACY.md) and [licenses](THIRD-PARTY-NOTICES.md).

## Development

```bash
npm ci
npm test
npm run typecheck
python3 scripts/check-es5.py
python3 scripts/check-screensavers.py
python3 -m unittest discover -s neighbor/tests -v
```

Node dependencies are development tools. The TV service uses LG's installed Node runtime. Use ES5 for on-TV server code and QtQuick 2.4-compatible QML where required. The custom launcher has modern browser assumptions and is best suited to newer webOS TVs. Older sets need on-device testing or the built-in minimal launcher.

Changes are reversible at the application/settings layer. The backups here are not firmware images and cannot guarantee recovery from failed rooting or firmware damage.

## License

The Art Home and neighbor tooling use MIT. You can use, modify, redistribute and sell that software, including in proprietary products. Keep the copyright and license notice with substantial copies. Everyone else can use it for free, and can also sell their own versions under the same terms. No obligation to publish your modifications.

Artwork, fonts, bundled third-party code and app trademarks keep their separate rights. The optional native DTS module is GPL-2.0-only and is outside the MIT license. See [third-party notices](THIRD-PARTY-NOTICES.md). [MIT license](LICENSE).

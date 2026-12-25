# Verification and limits

## Source-TV baseline

The original customized source was exercised on an LG G4 with webOS 11.2.0. Historical captures showed Art Home, stock LG Home fallback, full screensaver clock/date and return from the screensaver. A prior source-tree run passed 307 suites. Those results describe that source and TV, not every TV or this newly packaged export.

## Packaging checks

The export includes a separately verified 415-work art collection, 1,660 JPEGs, 415 labels and a public catalogue. Checksums validate image and label bytes. JPEG metadata was stripped without re-encoding pixels. Software source, license files and original source references are retained.

TypeScript, ES5 compatibility and QML version checks passed locally. The neighbor helper passed 12 offline tests. The final full local run passed all 308 suites in 183 seconds on Node 20.20.2 with concurrency 2 and a 120-second per-suite timeout. Targeted routes, sign-in, read-token, clock, art-state and derivative-cleanup checks passed.

An earlier Node 26 run passed 307 of 308 suites in 257 seconds. Its server-boot test failed a 4-second stats-response threshold with a 4.502-second response. The cause is unresolved. An isolated Node 26 server-boot rerun passed, with slowest stats responses of 300 milliseconds or less. Initial Linux CI exposed dash rejecting multi-digit descriptor closure. A shell-capability fallback and regression checks were added. Shell regression checks pass on Debian/dash and Alpine/BusyBox ash, including closure of inherited descriptor 12. See [current CI results](https://github.com/SerMack/fuckthistv/actions/workflows/checks.yml). These local measurements do not establish physical input latency or performance on another TV.

Independent reviews identified and led to fixes for token disclosure, deployment staging, import cleanup and artwork attribution. The final review also found shell-test portability and an empty title pill for credit-only artwork. Those fixes have local checks. Cross-model concurrence on the final tree was not established. See [audit status](AUDIT.md).

Secret-scanner matches were inspected. They identified synthetic fixture tokens and LG white-balance field IDs. Narrow scanner allowlists document those exact patterns. The owner-string scan found no personal address, username, account email or owner network address. One private-key header string is a deliberately invalid rejection fixture. It contains no private key.

## Unverified hardware paths

- Neighbor installation and backup have offline validation only. Manual recovery from the backup archive is untested. No packaging helper was run against a TV.
- Physical Magic Remote clock/information toggles and radio/input reliability.
- Power-loss/cold-boot startup, which a software restart does not establish.
- Streaming and Xbox playback, HDR/VRR/eARC and long-run OLED behavior across neighbors' models.
- Every possible ad/telemetry removal or a guarantee of lower physical input latency.

Keep the stock/minimal fallback and verify the installation on each exact TV. Artwork displays are generally 3200 by 1800 or source-limited 3000 by 1688. High-resolution originals are preserved separately. They are not uniformly native 4K display copies.

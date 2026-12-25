# Release audit

Reviewed 2026-12-25. This is an experimental release of a customized Glasshouse 0.195.0 fork.

## Findings and fixes

| Finding | Status | Evidence |
| --- | --- | --- |
| Linux dash failed inherited-socket cleanup | Fixed | Wrapper tests multi-digit redirection support and uses bash when required. Regression checks cover shell arguments and inherited descriptor 12. |
| Dashboard token disclosed through caps and artwork URLs | Fixed | Token removed from those responses. Targeted token-disclosure and sign-in checks pass. |
| SSH-key changes could inherit local authentication exemptions | Fixed | Configured token, presented token and stricter Host guard are required. Targeted route checks pass. |
| A retained deployment stage could reuse an old unpack directory | Fixed | Deployment creates a fresh unpack directory. Type, checksum and failure checks remain. |
| Art-import cleanup and display hardlinks could fail | Fixed | Portable cleanup and a checksum-list hardlink loop. Offline import/conflict integration tests pass. |
| Required artwork credit could disappear on Home | Fixed | Required credits render through textContent and receive glass styling. Art-state checks pass. |
| Picture frame ignored its Fit setting | Fixed | Incoming frame inherits the configured fit value. QML checks pass. |
| Collapsed screensaver hid required attribution | Fixed | Required-credit fallback stays visible while information is collapsed. QML checks pass. |
| Homebrew guide claimed local-only initial control | Fixed | Guide discloses initial network access and token/telnet setup. |
| Bundled native GPL code lacked its full license | Fixed | GPLv2 COPYING and explicit MIT exclusion are retained. |
| Missing zsh broke installer tests on Linux | Fixed | POSIX sh remains required. Optional shells are checked only when installed. |
| Credit-only artwork rendered an empty title pill | Fixed | Empty titles are hidden. Art-state regression check added. |
| Verification implied tested manual recovery | Fixed | Manual backup recovery is explicitly untested. |
| Deployment failure message assumed a backup existed | Fixed | Message now makes that assumption conditional. |
| Failed SSH commands dumped the install script in errors | Fixed | Helper reports command exit status without printing the command. |
| Temporary directory uses the project name | Refuted | Intentional project name, no personal information. |

## Review limits

Independent reviews drove the fixes above. The fifth Claude review identified no blocking findings within its supplied excerpts, then reported the small issues listed above. Its output identifies claude-opus-5-5. It did not run tools, verify hardware or review every file. Codex review attempts included authentication/runtime failures and earlier readable findings. Those findings drove fixes, but no successful final-tree Codex concurrence was collected. Actual upstream model attribution for those passes was not established. Cross-model concurrence on the final tree was not established, and the five-iteration audit limit was reached. This release is not certified clean.

The final full local suite passed all 308 suites in 183 seconds on Node 20.20.2, concurrency 2. Targeted routes, sign-in, read-token, clock, art-state, derivative cleanup and 12 Python tests pass. TypeScript, ES5 and QML checks pass.

An earlier Node 26 run passed 307 of 308 suites in 257 seconds. The server-boot suite observed a 4.502-second stats response against a 4-second threshold. The cause is unresolved. An isolated server-boot rerun passed every phase, with slowest stats responses of 300 milliseconds or less. Every TV needs its own checks. Initial Linux CI runs exposed dash rejecting multi-digit descriptor closure. The wrapper now detects that shell behavior and uses bash where needed. The Linux regression check verifies inherited descriptor 12 is closed. The shell regression checks pass on Debian/dash and Alpine/BusyBox ash. See [current CI results](https://github.com/SerMack/fuckthistv/actions/workflows/checks.yml).

The 415-work archive has independent image/label checksums, declared source rights and sanitized metadata. A secret scan found no leaks after narrow synthetic-fixture allowlists. Owner identifiers and private deployment files were excluded. Public GitHub hosting still identifies the hosting account.

No TV was contacted during packaging. Neighbor installation, physical-remote input, ordinary power-on and cold boot, firmware recovery, streaming/Xbox playback and long-run OLED behavior remain per-device checks. Preserve stock Home fallback and follow [installation](NEIGHBOR-SETUP.md) and [recovery](RECOVERY.md).

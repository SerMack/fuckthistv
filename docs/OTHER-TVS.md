# Other TVs

| TV platform | Supported route | Limits |
| --- | --- | --- |
| LG G4 with webOS 11.2 | Root eligibility check, this service, custom launcher and QML saver | Source TV baseline. Exact firmware still matters. |
| Other rooted LG webOS TVs | Check upstream tested models, trial service without new persistence, then test every feature | Custom launcher and glass rendering need separate validation. Lower memory and storage may require fewer paintings. |
| LG webOS 2 through 4 | Start with built-in minimal Home and supported stock saver controls | Old browser APIs and QML engines can reject this custom UI. Keep an external HDMI device as the visual-art alternative. |
| LG webOS 12 or later | Confirm explicit support in current upstream release first | This customized package has no verified support. Avoid forcing experimental screensavers. |
| LG with Developer Mode only | Supported developer apps or an external HDMI device | Developer Mode does not supply this package's root Home takeover, boot hook or system screensaver integration. |
| Samsung Tizen / The Frame | Samsung's own art/ambient features or external HDMI device | This webOS service and its QML screensaver cannot install natively. |
| Sony, TCL, Hisense with Google TV / Android TV | Platform-compatible launcher/art app or external HDMI device | This package has no Android service or remote/input integration. Brand alone does not identify the OS. |
| Roku, Fire TV, VIDAA, Vizio or other systems | Supported platform apps or external HDMI device | Separate app, remote handling and startup work are required. |

An external streaming player preserves the TV's firmware and its native input path. It has its own application sessions, so initial sign-in is normally needed. This repository does not supply an Apple TV, Android TV, Tizen or Roku implementation. Paintings and their catalogue can be reused subject to the listed source rights.

## Check your LG precisely

1. Read model, firmware and internal webOS version from TV Information. LG marketing years and internal version numbers differ.
2. Check current firmware eligibility before downloading any rooting tool. A model on an upstream tested list does not prove its current firmware is rootable.
3. Test supported Home/screensaver controls on the actual set. Never copy another TV's private config or service list.
4. Keep reversible settings changes and native accounts. Use a smaller art selection if storage, decode times or remote response suffer.

[webOS Homebrew rooting guidance](https://www.webosbrew.org/rooting/), [DejaVuln guide and patch warning](https://www.webosbrew.org/guides/rooting/dejavuln/), [LG web engine versions](https://webostv.developer.lge.com/develop/specifications/web-api-and-web-engine), [upstream tested TVs](tested-tvs.md) and [Samsung TV development](https://developer.samsung.com/smarttv).

Compatibility references were checked on 2026-12-24. Some older rooting guides describe older firmware ranges. Use their current eligibility checker and the selected tool's own release notes.

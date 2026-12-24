# Where the project stands (v0.27)

This pulls together the v0.20 progress note, the release notes in [MANUAL.md](MANUAL.md), the v0.26 test report and the v0.27 code review of 23 December 2026. What the review fixed is listed at the end of the manual.

## The v0.20 list, revisited

| Item from v0.20 | Then | Now |
|---|---|---|
| Central event coordination | Done, local only | Done. Still loopback only, on purpose |
| Shared scientific data | Done, local only | Done, same limit |
| Planetary rings, asteroid belts | Done | Done. Ring sizes are illustrative |
| Full regression run | Passed (19 suites) | Passed again (32 suites) |
| Embedded Solarify generator | Blocked | Partly. `build_solarify.py` (v0.21) builds it from your own checkout. |
| Individual moon textures | Outstanding | Done in v0.21 |
| More retro instruments | Next | Done: engineering deck (v0.25), damage control and environment (v0.26) |
| Secure distributed monitors | Next | Built: SSH forwarding, check-ins and kiosk supervisor (v0.22 to v0.24) |
| Globify WebGL adapter | Outstanding | Outstanding |
| Direct MCTL world-state feed | Outstanding | Outstanding |
| Real Raspberry Pi and CRT | Outstanding | Outstanding |

## Test run

All 32 suites pass: 27 Python and 5 Node. Two are new: `regressions.py` for the v0.27 fixes, and `bridge_browser.py`, which is a real browser talking to the real bridge.

The renderer was also fuzzed with 38,475 combinations of component, size, lettering and time. Nothing threw.

Environment: Linux, Python 3.13, Node 22, Playwright 1.63.0 with its bundled Chromium linked at `/usr/bin/chromium`.

One catch. `tests/kiosk_integration.py` failed under root with a bare `AssertionError`, because the supervisor (quite rightly) refuses to run as root. It passes as an ordinary user. The test now says so instead of leaving you to guess.

The six screens of `examples/cascade-reel.json` were also played on a controlled clock and looked at. Each drill stage landed on its screen, with no page errors and no clipped text that I could see.

Run them yourself, as a normal user:

```sh
pip install playwright pillow
for f in tests/*.py; do python "$f" || echo "FAIL $f"; done
for f in tests/*.cjs; do node "$f" || echo "FAIL $f"; done
```

## Worth doing next

1. Put it on the Pi and a real screen. That's where it's meant to live.
2. Run the Solarify build from a real checkout.
3. A proper portrait layout. At the moment it letterboxes.
4. Choose a licence. The repo is public and has none for HOLO's own code, so nobody else may legally reuse it. Fine if that's what you want.

Author: TABARC-Code

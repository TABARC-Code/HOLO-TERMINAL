# Description

**HOLO//TERMINAL** is a browser-based workshop for building retro sci-fi computer displays: phosphor colours, scanlines, wireframes, and readouts that look like they matter.

You build screens, string them into a reel, then export a portable copy and leave it running on whatever old monitor you've rescued.

![Station schematic](docs/screenshots/station.jpg)

## The shape of it

The workshop and the display are one HTML file, so there's nothing to install and an export is just another file you can copy about. Everything else is optional and sits beside it.

| Piece | Job |
|---|---|
| `index.html` | Editor, renderer, and export |
| `mctl_bridge.py` | Local server for MCTL recordings, monitor lists, and live traffic |
| `monitor_deploy.py` | Reads and checks the monitor list |
| `air_feed.py` | Fetches aircraft from adsb.lol |
| `kiosk/` | Keeps a Linux or Pi display up |
| `solarify_export.cjs`, `build_solarify.py` | Two ways of bringing in Solarify systems |

## Choices worth knowing

**Offline first.** Anything that goes out to the network is off until you ask for it.

**The bridge stays on loopback.** Other computers reach it over an SSH tunnel. Putting it on the network would've been easier, and I'd have regretted it.

**Made-up things say they're made up.** Simulated panels are labelled, and missing data says `NO DATA`.

**Coordinated screens don't talk to each other.** They agree a start time and trust their clocks. No sync server to fall over.

The longer arguments are in [decisions.md](decisions.md).

## Where it's at

Working, apart from two things still to do: live MCTL world state, and a run on a real Pi with a real CRT. See [STATUS.md](STATUS.md).

## About box

> Retro sci-fi prop displays in a single HTML file: editor, screen reels, simulated engineering decks, multi-monitor kiosk playback.

Author: TABARC-Code

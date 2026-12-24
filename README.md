# HOLO//TERMINAL

Retro science-fiction computer screens for props, game tables, and that monitor in the corner doing nothing. Version 0.33.

![Orbital reconnaissance screen](docs/screenshots/orbit.jpg)

Open `index.html` in a current browser. That's it. No server, no install, no build step, which is frankly how more software ought to behave.

## Quick start

1. Open `index.html`.
2. Pick a ready-made screen, or choose **Custom composition** and drag parts about.
3. Press **Run display**. Escape or a double-click gets you back.

![The workshop, with its controls down the side](docs/screenshots/workshop.jpg)

> [!TIP]
> Want to see something happen? Press **Load project** and pick `examples/cascade-reel.json`. It's a two-minute damage-control drill: the hull gets hit, coolant goes, the power bus browns out, and you watch the habitat have a bad day.

## The screens

Seven come ready-made.

| | |
|---|---|
| ![Targeting computer](docs/screenshots/target.jpg)<br>Targeting computer | ![Communications monitor](docs/screenshots/signal.jpg)<br>Communications monitor |
| ![Sector navigation](docs/screenshots/sector.jpg)<br>Sector navigation | ![Spacecraft analysis](docs/screenshots/craft.jpg)<br>Spacecraft analysis |
| ![Station schematic](docs/screenshots/station.jpg)<br>Station schematic | ![Surface survey](docs/screenshots/terrain.jpg)<br>Surface survey |

The seventh is the orbital one at the top. And here's what you get once you start building your own:

| | |
|---|---|
| ![Orbital chart, clock and waveform](docs/screenshots/instruments.jpg)<br>`instrument-reel.json` | ![Damage control drill](docs/screenshots/damage-control.jpg)<br>`cascade-reel.json` |
| ![A painted desert planet in amber](docs/screenshots/painted-world.jpg)<br>`planet-reel.json` | |

## Screen shapes

| Output format | Size | Aspect |
|---|---|---|
| Original | 1200 × 750 | 16:10 |
| Classic | 1024 × 768 | 4:3 |
| Wide | 1920 × 1080 | 16:9 |
| Portrait | 1080 × 1920 | 9:16 |

Nothing gets stretched, so you'll see black bars. In portrait, rather a lot of them. Tick **Stack parts in portrait** and a custom screen rearranges itself down the whole height instead.

| Ready-made screen in portrait | Custom screen, stacked |
|---|---|
| <img src="docs/screenshots/portrait-preset.jpg" alt="Letterboxed portrait screen" width="300"> | <img src="docs/screenshots/portrait-stacked.jpg" alt="Stacked portrait screen" width="300"> |

## What's in here

- An editor for screens, sequences, and interruptions, with project save and single-file HTML export.
- Instruments: planets, orbits, a sensor sweep sky plot, radar, wireframe ships, segmented readouts, NOAA Kp, and a simulated engineering deck.
- Real planet positions from [Solarify](https://github.com/TABARC-Code/Solarify), and fictional systems converted from it.
- A read-only, loopback-only bridge for [MCTL](https://github.com/LiamDroog/mctl) recordings (Python 3.11+).
- Live air traffic dressed up as planetary traffic, with alien glyphs for call signs. Off until you tick it.
- Nine painted planets of my own in `planets/`, and a reel that tours eight of them.
- Managed multi-monitor playback and a Linux / Raspberry Pi kiosk supervisor.

## Examples

### A sequence

One screen per line, then how many seconds. Type it in the **Sequence** box, press **Apply sequence**, then tick **Play screen sequence**.

```text
orbit 20
signal 8
target 12
sector 15
craft 12
```

### Live air traffic

```sh
python3 mctl_bridge.py --air
```

Open the address it prints and tick **Live air traffic on planets and systems**.

### An MCTL recording

```sh
python mctl_bridge.py --db "/path/to/your/mctl-recording.sqlite"
```

Then go to `http://127.0.0.1:8765/`.

> [!CAUTION]
> The bridge only listens on your own computer, and it should stay that way. Don't put it behind a reverse proxy or forward the port to the internet.

### A shared alert rule

This is `examples/shared-event-rule.json`. Any new event puts a made-up message on screen for five seconds.

```json
{"kind":"","vehicle":"","duration":5,"message":"INCOMING SYSTEM UPDATE"}
```

### Several monitors

`examples/monitor-deployment.json` says who shows what.

```json
{
  "version": 1,
  "project": "mctl-fleet.json",
  "epoch": "2026-12-16T12:00:00Z",
  "monitors": [
    {"id": "recon", "label": "Reconnaissance", "role": "compose:s1", "offset": 0, "live": true},
    {"id": "engineering", "label": "Engineering", "role": "compose:s2", "offset": 0, "live": true},
    {"id": "navigation", "label": "Navigation", "role": "reel", "offset": 20, "live": false}
  ]
}
```

### A kiosk on a spare Pi

```sh
python3 ~/holo-terminal/kiosk/kiosk_supervisor.py --monitor survey --air \
  --deployment ~/holo-terminal/examples/planet-deployment.json
```

That needs Python 3.11+, a logged-in desktop, and Chromium. Run it as your normal user, not root.

### Projects you can load

| File in `examples/` | What you get |
|---|---|
| `cascade-reel.json` | The six-screen damage drill |
| `engineering-reel.json` | Engineering deck through four conditions |
| `instrument-reel.json` | Orbits, segmented clock, waveforms |
| `planet-reel.json` | A tour of the painted planets |
| `solarify-navigation.json` | The real Solar System, and a made-up one |
| `space-weather.json` | NOAA Kp layout, no readings in it |
| `mctl-*.json` | Layouts waiting for your own recordings |

## Notes

> [!NOTE]
> The simulated readings are labelled SIMULATED for a reason, and the orbital stuff is for looking at, not navigating by. In an ideal world I shouldn't have to say this, but frag me. People are dumb.

> [!IMPORTANT]
> MCTL recordings travel with saved projects and exports. Don't share one you meant to keep private.

> [!WARNING]
> Nothing autosaves. Use **Save project**.

## Where to read next

| File | What it's for |
|---|---|
| [DESCRIPTION.md](DESCRIPTION.md) | Why it's shaped like this |
| [MANUAL.md](MANUAL.md) | Everything, feature by feature |
| [STATUS.md](STATUS.md) | What works, and what's next |
| [decisions.md](decisions.md) | Why it's built this way |
| [CREDITS.md](CREDITS.md) | Whose work this stands on |

## Licence

MIT, so use it, change it, share it. Keep my name on it. Solarify and Globify code inside carries its own MIT notice, and [CREDITS.md](CREDITS.md) says who's who.

Author: TABARC-Code

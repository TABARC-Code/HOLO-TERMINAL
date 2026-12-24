# HOLO//TERMINAL

Retro science-fiction computer screens for props, game tables and that monitor in the corner doing nothing. Version 0.33.

Open `index.html` in a current browser. That's it. No server, no install, no build step, which is frankly how more software ought to behave.

## Quick start

1. Open `index.html`.
2. Pick a ready-made screen, or choose Custom composition and drag parts about.
3. Press **Run display**. Escape or a double-click gets you back.

For a planet with real traffic on it, run `python3 mctl_bridge.py --air` and open the address it prints, then tick **Live air traffic**.

Want to see something happen? Load `examples/cascade-reel.json`. It's a two-minute damage-control drill: hull gets hit, coolant goes, the power bus browns out and you watch the habitat have a bad day. All made up. Please don't fly anything with it.

## What's in here

- An editor for screens, sequences and interruptions, with project save and single-file HTML export.
- Instruments: planets, orbits, a sensor sweep sky plot, radar, wireframe ships, segmented readouts, NOAA Kp, and a simulated engineering deck.
- Real planet positions from [Solarify](https://github.com/TABARC-Code/Solarify), and fictional systems converted from it.
- A read-only, loopback-only bridge for [MCTL](https://github.com/LiamDroog/mctl) recordings (Python 3.11+).
- Live air traffic dressed up as planetary traffic, with alien glyphs for call signs. Off until you tick it.
- Nine painted planets of my own in `planets/`, and a reel that tours them.
- Managed multi-monitor playback and a Linux / Raspberry Pi kiosk supervisor.

## Where to read next

| File | What it's for |
|---|---|
| [DESCRIPTION.md](DESCRIPTION.md) | The short pitch |
| [MANUAL.md](MANUAL.md) | Everything, feature by feature |
| [STATUS.md](STATUS.md) | What works, and what's next |
| [decisions.md](decisions.md) | Why it's built this way |
| [CREDITS.md](CREDITS.md) | Whose work this stands on |

A fair warning: the simulated readings are labelled SIMULATED for a reason, and the orbital stuff is for looking at, not navigating by. In an ideal word should not have to say this, but frag me. People are dumb.

## Licence

MIT, so use it, change it, share it. Keep my name on it. Solarify and Globify code inside carries its own MIT notice, and [CREDITS.md](CREDITS.md) says who's who.

Author: TABARC-Code

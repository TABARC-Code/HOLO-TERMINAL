# HOLO//TERMINAL

Retro science-fiction computer screens for props, game tables, and that monitor in the corner doing nothing. Version 0.42.

![Orbital reconnaissance screen](docs/screenshots/orbit.jpg)

It's one HTML file. Open it in a current browser and you're running. There's nothing to install for the screens themselves, which is frankly how more software ought to behave.

**New to all this?** Start with [the idiot's guide](IDIOTS-GUIDE.md). It goes one click at a time.

## Contents

- [Quick start](#quick-start)
- [Put live displays on a wall](#put-live-displays-on-a-wall)
- [Set up a game table](#set-up-a-game-table)
- [Keys](#keys)
- [Add your own planet images](#add-your-own-planet-images)
- [Add your own logo](#add-your-own-logo)
- [Add background sound and alert sounds](#add-background-sound-and-alert-sounds)
- [Add other pictures and lettering](#add-other-pictures-and-lettering)
- [Save and export](#save-and-export)
- [Run it on a mini PC or several monitors](#run-it-on-a-mini-pc-or-several-monitors)
- [When something goes wrong](#when-something-goes-wrong)

## Quick start

1. Download the project and unzip it.
2. Double-click `index.html`. It opens in your browser.
3. Pick a screen under **Display**.
4. Press **Run display**.

The screen fills the window. Press Escape, or double-click, to get the controls back.

![The workshop, with its controls down the side](docs/screenshots/workshop.jpg)

> [!TIP]
> Want to see something happen? Press **Load project** and pick `examples/cascade-reel.json`. It's a two-minute damage drill.

## Put live displays on a wall

Retro control-room screens showing what's going on right now. One monitor each, or one screen that takes turns.

| Bookmark ending | Shows | Data from |
|---|---|---|
| `#wall=quakes` | Earthquakes of magnitude 2.5 and up, past day | USGS |
| `#wall=events` | Open wildfires, storms, volcanoes, ice and so on | NASA EONET |
| `#wall=sats` | Bright satellites, and the space station's next orbit | CelesTrak |
| `#wall=air` | Aircraft around the world | adsb.lol (ODbL) |
| `#wall=feed` | Quakes and events as a rolling news list | USGS, NASA EONET |
| `#wall=all` | All five, in turn | |

1. Install Python 3.11 or later on the PC driving the screens. You need an internet connection.
2. In the HOLO//TERMINAL folder, run `python3 mctl_bridge.py --world --air` (`py` instead of `python3` on Windows). Leave that window open.
3. Open `http://127.0.0.1:8765/#wall=quakes` in Chrome or Edge.
4. Press F11 for full screen, or use the `--kiosk` line under [mini PC and monitors](#run-it-on-a-mini-pc-or-several-monitors).
5. For more monitors, open a window per screen with a different ending, and drag each to its monitor.

Changing the ending in an open window does nothing until you reload it.

The address must say `127.0.0.1`. Opening `index.html` from the folder shows the screens with no data.

Give the first load a minute. The bottom of each screen says `LIVE` and how old the data is, or `STALE` if a feed has stopped answering. New quakes and events are marked `NEW` for ten minutes, with a ring that pulses on the map.

Good to know:

- Earthquakes are checked every two minutes, events every 15 minutes, and satellite orbits every three hours. Satellites and aircraft move between checks.
- Satellite positions are worked out on your PC and are approximate. Don't point a telescope with them.
- The coastlines are rough, hand-drawn outlines.
- A logo you add to a `#wall` screen is lost when the page reloads.
- These feeds are public services that can change or go down. Each one is listed in `CREDITS.md`.

## Set up a game table

Use the **Table setup** box at the top of the sidebar.

1. Under **Where are we?**, pick a ship.
2. Press **Run display**.
3. During play, press a key to change what's happening.

| Choice | What you get |
|---|---|
| Mixed display | The seven ready-made screens in turn |
| Space station | Docking, traffic, and life support |
| Imperial warship | Fleet command, gunnery, and flight deck |
| Rebel freighter | Cockpit, navigation, and engine bay |

Picking a ship replaces your screens. It asks first if you have unsaved work. It also clears any logo and sounds, so add those afterwards.

## Keys

| Key | What happens |
|---|---|
| N | All normal |
| A | Under attack |
| E | Engine failure |
| R | Reactor breach |
| 1 to 8 | A short emergency: hull, signal, proximity, reactor, intruder, life support, docking, power |
| 9 | All clear |
| 0 | Cancel the short emergency |
| M | Mute or unmute this window |
| F | Show frame timing |

Keys don't work while you're typing in a box.

## Add your own planet images

A planet image is a flat map that gets wrapped round a globe.

**What to use**

- PNG, JPEG, or WebP.
- Twice as wide as it's tall, such as 2048 by 1024 pixels.
- 25 MB or less, and no more than 32 million pixels.

The left and right edges should match. If they don't, you'll see a seam as the planet turns.

**One planet for the whole project**

1. Choose your file under **Planet map (optional)**.
2. Press **Clear planet map** to take it off again.

**A different planet on each screen**

1. Choose the screen under **Custom screen**.
2. Choose your file under **Import screen map**.
3. Repeat for the other screens.

**If the continents look squashed or stretched**

Open **How to read this map**. Pick **Equirectangular** for an ordinary 2:1 map, or **Mercator** for a web-style map. Then adjust the latitude span and polar caps.

**Spare planets**

The `planets/` folder has nine painted worlds you can use as they are. To paint your own variations:

```sh
pip install numpy pillow
python planets/make_planets.py
```

That repaints every planet in the folder. Change a seed number in the script to get a different world.

> [!CAUTION]
> The script overwrites the pictures in `planets/`. Copy any you want to keep first.

## Add your own logo

The logo sits top right on every screen.

**What to use**

- PNG, JPEG, or WebP, 10 MB or less.
- A wide shape with a transparent background looks best.

**Steps**

1. Pick your ship first.
2. Choose your file under **Our logo**.
3. Press **Remove logo** to take it off.

There are folders for your files in `themes/star-wars/`: `imperial`, `rebel`, and `station`. They're empty. No Star Wars artwork or sound comes with this project. Git ignores anything you drop in them.

The app doesn't read those folders by itself. They're just a tidy place to keep things, so you still choose each file.

## Add background sound and alert sounds

You can add two sounds to a project.

| Box | When it plays |
|---|---|
| **Background sound** | Loops for as long as the screen is up |
| **Alert sound** | Plays when an emergency appears |

**What to use**

- MP3, WAV, OGG, or M4A. MP3 is the safest bet.
- 10 MB or less for each file.
- A background loop with clean ends, so you don't hear the join.

**Steps**

1. Pick your ship first.
2. Choose a file under **Background sound**.
3. Choose a file under **Alert sound**.
4. Press **M** to mute, or **Remove sounds** to take both off.

**No sound?**

Browsers block sound until you touch the page. Click the screen once, or press any key.

With several monitors, add sounds to one screen only. Otherwise they all shout at once, slightly out of step.

Use sounds you made, or ones you're licensed to use.

## Add other pictures and lettering

**A picture inside a screen**

1. Set **Display** to **Custom composition**.
2. Under **Add component**, pick **Graphic** and press **Add**.
3. Choose your file under **Graphic (PNG/JPEG/WebP)**.
4. Drag it where you want it.

**Your own font**

Choose a TTF, OTF, or WOFF file under **Local font**.

## Save and export

> [!WARNING]
> Nothing autosaves.

| Button | What it makes |
|---|---|
| **Save project** | A `.json` file you can load and edit later |
| **Export display HTML** | A single file that opens straight into the display |
| **Save frame** | A picture of the current screen |

Your images, logo, and sounds are stored inside the saved or exported file. You don't need to copy them separately. A project can be up to 48 MB.

Because they're inside the file, don't share an export that holds artwork or sound you aren't allowed to pass on.

## Run it on a mini PC or several monitors

Any mini PC with a current browser should do.

**One screen at start-up, on Windows**

1. Export your screen and save it as `C:\holo\reel.html`.
2. Press Win+R, type `shell:startup`, and press Enter.
3. Make a shortcut in that folder with this target:

```text
"C:\Program Files\Google\Chrome\Application\chrome.exe" --kiosk --autoplay-policy=no-user-gesture-required "file:///C:/holo/reel.html"
```

The autoplay setting lets sound start without a click. Close other Chrome windows first, or Chrome may ignore it.

**Several monitors on one PC**

1. Export one file for each screen.
2. Open each file in its own window of the same browser.
3. Drag each window to its monitor and press F11.
4. Click each window once.

The emergency keys then reach every window. Separate PCs, or separate browser profiles, don't hear each other.

To keep the screens in step, use **Coordinated monitors**. [MANUAL.md](MANUAL.md) explains it.

**Night time**

Tick **Dim at night** and set the hours. Tick **Drift picture to spare the tube** if you're using an old CRT.

## When something goes wrong

| What you see | Try this |
|---|---|
| Black bars round the picture | Change **Output format** to match your monitor |
| Emergency keys do nothing | Click the screen once, so the window has focus |
| Only one monitor reacts | Use one browser and one profile for all of them |
| A picture won't load | Check it's PNG, JPEG, or WebP, and under the size limit |
| Exceeds 48 MB | Use smaller pictures or shorter sounds |
| Planet has a seam | Use a map whose left and right edges match |

## Screen shapes

| Output format | Size | Aspect |
|---|---|---|
| Original | 1200 × 750 | 16:10 |
| Classic | 1024 × 768 | 4:3 |
| Wide | 1920 × 1080 | 16:9 |
| Portrait | 1080 × 1920 | 9:16 |

Nothing gets stretched. In portrait, tick **Stack parts in portrait** and a custom screen rearranges itself down the whole height.

| Ready-made screen in portrait | Custom screen, stacked |
|---|---|
| <img src="docs/screenshots/portrait-preset.jpg" alt="Letterboxed portrait screen" width="300"> | <img src="docs/screenshots/portrait-stacked.jpg" alt="Stacked portrait screen" width="300"> |

## The screens

| | |
|---|---|
| ![Targeting computer](docs/screenshots/target.jpg)<br>Targeting computer | ![Communications monitor](docs/screenshots/signal.jpg)<br>Communications monitor |
| ![Sector navigation](docs/screenshots/sector.jpg)<br>Sector navigation | ![Spacecraft analysis](docs/screenshots/craft.jpg)<br>Spacecraft analysis |
| ![Station schematic](docs/screenshots/station.jpg)<br>Station schematic | ![Surface survey](docs/screenshots/terrain.jpg)<br>Surface survey |
| ![Orbital chart, clock and waveform](docs/screenshots/instruments.jpg)<br>`instrument-reel.json` | ![Damage control drill](docs/screenshots/damage-control.jpg)<br>`cascade-reel.json` |
| ![A painted desert planet in amber](docs/screenshots/painted-world.jpg)<br>`planet-reel.json` | |

## The clever extras

The wall above and these all need Python 3.11 or later.

**Live air traffic**, shown as planetary traffic:

```sh
python3 mctl_bridge.py --air
```

Open the address it prints and tick **Live air traffic on planets and systems**.

**An [MCTL](https://github.com/LiamDroog/mctl) recording**:

```sh
python3 mctl_bridge.py --db "/path/to/your/mctl-recording.sqlite"
```

Then go to `http://127.0.0.1:8765/`.

> [!CAUTION]
> The bridge only listens on your own computer. Don't put it behind a reverse proxy or forward the port to the internet.

**A kiosk on a spare Raspberry Pi**, run as your normal user:

```sh
python3 ~/holo-terminal/kiosk/kiosk_supervisor.py --monitor survey --air \
  --deployment ~/holo-terminal/examples/planet-deployment.json
```

## Changing the code

The source lives in `src/`. Edit there, then rebuild and test:

```sh
python3 build.py
python3 run_tests.py
```

Don't edit `index.html` by hand. The next build overwrites it. The tests need Playwright, Node, and Chromium at `/usr/bin/chromium`.

## Notes

> [!NOTE]
> The simulated readings are labelled SIMULATED for a reason, and the orbital stuff is for looking at, not navigating by. In an ideal world I shouldn't have to say this, but frag me. People are dumb.

> [!IMPORTANT]
> MCTL recordings travel with saved projects and exports. Don't share one you meant to keep private.

## Where to read next

| File | What it's for |
|---|---|
| [IDIOTS-GUIDE.md](IDIOTS-GUIDE.md) | Setting up, one click at a time |
| [DESCRIPTION.md](DESCRIPTION.md) | Why it's shaped like this |
| [MANUAL.md](MANUAL.md) | Everything, feature by feature |
| [STATUS.md](STATUS.md) | What works, and what's next |
| [decisions.md](decisions.md) | Decisions, one line each |
| [CREDITS.md](CREDITS.md) | Whose work this stands on |

## Licence

MIT, so use it, change it, share it. Keep my name on it. Solarify and Globify code inside carries its own MIT notice, and [CREDITS.md](CREDITS.md) says who's who.

**Franchise logos, art and sounds.** None are shipped with HOLO//TERMINAL. Anything you add, Star Wars or otherwise, stays the property of its owner. Showing it in a shop or other business counts as commercial use, so check you're allowed to first.

**Live data.** Each feed has its own terms. adsb.lol data is under the Open Database Licence, and all sources are listed in `CREDITS.md`. Check the terms before relying on them in a business.

Author: TABARC-Code

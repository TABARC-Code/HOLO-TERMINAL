# HOLO//TERMINAL 0.33

The long version. If you just want to see something move, open `index.html`, pick a screen and press **Run display**. Escape or a double-click brings the workshop back.

It all runs in the browser, offline. The only thing that needs installing is Python 3.11 or newer, and only if you want the MCTL bridge or the kiosk.

There are seven ready-made screens: orbital reconnaissance, targeting, signals, sector navigation, spacecraft analysis, station schematic and surface survey. Or pick Custom composition and make your own. You can set the phosphor colour, the lettering and how fast things spin.

## Building a screen

Add parts from the list: planets, waveforms, text, radar, graphics, spacecraft, stations, surface contours, targeting reticles, technical symbols, segmented instruments, orbital systems or NOAA space-weather plots. Then drag them about.

The size slider keeps a part's shape. Arrow keys nudge it two pixels, or ten with Shift.

Every graphic and every part's font has its own slot. Planet map sets the map for your planets, and Display lettering sets the main font. If a part's set to Imported lettering but hasn't got a font, it borrows the main imported one, then falls back to monospace. The editor itself stays in English.

## More than one screen

You can have 20 custom screens in a project, with 40 parts on each. There's a picker, a name box, and buttons for New, Duplicate and Delete.

Duplicates share their images and fonts until you change one. Each screen can have its own phosphor, object name, lettering and planet map, or no map at all. The output format, CRT effects and main imported font belong to the whole project. Switch a screen's map to Wireframe only or Project default and it lets go of its own map, and anything nobody's using gets binned.

Each screen has a code, like `compose:s1`. Use that in a sequence and you can rename the screen as often as you like. Plain `compose` means whichever custom screen is selected, same as it always did.

You can't delete a screen that a sequence or interruption still uses. Take it out of there first.

## Technical symbols

Navigation beacon, docking port, power core, warning marker, signal relay or identification emblem. Rotate symbol turns it slowly. Leave it off for a plain label.

They're original shapes, not somebody's film insignia. Got your own artwork? Import it as a graphic.

## Running a sequence

One screen per line, then how many seconds:

```text
orbit 20
compose:s1 30
signal 8
target 12
sector 15
craft 12
station 10
terrain 15
```

Press Apply sequence, then tick Play screen sequence. It loops until you stop it. Repeats are fine, and each entry can last 1 to 600 seconds. You'll need to stop playback before you can edit.

Screens can cut, fade in or flash black between entries.

You can break in on it too. Say, five seconds of warning after every 60 seconds of reel. The interruption can be a warning, a communications screen or one of your own, and then the reel carries on where it left off. The warning's made up and labelled as simulated. It isn't wired to any real alert feed.

## Saving and moving displays

**Save project** gives you a JSON file with everything in it, pictures and fonts included. Old projects still load, right back to version 1, though versions 1 and 2 never saved imported assets.

**Export display HTML** gives you one file that opens straight into the display. Browsers won't go properly fullscreen without a click, so you may need to press Run display.

**Save frame** gives you a PNG.

A project can be up to 48 MB with 64 assets. Pictures need to be PNG, JPEG or WebP. Fonts can be TTF, OTF, WOFF or WOFF2. No fonts come with it, and the vector lettering doesn't need one. Only share fonts and pictures you're allowed to share.

The telemetry and the fictional orbits are simulated. The UTC clock is just your computer's clock. The planet drawing is my own code, not Globify's.

## Screen formats and CRT effects

Everything's drawn at 1200 × 750, then fitted to the size you pick: native, 1024 × 768 (4:3), 1920 × 1080 (16:9) or 1080 × 1920 (portrait). Nothing gets stretched, so you'll see black bars, and rather a lot of them in portrait. PNGs come out at the size you picked.

Phosphor persistence leaves a trail behind moving lines. Zero is crisp. The beam adds a bright band that drifts down the screen, which is an effect, not a proper simulation of a beam drawing lines. Scanlines and glow have their own controls.

The ship and station really do turn in 3D. The surface survey is an invented height map. All three are original.

## Tests

They're in [STATUS.md](STATUS.md), with how to run them. Most sections below name their own test too.

## Spacecraft and moving insignia (0.7)

Add a Spacecraft and pick a fighter, shuttle or freighter. Speed and tilt belong to that part, and zero speed holds it still. Trace wireframe strokes draws the hull line by line over a dim outline. That one only works on Spacecraft parts, not the ready-made screen.

You can bring your own ship as well. `examples/hull.json` is a small one to copy. Points are `[x,y,z]`, each from -1 to 1, and edges are pairs of point numbers, counting from zero. You get 2–256 points, 1–512 edges and 128 KB.

The mesh lives inside the project. Pick a preset and it's replaced, so keep your original file.

Imported pictures can sit still, rotate, reveal with a scan or slowly light up. It's a slow fade, not a strobe. Each has its own speed, and see-through PNGs work nicely for insignia.

Test: `python tests/models.py`

## Instruments and orbital charts (0.8)

**Dot matrix** is a built-in 5 × 7 alphabet. No font file needed. If it doesn't know a character you'll get a question mark.

**Segmented instrument** shows a fixed value, a made-up signal, a made-up counter or the UTC clock. The dimmer sets how much the unlit segments show. Fixed values take digits, minus, decimal points, colons and spaces, up to 12 characters. What it's showing is labelled underneath.

**Orbital system** gives you up to eight made-up bodies. The same seed always gives the same system. Set the speed to zero to freeze it, and choose whether you want stars and labels. It's a diagram, not physics, and nothing's being tracked.

Load `examples/instrument-reel.json` to see the lot over three screens.

### Fonts worth a look

- [FT Aurebesh](https://fontesk.com/ft-aurebesh-font/) ([designer’s announcement](https://www.behance.net/gallery/169610961/FT-Aurebesh)): SIL Open Font Licence.
- [VT323](https://fonts.google.com/specimen/VT323) ([author’s source and licence](https://github.com/phoikoi/VT323)): SIL OFL 1.1.
- [Share Tech Mono](https://fonts.google.com/specimen/Share+Tech+Mono) ([OFL notice](https://github.com/google/fonts/blob/main/ofl/sharetechmono/OFL.txt)): SIL OFL.

Download one, then load it with the font picker. If you share a project with a font inside, keep its copyright and licence notice with it. The display never contacts those sites.

Test: `python tests/instruments.py`

## Planet textures and space weather (0.9)

Use a map that's twice as wide as it's tall (2:1 equirectangular). It wraps round the globe properly, squashing at the poles as it should, with the wireframe on top. The globe's drawn at 128, 192 or 256 pixels, which is plenty for a prop and hopeless for cartography.

**Space weather (Kp)** plots real numbers from NOAA: how stirred up Earth's magnetic field is, on a scale of 0 to 9. It's their three-hour estimate, refreshed every minute. It's about Earth, whatever planet you've drawn next to it. You'll see the source, the time in UTC and how old it is, and it keeps up to 180 readings.

- [NOAA product notes](https://www.spaceweather.gov/products/planetary-k-index)
- [Minute-resolution estimate JSON](https://services.swpc.noaa.gov/json/planetary_k_index_1m.json)

Refresh Kp fetches it once. You can also have it check every five minutes, or download the JSON and import it, which is handy if your network or browser blocks NOAA. The label on an import says where the file came from. It can't tell you if somebody's fiddled with it.

If a refresh fails you keep the last reading. Anything over 15 minutes old says it's stale, and anything more than a minute in the future gets flagged. No data says NO DATA. It won't make one up.

Saved projects and exports carry the last reading, but they don't start fetching by themselves. Turn that back on in the editor. Clear Kp wipes the reading and stops the checking. All your screens share the one reading.

`examples/space-weather.json` is a layout to start from, with no readings in it.

Test: `python tests/spaceweather.py`

## MCTL recordings (0.10)

[MCTL](https://github.com/LiamDroog/mctl) is LiamDroog's mission-control app, written in Rust and GPL-3.0-or-later. HOLO reads the files it exports. None of its code is in here, and HOLO won't install or start it for you. Full credit's in `CREDITS.md`.

Run MCTL with recording switched on, then export a short stretch. Change the dates to suit:

```sh
mctl export state --from 2026-12-14T21:00:00 --to 2026-12-14T21:10:00 --out state.csv
mctl export telemetry --from 2026-12-14T21:00:00 --to 2026-12-14T21:10:00 --out telemetry.csv
mctl export events --from 2026-12-14T21:00:00 --to 2026-12-14T21:10:00 --out events.csv
```

Import them one at a time. Each file only replaces its own table. The limit's 4 MiB and 12,000 rows, so if it grumbles, export less. Clear MCTL records empties all three.

**Recordings travel with saved projects and exports.** Don't share one you meant to keep private.

Then add an MCTL recorded data part, pick an instrument and type a vehicle (`iss`, say) or a telemetry ID. It'll suggest the ones it found. Leave the event target blank to see every vehicle. The source filter picks one particular track, otherwise you get the newest. An alias is only a label, so the real ID stays put. Make the part big enough to fit its labels.

- **Trajectory:** the recorded XY path, with distance in km and speed in km/s. It's not a ground track or a prediction, and it won't join up points from different sources or frames. Up to 180 recent points.
- **Telemetry:** the latest value and up to 180 recent numbers. The export doesn't give units, so neither does HOLO.
- **Events:** the last five, with their vehicles. Whatever's in the payload is kept as data and never run.

HOLO can't prove where a CSV came from. It just shows you what's in it.

`examples/mctl-reel.json` is a two-screen layout. Load it, import your files and pick your telemetry item.

Test: `python tests/mctl.py`, which uses made-up data.

## The local MCTL bridge (0.11)

Sick of exporting files? The bridge reads MCTL's recording database directly. Turn recording on in MCTL, then find the database in its config or data folder. You want the database itself, not the WAL or SHM file next to it.

```sh
python mctl_bridge.py --db "/path/to/your/mctl-recording.sqlite"
```

Open `http://127.0.0.1:8765/` on the same computer. Press Refresh recording, or tick the box to check every ten seconds. Ctrl+C stops it, and `--port` changes the port.

It's careful on purpose:

- It only listens on `127.0.0.1`, so nothing else on your network can see it.
- The database is opened read-only (`mode=ro` and `query_only`). There's nothing in it that can write or run commands.
- It checks the Host and Origin headers, leaves CORS off and won't hand out random files. It serves the workshop and `GET /api/mctl/v1/snapshot`.

Other programs on your own computer can still reach it. **Don't put it behind a reverse proxy or forward the port to the internet.**

You get the newest 4,000 state rows, 4,000 telemetry rows and 200 events, up to 4 MiB. Too big, or a table missing, and it says no. Nothing's filled in or smoothed over. Each reading shows its source, frame, quality, time and age, and goes stale after two minutes. A refresh that works only means the bridge answered. The data could still be old.

If a refresh fails, the last good data stays up. Loading a project, importing a CSV or clearing the records stops the checking. Exports hold a snapshot and don't go looking for more.

It reads the recording, not MCTL's live world state.

Test: `python tests/bridge.py`

## Earth-orbit contacts and event interruptions (0.12)

Two more MCTL instruments. **Planetary contacts** puts the craft on a turning globe, and you only see it when it's on your side. **Ground track** is the flat map, with the line broken at the date line. Both show up to 180 recorded points from one source, and neither guesses what happened in between.

It's the point on Earth underneath the craft, roughly. ITRF positions are used as they are. GCRF ones get turned by an approximate sidereal time, treating UTC as UT1 ([USNO explains it](https://aa.usno.navy.mil/faq/GAST)), and precession, nutation and polar motion are left out. Anything outside 6,300–100,000 km, or in a frame it doesn't know, gets turned away.

So it's a prop. Don't navigate with it. An Earth map gives you a rough idea of where things are, and any other map is just decoration.

**Events can interrupt the reel.** Start the bridge, start the sequence, then tick the new event box. You can narrow it to one kind of event or one vehicle, as long as you match the text exactly.

- The first refresh only takes stock, so old events don't set it off.
- After that, a new event under two minutes old puts up an alert for 1–15 seconds, at most once every 30 seconds.
- Events that turn up during an alert or its cooldown are dropped, not queued.
- The reel waits, then carries on.

The alert shows the kind, the vehicle and the UTC time. It isn't an official warning about anything.

The rule's saved with your project, but switching it on isn't. Loading, clearing or importing switches it off, and exports never start it.

`examples/mctl-contacts.json` has two layouts.

Test: `python tests/contacts.py`

## Lots of contacts, and prop messages (0.13)

Planetary contacts and Ground track can follow eight craft at once. Put one ID on each line, with a made-up name after a bar if you fancy:

```text
iss | TRANSPORT 01
hubble | SURVEY 02
tiangong | STATION 03
```

Use the IDs from your own MCTL. Leave the box blank to go back to one vehicle. The source filter covers all of them, but each craft keeps its own track. They're numbered, with a legend. Stale and future ones are dimmed and labelled, and missing ones say NO DATA. If the legend's eating the map, make the part bigger.

The event rule can also carry a message of your own, up to 48 characters. It gets a PROP label so nobody mistakes it for the real thing.

`examples/mctl-fleet.json` has two big charts ready to go.

Test: `python tests/roster.py`

## Deep space (0.14)

Pick **Deep space / Earth-centred GCRF** on an MCTL part and type an ID, or a list of them. `examples/mctl-deep-space.json` is already set up for Voyager 1 (`voyager-1`), Voyager 2 (`voyager-2`) and New Horizons (`new-horizons`). Those are MCTL's usual IDs. You'll need the bridge or a state CSV to see anything.

You get two views, XY and XZ, on the same AU scale with Earth in the middle. The scale rounds up in 1/2/5/10 steps so everything fits. The legend gives the distance in AU, the speed in km/s if it's known, and how many hours light takes to get there (R/C). That's worked out from distance, not a measured radio delay.

Anything nearer than 100,000 km belongs on the Earth-orbit instruments. It only uses GCRF records, one source per craft. If the newest record's no good it says so, rather than quietly showing you an older one. No predictions either. On a small part, the list wins and the plot gives way.

There's no Sun or planets on this one, because the recording doesn't include them. MCTL keeps its Sun-centred data somewhere else (`DeepView` and `TrackPoint`). For the Sun and planets, see the next bit.

Test: `python tests/deep_space.py`

## Solarify navigation (0.15)

**Solarify navigation / real planets** draws the eight planets and their orbits, looking down on the Sun. Use the time now, or any date from 1800-01-01 to 2050-01-01.

Linear spacing is true to scale. Compressed squeezes the outer planets in so you can actually see the inner ones. The dots aren't to scale.

The orbit maths comes from [Solarify](https://github.com/TABARC-Code/Solarify), my other project, under the MIT licence. It's in `vendor/solarify` with its licence, and it's built into the HTML so it works offline. The numbers are [NASA JPL's](https://ssd.jpl.nasa.gov/planets/approx_pos.html). Two small cheats: UTC stands in for ephemeris time, and Earth is really the balance point between Earth and the Moon.

Turn on **MCTL deep-space contacts** to add Voyager 1, Voyager 2 and New Horizons from your recording. Each one's placed using where Earth was at the time of that record. It's close enough for a prop, but it isn't MCTL's own precise answer. With a fixed date they're hidden, since they'd be in the wrong place. Give the part some room, or the labels won't fit.

`examples/solarify-navigation.json` swaps between the real system and a made-up one.

Test: `python tests/solarify.py`

## Solarify's made-up systems (0.16)

Build a system in Solarify and save the project. Then, with Node.js 18+ and your own copy of Solarify (it needs `src/system.js` and `src/tables.js`):

```sh
node solarify_export.cjs /path/to/Solarify my-project.json my-system.json
```

The last name has to be a new file. Your project isn't touched, nothing's downloaded, and nothing inside the project gets run. Solarify's own code does get run though, so only point it at a copy you trust.

Now add a **Solarify fictional system** in HOLO and pick the new file. Choose a body to see its radius, gravity, temperature, pressure, moons and rings, where Solarify knows them. You can set the spacing, the day and how many days pass each second. Zero stops the clock. Double stars and belts come across too.

The habitable zone's a rough model. The whole thing's clearly marked as fiction, and real MCTL craft never show up on it. For the real Solar System, use Solarify navigation.

The system's saved inside your project and your exports. `examples/fictional-test-system.json` is one I made up for testing, not something Solarify built.

Tests: `node tests/solarify_export.cjs` and `python tests/fiction.py`

## Moon orbits and body surfaces (0.17)

The same command now brings across each moon, plus any map you gave a star, planet or moon. Pictures need to be PNG, JPEG or WebP, and yours to use.

Pick a body, then choose under Survey view:

- **Local moon orbits** puts the planet in the middle, with distances to scale in kilometres. The dots aren't. The orbits are circles, because that's how Solarify does it.
- **Body surface** puts that body's own map on the globe. No map, no problem, you get a wireframe. It won't borrow some other planet's.

Older version 1 files still open, but they only know how many moons there are.

The importer turns away duplicate or unknown bodies, and pictures that point at a website. Maps count towards the usual project limits, and travel with your saves and exports.

Try `examples/fictional-moons-test.json`. Two moons, entirely made up.

## Stars and travel (0.18)

Two more views for made-up systems.

**Stellar classification** needs a star. You get its type, temperature, brightness, mass, radius and lifetime, plus the system's age and habitable zone. Older files won't have all that, and the gaps say `NO DATA`. Files are now version 3, and versions 1 and 2 still open.

**Interplanetary travel** needs two different planets. It shows how far apart they are in AU, how long light takes, and how long you'd take at a steady 1 g, flipping halfway to slow down.

There's a Hohmann transfer too, but it's a rough one. It pretends both orbits are flat circles and ignores where the planets are, and what it costs to leave one and stop at the other. It's switched off for double stars, stars with no known mass, and planets at the same distance. Not a flight plan, then.

Try `examples/fictional-travel-test.json`. Pick TEST STAR for the first view, or TEST WORLD and TEST MARS for the second. Set days and speed to zero to see where everything starts. Your choices are saved from project version 18 on.

Test: `python tests/travel.py`

## Coordinated monitors (0.19)

Several screens, all in step, with no network between them. They simply agree on a start time.

Load the same project on each one and make sure their clocks are right. Open **Coordinated monitors** in the sidebar and type the same UTC start on all of them, like `2026-12-16T12:00:00Z`. Or press **Use next UTC minute** on the first and copy that to the rest. Then give each one a job:

- **Shared reel** plays the sequence and its interruptions. An offset of 0 to 36,000 whole seconds staggers it. Give two screens the same offset and they'll show the same thing.
- **One screen** stays put. Its animations still run on the shared clock.

Press **Start coordinated playback**, then **Run display**. It holds at zero until the start time, so with a fade or black flash the reel can sit dark until then. If a window falls behind, it catches up.

Leave the project alone while it's running. Change the reel or its interruptions and that window drops out. Change a computer's clock and the picture jumps. It's as good as your clocks are, so don't expect frame-perfect.

**Export this monitor HTML** makes a file for that one screen, with its job and start time inside. Open it and it goes. Make one per screen. Esc or a double-click gets you back to the editor, and Stop ends it. Ordinary saves and exports never start this by themselves, and no export goes fetching data.

Local event interruptions are off while screens are in step, because each would react at a different moment and they'd drift apart. The bridge has a shared version, coming up next. Scheduled ones still work. If your screens need the same data, give each the same snapshot.

Tests: `node tests/monitor_clock.cjs` and `python tests/monitors.py`

## Shared data and alerts (0.20)

For several displays running off one PC. The bridge now reads the recording once a second at most and shares it round, so ten windows don't mean ten times the work. It's still local and read-only.

To have alerts land on every screen together, give the bridge a rule:

```bash
python mctl_bridge.py --db /path/to/recording.sqlite --event-rule examples/shared-event-rule.json
```

The example goes off for any new event and shows a made-up message for five seconds. It's **not** a real flight warning. A rule has four parts: `kind`, `vehicle`, `duration` (1–15 whole seconds) and `message` (up to 48 characters). Leave `kind` and `vehicle` empty to match anything, or use the exact text from the recording. No rule, no shared alerts, but the shared data still works.

On each screen, open the bridge page, load the same project, set the same start and pick a job. Start coordinated playback, then tick **Shared bridge alerts and data (local server)** before you run the display.

Each window checks every two seconds. The first look only takes stock. After that, a new event under two minutes old books an alert three seconds ahead, so everyone's ready for it. Then there's a 30-second rest.

The reel's clock keeps going underneath, so screens come back to wherever they ought to be by now. If the bridge goes quiet, you keep the last good data and the alert still ends on time. A slow window might miss some of it.

Stopping playback or loading a project switches this off. Saves and exports never switch it on.

This version also draws asteroid belts with both edges, and rings on planets that have them. The ring sizes and tilt are for looks.

Tests: `python tests/shared_feed.py` and `python tests/shared_monitors.py`

## Solarify projects straight in (0.21)

Don't want to convert files? Build a version of the workshop with Solarify's generator inside:

```sh
python build_solarify.py /path/to/Solarify holo-with-solarify.html
```

Same warning as before: it's real code, so only use a copy you trust. The output name has to be new. It packs in `src/tables.js`, `src/system.js`, the MIT notice and SHA-256 fingerprints, and it doesn't download anything.

Open the result, add a Solarify fictional system and import your custom project as it is. It won't take a real Solar System project. That's what Solarify navigation's for. The ordinary `index.html` still takes converted files, and the converter's still here.

Moon maps work both ways round now. Pick **Body surface** first, then the moon. Leave that view and you're back on its planet.

**Planetary diagnostics** is new too: radius, gravity, temperature, pressure, orbit, moons and rings. Escape speed's worked out from the radius and gravity, assuming a nice round ball. What isn't known stays blank.

## Managed monitors (0.22)

One controller, up to 32 named displays. You keep a list of who shows what, and each screen just opens its own address.

1. Save your project. Copy `examples/monitor-deployment.json` and set the project path, start time, IDs and jobs. The path's relative to that file, or absolute. The start has to be a whole second in UTC, from 2000 to 2099. Use codes like `compose:s1` for your own screens. `reel` uses its offset, and fixed screens ignore it.
2. Start the bridge with it:

```sh
python mctl_bridge.py --db /path/to/recording.sqlite --deployment examples/monitor-deployment.json --event-rule examples/shared-event-rule.json
```

3. Open `http://127.0.0.1:8765/monitors` for the list, and click a monitor. Or send a kiosk straight to `http://127.0.0.1:8765/monitor/recon`, with your own ID in place of `recon`. Set `live: true` and that screen gets the shared recording as well. The ordinary workshop and exported files still wait to be asked.
4. Changed your mind? Edit the file. Running displays pick it up by themselves.

Keep everyone's clock right with the usual time service. Nobody can change the setup from a browser, and fullscreen is still up to you or your kiosk.

If the bridge drops out, screens that are already loaded carry on with what they've got.

### Screens on other computers

The bridge doesn't go on the network, and I'd like to keep it that way. Use SSH instead. Run this **on the display computer**, with your own account and host in place of `displayuser@controller`:

```sh
ssh -NT -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ForwardAgent=no -L 127.0.0.1:8765:127.0.0.1:8765 displayuser@controller
```

Then open the same `127.0.0.1` address on the display. Use the same port number at both ends, because the bridge checks.

Please do the boring bits properly:

- Check the controller's host key before you accept it, and never switch that check off.
- Give it its own SSH account and key that can't do much else.
- On the controller, limit forwarding to the bridge (`AllowTcpForwarding local`, `PermitOpen 127.0.0.1:8765`) and turn off agent and X11 forwarding.

You don't need to open a port on your network or your router.

**Who can see it:** anyone who can use either computer can read the project and the recording through that port. Monitor IDs are names, not passwords. Don't do this on machines you share with people you don't trust. The bridge takes 48 requests at once and gives up on a stalled one after ten seconds, which keeps things tidy but won't stop an attack.

## Check-ins and live updates (0.23)

Managed screens say hello about every five seconds, even if they aren't using the recording. The `/monitors` page refreshes every ten and shows how they're doing:

| State | Meaning |
|---|---|
| Not seen | Hasn't checked in since the controller started, or since you added it |
| Checking in | Heard from it less than 20 seconds ago |
| Late | 20–59 seconds ago |
| Not responding | 60 seconds or more |
| Previous revision | Still on an older version of your setup |

Exports and the ordinary workshop never check in.

It only tells you the browser's talking. It can't tell you the screen's on, or that the recording's fresh. The list's kept in memory, so restarting the controller clears it, and two browsers with the same ID look like one.

**Updates.** Change the project or the list and the controller notices, looking at most every three seconds. If the new version's broken it keeps the old one and shows a warning. Save by swapping the whole file if your editor can, so it never catches one half-written. Each version gets a SHA-256 fingerprint, so everyone knows which one they're on.

Each screen checks the new project before using it, then changes over without reloading. If it doesn't like it, the old one stays up. Take a monitor off the list and its screen won't go dark. It keeps showing the last thing it had until you close it.

Want to edit on a managed screen? Press Esc first. Updates wait while you're in the workshop, and playback has to be running to get them. Save your changes somewhere else, because the controller's copy wins when you go back.

You still need to restart the bridge to change the event rule.

## Leaving it running: the kiosk (0.24)

For a spare Linux box or a Raspberry Pi that does nothing but show one screen. It needs Python 3.11+, a desktop that's logged in, and Chromium. The kiosk supervisor opens your display, keeps an eye on it and brings it back if it falls over.

### One box doing the lot

If the screen's on its own, the supervisor can run the bridge for you, live traffic and all:

```sh
python3 ~/holo-terminal/kiosk/kiosk_supervisor.py --monitor survey --air \
  --deployment ~/holo-terminal/examples/planet-deployment.json
```

That's the planet reel, straight out of the box. Point `--deployment` at your own monitor list for your own screens, add `--db` for an MCTL recording, and tick **Live air traffic** in the project before you save it, or there won't be any. If the bridge dies it's restarted after a minute, and it's shut down along with the supervisor. For it to start by itself, use `kiosk/holo-kiosk-planets.desktop.example`, edited as in step 4, and skip the tunnel.

### 1. The controller

Run the bridge with your monitor list, as above. Everything's still managed from there.

### 2. The display computer

Copy this folder to the home directory of whoever's logged in. If the controller's another machine, set up the SSH tunnel first. Check you can open `http://127.0.0.1:8765/monitors`, then:

```sh
python3 ~/holo-terminal/kiosk/kiosk_supervisor.py --monitor navigation \
  --fallback ~/holo-terminal/kiosk/standby.html
```

Swap `navigation` for your own monitor's ID. Add `--port` if you changed it. It looks for Chromium, then Chromium Browser, then Google Chrome, or you can point it at one with `--browser`.

Run it as the normal desktop user, not root. It leaves your resolution, rotation, power settings and login alone.

The standby page is just a message. You could use one of your own exports instead, as long as you trust the file. With no `--fallback` it waits, and doesn't open anything until the controller's ready.

### 3. What it does

- **Starting up:** it tries the controller about every five seconds, showing the standby page if you gave it one, then swaps to the real display.
- **Controller gone?** The display stays up with what it's got, and reconnects later.
- **Browser crashed or closed?** It comes back after at least 15 seconds.
- **Browser stuck?** If the controller's fine but the screen hasn't checked in properly for 90 seconds, it restarts the browser. Change that with `--watchdog 60` up to `--watchdog 600`, or turn it off with `--watchdog 0`.
- **Doing maintenance?** Stop the supervisor first, or it'll keep reopening Chromium on you.

It uses its own temporary browser profile, never yours. It won't run twice for the same ID, and Ctrl+C or SIGTERM tidies up after itself. Pull the plug and it can't, so you may find an old profile lying about.

Use a different ID for every screen, or the controller can't tell them apart. If a display keeps restarting, the project's probably broken, so fix it on the controller. And it only knows about check-ins. It can't see if the monitor's off or the HDMI's fallen out.

### 4. Starting by itself

Edit `kiosk/holo-kiosk.desktop.example` with your own full paths and ID, then save it as `~/.config/autostart/holo-kiosk.desktop`. Make the folder if it isn't there. Most desktops read that, but check yours does.

If you want it to start with nobody signing in, you'll have to set up auto-login yourself. Think about who can get at that machine first.

For the tunnel, edit the account, host and ports in `kiosk/holo-tunnel.service.example`. Accept the controller's host key yourself first, safely, and make sure the SSH account can log in without a prompt. Save it as `~/.config/systemd/user/holo-tunnel.service`, then:

```sh
systemctl --user daemon-reload
systemctl --user enable --now holo-tunnel.service
```

It reconnects if SSH drops, and refuses to connect if it doesn't recognise the host.

To undo all this, run `systemctl --user disable --now holo-tunnel.service`, delete the autostart file and stop the supervisor.

No passwords or keys get created for you, and Chromium keeps its sandbox on.

## Spacecraft engineering (0.25)

Add **Engineering / simulated**. It's all invented, but it hangs together: break the cooling and you'll see it on the other dials.

- **Systems overview:** bus load, cooling, drive output and core temperature.
- **Power bus:** what's made, what's wanted, what's left, and where it goes (drive, habitat, avionics, auxiliary and cooling).
- **Thermal diagnostics:** core, manifold, drive and return, each with its own made-up limit.
- **Propulsion:** what you asked the drive for, what you got, and why they're different.

Set a seed, a command from 0 to 100%, and a condition: nominal, overload, cooling fault or drive fault. Two parts with the same settings always agree, even on different screens if they're in step.

The essentials get power first. The drive and auxiliary split what's left, and it never hands out more than there is.

Everything says SIMULATED on it. The physics is for show, it isn't from MCTL, and it won't fly anything.

`examples/engineering-reel.json` runs through all four conditions in a minute. To keep one view on one monitor, give that monitor the screen's code in your list. Projects moved to version 25 here, and older ones still load.

## Damage control (0.26)

Four more views:

- **Life support:** habitat power, air, pressure and reserves.
- **Hull integrity:** six compartments, with what's damaged and what's sealed off.
- **Compartment environment:** air and pressure for each of those six.
- **Incident chronology:** what's happened in the drill, and what's still coming.

The percentages are made up. They're not real pressures or real safety limits.

**Cascading failure drill** is the fun one. Two minutes, start to finish, then round again:

| Time | Stage |
|---|---|
| 0 s | Normal watch |
| 12 s | Hull impact |
| 24 s | Coolant loss |
| 40 s | Bus brownout |
| 60 s | Habitat degraded |
| 80 s | Isolation and recovery |
| 120 s | Repeat drill |

Power comes back at the end, but the hull doesn't magically mend. Damaged compartments stay sealed until it starts over. When there isn't enough power for the essentials, the habitat gets it first, then avionics, then cooling.

Views only match if they've got the same seed, command and clock.

Load `examples/cascade-reel.json` for six screens and a two-minute reel. The drill and the reel start together. For several monitors, use coordinated playback with the same start time and no offset. Then each screen can be a different department having the same bad day.

Saves are version 26 from here on. Older projects still load.

## Fixes, mostly (0.27)

I went back through the lot and fixed what annoyed me. Your old projects still load, and saves are still version 26.

**The workshop**

The preview's finally on screen when you open the page, and it stays there while you scroll. It used to sit miles down, which is a daft place for a preview.

- Shrink a part to nothing and back and it keeps its shape.
- The plotter font got some love. V, W, M and Y look like letters now, and B, D and G don't pass for 8, O and 6. Commas, brackets, question marks and friends actually show up.
- There's a button to clear the planet map, and one for the font.
- Close the tab with unsaved work and it'll ask first. There's still no autosave, so do save.
- Arrow keys leave parts alone while screens are running in step.
- You can drag a part while its image is still loading without losing the image.

**Playback**

One bad drawing used to freeze the whole display. Not any more: it holds the last good picture, says what went wrong and has another go.

- The damage drill waits for interruptions now, so it doesn't drift away from the reel. Screens running in step still go by plain elapsed time.
- Phosphor trails survive the recorder polling. They were getting wiped every two seconds.
- The mouse pointer hides while a display's running.
- Very stretched orbits (0.8 and up) end up where they should.

**Bridge and kiosk**

Big projects get through on slow Wi-Fi. It was ten seconds for the whole file, which was mean. Now it's ten seconds for each 64 KB, and the browser waits a full minute for an update.

- If a transfer breaks, it just stops. No more error page stuffed in the middle of your project.
- Polls that work don't get logged, so the disk won't quietly fill up.
- Port already taken? You get a plain message, not a wall of traceback.
- The kiosk doesn't trip over Chromium when it's slow to shut down.

Most of these have a check in `tests/regressions.py`, and `tests/bridge_browser.py` runs a real browser against the bridge with a made-up recording.

## Sensor sweep (0.28)

What's over your head? Pick **Sensor sweep sky plot** on an MCTL part and tell it where you're standing: latitude, with north positive, and longitude, with east positive. It starts at Greenwich.

The middle of the dial is straight up and the outer ring is the horizon, with rings at 30 and 60 degrees. North's at the top, east's on the right. Each craft gets a number, its bearing (AZ), height above the horizon (EL), distance and the time of the record. Below the horizon, it says so and drops off the dial.

It takes one vehicle or a roster of eight, from the same recordings or bridge as the other MCTL screens. The trail is where the craft has been. It doesn't predict passes, and it ignores the atmosphere bending light near the horizon. So point your shop display with it, not your antenna.

`examples/mctl-sensor-sweep.json` is ready for your own data.

Test: `python tests/sensor_sweep.py`

## A sharper planet (0.29)

Your planet maps are now drawn by the graphics chip, at whatever size the globe is on screen. They used to top out at 256 pixels across, which showed. There's nothing to switch on. No usable graphics chip? It quietly goes back to the old way.

The drawing code is still mine. For maps that aren't 2:1, see below.

Test: `python tests/globe_gpu.py`

## Mercator, latitude span and polar caps (0.30)

Borrowed from [Globify](https://github.com/TABARC-Code/globified). Load a map and three settings appear under it.

- **How to read this map.** Equirectangular or Mercator. Picking one sets the span that keeps shapes honest.
- **Latitude span.** How far from the equator your sheet reaches, each way. Changed your mind? **Use the undistorted span** puts it back.
- **Polar caps.** Whatever the sheet doesn't cover gets the average colour of its top and bottom edges, a smear of those edges, or two colours you choose.

The settings stick to the map, not the screen, so every screen using it changes together. They're saved in the project and in portable exports. A plain 2:1 map needs none of this.

Test: `python tests/map_reading.py`

## Portrait, stacked (0.31)

A screen on its side used to show your landscape layout with acres of black above and below. Pick portrait, tick **Stack parts in portrait**, and a custom screen's parts are rearranged down the whole height, in reading order. More than four parts go two across. Each keeps its shape, so nothing gets stretched.

Your layout isn't changed. Untick the box and it's where you left it. Dragging is off while stacked, since the parts aren't where they're saved, so arrange them first. The built-in preset screens and alerts stay as they were.

Test: `python tests/portrait.py`

Author: TABARC-Code

## Live air traffic (0.32)

Real aircraft, moving over your made-up planet. They're at their true latitude and longitude, so a jet coming into London might well touch down in an alien sea. Nobody watching will know, and it looks busy, which is the point.

Start the bridge with traffic turned on:

```sh
python3 mctl_bridge.py --air
```

Add `--db` too if you've got an MCTL recording. Open the address it prints and tick **Live air traffic on planets and systems**. Untick it and they're gone.

| Where | What you see |
|---|---|
| Globes and body surfaces | Aircraft with short trails, a pulsing ring on some of the ones climbing out or coming in |
| Flat satellite maps | The same traffic as dots |
| Sector chart, star systems, moons | Little shuttles hopping between worlds. Where they go is invented, how many follows the real traffic |

Labels can be alien glyphs that settle into the call sign now and then, glyphs all the time, plain call signs, or nothing.

The data comes from [adsb.lol](https://www.adsb.lol/) under the ODbL, so leave the credit on screen. It allows a limited number of requests a day. The bridge asks about 14 busy regions, one at a time, and only while a screen is watching, so it isn't every aircraft in the sky. Between updates each one is carried along its heading. The footer says how old the newest contact is, and says NO SIGNAL once everything's over an hour old.

It's set dressing. Don't navigate by it.

Test: `python tests/air.py`

Author: TABARC-Code

## Painted worlds (0.33)

Nine planets to put under all that traffic, in `planets/`. They're my own, with the soft matte-painting look of late-seventies space films.

| File | World |
|---|---|
| `karsh.jpg` | Desert: dune seas and rock shelves |
| `vell.jpg` | Ice, split with crevasses |
| `obrin.jpg` | City from pole to pole, lit avenues |
| `mirrow.jpg` | Swamp under mist |
| `cinder.jpg` | Black rock and lava |
| `thalass.jpg` | Ocean with island chains |
| `veyra.jpg` | Forest moon |
| `haddo.jpg` | Banded gas giant with a storm |
| `pell.jpg` | Dead grey moon |

Load one with the **Planet map** picker. Or load `examples/planet-reel.json`, which tours the eight planets, 25 seconds each, with traffic switched on.

They're ordinary 2:1 maps, so they'll go straight into [Globify](https://github.com/TABARC-Code/globified) too. Want different coastlines? Change the seeds in `planets/make_planets.py` and run it (needs `numpy` and `pillow`), then `planets/make_reel.py` to rebuild the reel.

Author: TABARC-Code

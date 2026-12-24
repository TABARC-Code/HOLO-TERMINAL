# HOLO//TERMINAL 0.27

A workshop for retro science-fiction computer displays. Open `index.html` in a current browser. The editor and offline playback need no server or installation. The optional MCTL recording bridge uses Python 3.11 or newer.

Choose one of the seven ready-made screens (orbital reconnaissance, targeting, signals, sector navigation, spacecraft analysis, station schematic or surface survey), or build one using Custom composition. Set the phosphor colour, lettering and rotation speed. Run display hides the workshop; Escape or a double-click brings it back.

## Building a screen

Add planets, waveforms, text, radar, graphics, spacecraft, stations, surface contours, targeting reticles, technical symbols, segmented instruments, orbital systems or NOAA space-weather plots. Select an item from the list or drag it about on the preview. The size slider keeps its proportions. Arrow keys move the selected component by two pixels, or ten with Shift.

Each graphic and component font has its own asset slot. Import a map for the planets using Planet map; Display lettering controls the main screen font. A component using Imported lettering without its own font falls back to the main imported font, then monospace. The editor itself remains in English.

## More than one custom screen

The Custom composition editor has a screen picker, name field, New, Duplicate and Delete. A project can contain up to 20 screens, each with up to 40 components. Duplicating copies the component settings; the two copies share the imported asset data until you replace or clear an asset. Each custom screen can override the project phosphor, object designation and lettering mode. It can use the project map, its own embedded map or wireframe only. The output format, CRT effects and main imported font are still project-wide. Changing a screen map to Wireframe only or Project default clears its own map reference; an unreferenced asset is removed. Duplicates keep the map until you replace it on either screen.

Each screen has a code such as `compose:s1`. Use that code in a sequence; changing the screen name won't break it. Plain `compose` still means the currently selected custom screen, as it did in the old projects. You can't delete a screen referenced by an applied sequence or interruption. Remove the reference first.

## Technical symbols

Add a Technical symbol component, then choose a navigation beacon, docking port, power core, warning marker, signal relay or identification emblem. Rotate symbol turns the mark slowly; leave it off for a fixed instrument label. These are original geometric marks, not copied faction insignia. Imported graphic components still work for your own artwork.

## Running a sequence

Enter one display mode and its duration per line, for example:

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

Apply sequence, then enable Play screen sequence. It repeats until switched off. Turn playback off to edit the custom composition. The entries can repeat and the durations can range from 1 to 600 seconds.

Choose a cut, short fade in, or brief black frame between entries. The optional interruption runs after a specified number of seconds of main sequence playback, plays a warning, communications or a named custom screen, then resumes the sequence. For example, 60 seconds of the main reel followed by five seconds of a warning. The warning is fictional and carries a simulated-data label; there is no live alert feed.

## Saving and moving displays

Save project creates a JSON file containing the composition, settings, sequence and imported assets. Version 1 through 7 projects still load, though version 1 and 2 did not save imported assets. Export display HTML saves a portable copy of the workshop with the current project embedded. Open the exported file and the display starts in kiosk view. Browser policy requires a user action to enter true fullscreen, so use Run display from the editor if necessary. Save frame exports a PNG.

Project files are limited to 48 MB and 64 assets. Imported images must be PNG, JPEG or WebP. Fonts can be TTF, OTF or WOFF/WOFF2; only import and share files you have permission to distribute. No third-party fonts are supplied. The local vector lettering doesn't require any font download.

The telemetry and orbital systems are simulated; the optional UTC clock uses the host computer’s clock. The planetary renderer is independent code with approximate texture mapping; it doesn't yet use Globify's renderer.

## Screen formats and CRT effects

The original drawing area stays at 1200 × 750. Choose the native format, 1024 × 768 (4:3), 1920 × 1080 (16:9) or 1080 × 1920 (portrait). The picture fits the new frame without stretching. There will be black margins, particularly on a portrait monitor; a proper vertical layout still needs doing. PNG exports use the chosen output dimensions.

Phosphor persistence leaves a short trail behind moving lines. Set it to zero for a crisp picture. The beam option adds a moving illuminated band. It's an effect, not a simulation of individual vector strokes. Scanlines and glow can still be set separately. Spacecraft and station models rotate in three dimensions, while the surface survey uses a synthetic height field. All three models are original graphics, with no film assets copied into the application.

## Checks

For the current test results and how to run them, see [STATUS.md](STATUS.md). The browser tests are Playwright for Python scripts that expect Chromium at `/usr/bin/chromium`. None of that is needed to open the workshop. Release notes further down describe what was checked at the time of each version.

## Spacecraft and moving insignia (0.7)

Add a Spacecraft component and pick the fighter, shuttle or freighter hull. Rotation speed and tilt belong to that component. Set speed to zero for a fixed view. Trace wireframe strokes plots the projected edges by length, with a dim outline behind the travelling beam. It works on spacecraft components; the ordinary spacecraft preset still uses the original fighter.

You can also import a wireframe JSON file. See `examples/hull.json` for a small working model. Each point is an `[x,y,z]` triple with coordinates from -1 to 1. Each edge is a pair of zero-based point indices. A mesh has 2–256 points and 1–512 edges; files are limited to 128 KB. The mesh is stored inside the component, so no separate file is needed during playback. Changing to a preset replaces the imported mesh; keep the original JSON if you want it again.

For imported PNG, JPEG and WebP graphics, choose Static, Rotate, Scanning reveal or Slow illumination. Rotation keeps the graphic inside its component bounds. The illumination is a slow opacity change, not a strobe. Each graphic has its own animation speed, and transparent PNGs work for insignia. These settings and meshes are saved with projects and portable HTML exports.

Run `python tests/models.py` alongside the existing Chromium tests to check the new controls, mesh validation, duplicate isolation and v6 migration.

## Instruments and orbital charts (0.8)

Dot matrix is a native 5 × 7 pixel alphabet, available for project, screen and component lettering. It needs no font file. Unsupported characters are shown as question marks.

Add a Segmented instrument for a fixed value, simulated signal, simulated counter or UTC clock. The dimmer controls the unlit segments; the source is labelled beneath the digits. Fixed values support digits, minus, decimal points, colons and spaces, up to 12 characters. The clock uses the computer's own time, not a network time service.

Add an Orbital system for up to eight fictional orbiting bodies. Change the seed to obtain a repeatable arrangement. Set the speed to zero to freeze the orbital positions and choose whether to draw body IDs or background stars. The orbits are schematic, not physical simulations or satellite tracks.

Open `examples/instrument-reel.json` with Load project for a three-screen demonstration.

### Optional lettering sources

- [FT Aurebesh](https://fontesk.com/ft-aurebesh-font/) ([designer’s announcement](https://www.behance.net/gallery/169610961/FT-Aurebesh)): SIL Open Font Licence.
- [VT323](https://fonts.google.com/specimen/VT323) ([author’s source and licence](https://github.com/phoikoi/VT323)): SIL OFL 1.1.
- [Share Tech Mono](https://fonts.google.com/specimen/Share+Tech+Mono) ([OFL notice](https://github.com/google/fonts/blob/main/ofl/sharetechmono/OFL.txt)): SIL OFL.

Download from the source and use the local font picker. Keep the relevant copyright and licence notices when redistributing a project with an embedded font. No third-party font files are bundled, and display playback makes no requests to those websites.

`tests/instruments.py` exercises the four readout modes, native lettering, orbital settings, screen duplication, validation and portable export.


## Planet textures and space weather (0.9)

Use a 2:1 equirectangular map for the best results. The planet now samples the map through an inverse orthographic projection, including latitude compression towards the poles and longitude wrapping as it rotates. The existing wireframe still sits over the map. Sampling uses a bounded 128, 192 or 256 pixel sphere buffer; this is intended for prop displays, not high-resolution cartography. It's a new Canvas 2D implementation, not the original Globify WebGL renderer.

Add a Space weather (Kp) component to a composition. It plots the estimated three-hour planetary Kp index from NOAA's Space Weather Prediction Center, updated by NOAA each minute. This is a measure of geomagnetic disturbance on Earth, not a reading from the fictional planet on the screen. The component includes its source, sample time in UTC and an age label. It retains up to 180 valid, sorted samples, on a scale of 0 to 9.

- [NOAA product notes](https://www.spaceweather.gov/products/planetary-k-index)
- [Minute-resolution estimate JSON](https://services.swpc.noaa.gov/json/planetary_k_index_1m.json)

Use Refresh Kp for an explicit network request, or enable five-minute polling for this session. Alternatively, download the JSON from NOAA and import the file. Import labels describe where the file came from, not a guarantee that somebody hasn't edited its contents. A failed refresh keeps the previous reading. The plot labels readings over 15 minutes old as stale; future timestamps beyond one minute are flagged. No data is represented as NO DATA, never a fabricated signal.

Project files and portable HTML exports embed the last available data snapshot, but do not start polling on load. Re-enable it from the editor if the display has an internet connection. Clear Kp removes the snapshot and disables polling. This data is shared across screens, as it describes the same Earth measurement.

Load `examples/space-weather.json` for a suggested display layout. It intentionally contains no sample measurements. Browser requests to NOAA may be blocked by network policy or CORS; the import option works offline. The automated test uses synthetic fixtures and intercepted network responses, not live measurements.

Run `python tests/spaceweather.py` to check texture projection, data validation, timestamps, failed refresh, offline playback and version 8 migration.

## MCTL recordings (0.10)

Credit to [LiamDroog/mctl](https://github.com/LiamDroog/mctl), the separate Rust mission-control application (GPL-3.0-or-later). I've used its documented CSV format as the input here, not copied its Rust implementation. See `CREDITS.md` for the exact upstream source reference.

With MCTL running separately and recording enabled, export a short recording using its own command line. Replace the dates with the period you want:

```sh
mctl export state --from 2026-12-14T21:00:00 --to 2026-12-14T21:10:00 --out state.csv
mctl export telemetry --from 2026-12-14T21:00:00 --to 2026-12-14T21:10:00 --out telemetry.csv
mctl export events --from 2026-12-14T21:00:00 --to 2026-12-14T21:10:00 --out events.csv
```

Import the files one at a time using MCTL recorded data / CSV. A new import replaces that table only. Each import accepts up to 4 MiB and 12,000 rows; if it complains, use a shorter export. Clear MCTL records removes all three tables. They travel with saved projects and exported HTML, so don't share a recording you intended to keep private.

Add an MCTL recorded data component to a custom composition. Choose the instrument and enter a vehicle (e.g. `iss`) or telemetry item ID from the export; the target field suggests available IDs. Leave the event target blank to show all vehicles. An optional source filter selects a particular state series; otherwise the latest matching source/frame group is used. A fictional alias is a separate label, not a replacement for the underlying identifier. Resize the instrument to fit its labels and plot.

- Trajectory: recorded XY positions in the labelled reference frame, with radial distance and speed in km and km/s. It is not a geographic ground track or orbital prediction; points from distinct source/frame groups are not joined. The plot uses at most 180 recent points.
- Telemetry: latest numeric or text value and recent numeric history (up to 180 points). CSV does not include units, so the reader does not invent them.
- Events: up to five recent event kinds and their vehicle IDs; payloads are retained as data but not interpreted or executed.

These are recorded observations, estimates or events as exported by MCTL. The original state quality and timestamps remain in the file. The reader cannot authenticate the origin of an imported CSV. There is no live connection, command execution, automated event trigger or ground-track conversion yet. MCTL is not installed or started by this app.

Run `python tests/mctl.py` for the CSV reader and export round-trip checks. Fixtures are synthetic and must not be treated as scientific readings.

`examples/mctl-reel.json` contains a two-screen layout for a recording, without fabricated observations. Load it, import the CSV files and select the telemetry item you want to display.


## Local MCTL recording bridge (0.11)

MCTL by LiamDroog is still a separate application. This bridge reads its SQLite recording schema, without copying or running upstream code. The recorder needs to be enabled in MCTL; find the recording database in your own MCTL configuration or data directory. Choose the existing database file itself, not its WAL or SHM companion.

From this directory, run:

```sh
python mctl_bridge.py --db "/path/to/your/mctl-recording.sqlite"
```

Open `http://127.0.0.1:8765/` in the browser on the same computer. Use Refresh recording once or enable the ten-second polling checkbox. The same workshop, project editor and MCTL components work here. Stop the bridge with Ctrl+C. An alternative port can be set with `--port`.

The Python standard-library server listens only on IPv4 loopback. It serves the workshop and a fixed JSON endpoint (`GET /api/mctl/v1/snapshot`). It checks the Host and Origin headers, does not enable CORS, does not serve arbitrary files, and opens the explicitly selected recording with SQLite `mode=ro` and `query_only`. No command endpoint, database write operation, installer or external network request is included. Other processes on your own computer can reach the local endpoint; do not expose it through a reverse proxy or port forwarding.

The bridge returns the newest 4,000 state rows, 4,000 telemetry rows and 200 event rows at most, using one read transaction and a 4 MiB response limit. It rejects oversized snapshots and missing recording tables. No interpolation or new orbital mathematics is performed. A recorder snapshot may contain historical or estimated data. The instrument preserves the source/frame/quality labels and shows the observation timestamp, record age, stale status (over two minutes), or future timestamp warning. A successful local refresh does not establish that the spacecraft data itself is current. Database snapshots retain their origin label in saved projects; the label is provenance metadata, not an authenticated signature.

Failed requests retain the last validated snapshot. Loading a project, importing CSV or clearing MCTL records stops polling. Closing or exporting the workshop does not give the exported file an automatic network connection: portable HTML contains a snapshot, and polling is off on load. Do not share a project that contains private recording data.

The bridge does not subscribe to MCTL's internal world-state bus. The workshop computes approximate subpoint tracks and optional prop alerts (see 0.12 below). Multiple browser windows on the same machine can independently poll the recorder, but there is no coordinated playback clock yet.

Run `python tests/bridge.py` for the read-only SQLite and HTTP integration tests, plus Chromium UI polling and failure recovery. The browser test forwards requests using a test transport because direct loopback navigation is blocked in the development environment. The database and readings are synthetic; actual MCTL installation and end-to-end browser connectivity still need testing on a normal machine.

## Earth-orbit contact displays and event interruptions (0.12)

The MCTL component has two additional instrument choices: Planetary contacts and Ground track. Choose a vehicle and, if needed, a source. Make the component large enough for the provenance and track labels. The globe rotates as before, and its contact marker appears only on the visible hemisphere. The flat chart breaks the line at the date line. Both show the latest recorded direction and up to 180 samples from one source/frame group. They don't predict positions between samples.

The charts show Earth-centred geocentric subpoints, not exact geodetic coordinates or the spacecraft's altitude above a fictional planet. For ITRF the direction is taken directly from the coordinates. For GCRF the display applies an approximate Greenwich mean sidereal rotation using UTC as UT1 (see [USNO](https://aa.usno.navy.mil/faq/GAST)); it omits precession, nutation and polar motion. It rejects unsupported frames, missing positions and radii outside 6,300–100,000 km. This is for visual props, not navigation. Use an Earth map for a rough geographic view; any fictional map underneath is artwork only. The label retains source, frame, quality, timestamp and record age. MCTL itself is credited in `CREDITS.md` and the implementation.

To make recorded events interrupt the reel, start the local bridge, enable sequence playback, then tick the new event checkbox. An optional exact event kind and vehicle ID limit the match. The first successful bridge refresh sets a baseline. Subsequent new records no more than two minutes old may trigger an event screen, for 1–15 seconds, at most once per 30 seconds of display time. The main sequence pauses and resumes; repeated snapshots and old events aren't replayed. Events arriving during an alert or cooldown are not queued. The screen displays the recorded kind, vehicle and UTC time, not the payload. A prop alert isn't an official spacecraft warning.

The rule (filter and duration) is saved with the project, but arming is session-only. Loading, clearing or importing data disarms it. Standalone HTML exports do not start polling or replay recorded events. This is still the recorder bridge, not a direct subscription to the MCTL world-state bus.

`examples/mctl-contacts.json` contains two contact layouts with no invented spacecraft data. Run `python tests/contacts.py` for the synthetic coordinate and event tests.

## Multi-contact maps and prop messages (0.13)

Select an MCTL Planetary contacts or Ground track component, then enter a contact roster, one real vehicle ID per line. A vertical bar separates the optional fictional name.

```text
iss | TRANSPORT 01
hubble | SURVEY 02
tiangong | STATION 03
```

Use the IDs as recorded by your own MCTL installation. Up to eight unique IDs fit in a roster. Blank restores the original single-vehicle behaviour. The source filter applies to every ID; each is resolved separately into one source/frame group, never merged. Contacts use numbered markers and a matching legend. Stale and future records remain labelled and dimmed; missing or unsupported positions show NO DATA. Enlarge the component if the legend takes up the available plot area. The existing approximate projection and recorded-only restrictions still apply.

The event rule also accepts an optional fictional message of up to 48 characters. It is printed separately with a PROP label on the alert screen, along with the recorded event kind, vehicle and UTC timestamp. Event payloads aren't used as display instructions. The first-snapshot baseline, cooldown and session-only arming still apply.

`examples/mctl-fleet.json` has two large-format charts ready for CSV or the local bridge. It contains no invented measurements. Run `python tests/roster.py` for roster and alert persistence, source filtering, validation and portable playback tests.

## Deep-space reconnaissance (0.14)

Add an MCTL component and choose **Deep space / Earth-centred GCRF**. Enter the vehicle ID, or use a roster. `examples/mctl-deep-space.json` has Voyager 1 (`voyager-1`), Voyager 2 (`voyager-2`) and New Horizons (`new-horizons`) already set up. These are the IDs in MCTL's default configuration. The example has no measurements in it; connect the recorder bridge or import a state CSV first.

Two orthogonal projections (XY and XZ) use the same linear AU scale, with Earth at the centre. Scale is rounded up to a 1/2/5/10 step so all usable recorded points fit. The legend gives three-dimensional Earth-relative range in AU, speed in km/s when velocity is present, and R/C in hours (geometric one-way light time, not a measured communications delay). The distance cutoff is 100,000 km; closer objects belong on the Earth-orbit instruments. Each contact uses one recorded source group in GCRF only. An unusable newest record isn't replaced with a plausible older position. Missing, stale and future-dated data are labelled; lines show recorded samples only, with no extrapolation or orbit prediction. If the component is too small to fit the plot and roster, the roster takes precedence.

MCTL records Earth-centred GCRF states, including its Horizons-derived spacecraft positions. Its separate Sun-centred J2000 ecliptic data lives in `DeepView`/`TrackPoint` and isn't present in the recorder CSV. So there are no invented Sun or planetary positions on this screen. A proper heliocentric plot will need those separate data. The same recorder snapshot works offline and in portable HTML; polling remains opt-in.

Test: `python tests/deep_space.py`. Uses synthetic vectors with known range, speed and light time, plus wrong-frame, stale and absent records. The eleven automated suites pass in Chromium/Python. A running MCTL installation and physical display remain to be checked.

## Solarify navigation (0.15)

Add **Solarify navigation / real planets** to a composition. It draws eight major planets and approximate orbital paths in the Sun-centred J2000 ecliptic XY plane. Choose current UTC or a fixed date (1800-01-01 to 2050-01-01). Linear AU spacing is literal; compressed spacing uses a square-root radial scale so the inner planets have a chance of being seen. Marker sizes aren't planetary diameters.

The orbital elements and Kepler solver are adapted from TABARC-Code's [Solarify](https://github.com/TABARC-Code/Solarify), MIT licensed. The module and licence are in `vendor/solarify`, and both are embedded in the HTML for offline and portable playback. The source table comes from [NASA JPL](https://ssd.jpl.nasa.gov/planets/approx_pos.html). UTC is used as an approximate ephemeris time and the Earth position is the Earth-Moon barycentre.

On a large component, enable **MCTL deep-space contacts** to plot Voyager 1, Voyager 2 and New Horizons records from the existing recorder adapter. Each GCRF position is rotated into the J2000 ecliptic and translated by Solarify's approximate Earth-Moon barycentre at that record's own timestamp. This is a prop visualisation, not MCTL's precise heliocentric solution. The plot shows recorded positions without extrapolation, with source, quality and observation time. Fixed-date mode suppresses current-record overlays. Enlarge the instrument to see the provenance alongside the chart.

`examples/solarify-navigation.json` alternates the new real-system component with the existing fictional orbital system. No fabricated measurements are included. The full Solarify procedural generator, binary systems, moons and Three.js engine are not yet imported. Direct repository download was blocked by DNS, so this release ports only the inspected orbital core. The existing schematic fictional system remains independent.

Run `python tests/solarify.py` for the new browser checks, including Earth perihelion/aphelion values, reference-frame rejection, coordinate rotation, scaling, date validation and portable export. MCTL tests use synthetic records.

Release verification: ten suites passed (bridge, contacts, deep space, instruments, MCTL, models, roster, screens, Solarify and styles). The general smoke suite timed out; the space-weather suite did not complete in this pass. Full regression status remains open.

## Solarify fictional systems (0.16)

Build a custom system in Solarify and save its project JSON. With Node.js 18+ and a trusted local copy of Solarify (including `src/system.js` and `src/tables.js`), run:

```sh
node solarify_export.cjs /path/to/Solarify my-project.json my-system.json
```

The output must be a new file. The helper calls Solarify's own link decoder and system generator, then exports a small data-only snapshot. It doesn't execute anything from the project file, fetch data, or carry across embedded images. Only run it against a checkout you trust, as Node loads its JavaScript modules. The original project file is untouched. Real Solarify projects should use the existing real navigation instrument instead.

In HOLO//TERMINAL, add **Solarify fictional system** to a custom composition, select the new JSON file and enlarge the component to see its survey legend. Choose a body for planetary radius, gravity (in Earth gravities), surface temperature, atmospheric pressure and moon/ring counts where the generator supplies them. Choose linear or compressed AU spacing, day offset and simulated days per second. The clock uses elapsed application time; set speed to zero for a fixed view. Binary star positions and planet orbits use the supplied orbital elements. Belt centre lines and moon counts are included; individual moon orbits, textures and the full generator UI are not. Habitable zone values are approximate model outputs and the chart is clearly fictional. No MCTL contacts are plotted on this component.

Snapshots are embedded in saved HOLO projects and portable HTML. `examples/fictional-test-system.json` is a deliberately invented test fixture, not a verified Solarify-generated system. `tests/solarify_export.cjs` tests the converter against a mock generator and `tests/fiction.py` checks the browser importer and portable playback. The full upstream generator could not be transferred into this environment, so end-to-end testing with an actual Solarify checkout is outstanding.

This pass: the general smoke and space-weather tests that were incomplete in 0.15 both passed, as did the Solarify and fictional-system browser tests and the converter unit test. The other inherited browser suites were not rerun in this pass.

## Moon orbits and body surfaces (0.17)

The same converter command now produces a version 2 system snapshot. It carries the individual generated moon parameters and any saved PNG, JPEG or WebP map belonging to a star or planet. Moon textures aren't transferred yet. The converter uses the original Solarify builder; it doesn't generate replacements. Imported images need to be yours or suitably licensed.

In the fictional system component choose a survey body, then choose **Local moon orbits** or **Body surface** under Survey view. The moon chart is centred on the parent planet, with linear kilometre spacing and schematic marker sizes. The moons follow Solarify's circular orbit convention and supplied phase, inclination and period. The surface view uses the existing orthographic globe renderer, with the selected body's own image or a wireframe if none was supplied. It does not inherit an unrelated project texture. Older version 1 snapshots still open, but contain moon counts only.

The importer rejects duplicate or unknown body IDs and remote image URLs. Maps go into the existing shared asset store, remain available on duplicated screens and travel in saved projects and portable HTML. The existing 48 MiB project limit and image limits still apply.

`examples/fictional-moons-test.json` is a fictional test fixture with two moons, not a verified output from the upstream generator. Use it to try the local chart before converting your own project. The converter test uses a mock generator; actual end-to-end Solarify checkout testing remains outstanding.

Release checks: the converter, fictional-system browser suite, Solarify navigation regression and general application smoke test passed. Other inherited suites were not rerun in this pass.

### v0.18: Stellar classification and travel analysis

The fictional Solarify component has two additional survey views. Select a star for its spectral type, effective temperature, luminosity, mass, radius and model lifetime, alongside the system age and habitable-zone range. Missing information in older snapshots is shown as `NO DATA`. The converter emits snapshot version 3; versions 1 and 2 remain readable.

For **Interplanetary travel**, select an origin planet and a different destination. Both positions use the same fictional epoch and elapsed simulation time. Readouts show three-dimensional geometric separation in AU, one-way light time and idealised 1 g straight-line travel time (accelerate halfway, flip, decelerate; no gravity). The circular Hohmann estimate uses the two semi-major axes and imported stellar mass. It is disabled for binary systems, missing stellar mass or equal orbital radii. It ignores eccentricity, inclination, phase, escape and capture burns; it is not a flight plan. No real spacecraft data enters these fictional views.

`examples/fictional-travel-test.json` is a constructed test fixture, not a Solarify-generated system. Import it, select TEST STAR for Stellar classification or TEST WORLD and TEST MARS for Interplanetary travel. Set days and speed to zero to reproduce the initial geometry. Project format 18 preserves the selections in portable export.

The converter still requires a trusted local Solarify checkout. Run `node tests/solarify_export.cjs` and `python tests/travel.py` for the new checks.

## v0.19: Coordinated monitors

Load the same project in each browser window, or on separate machines with clocks set to the same time. Open **Coordinated monitors** in the workshop sidebar. Enter an identical UTC start, for example `2026-12-16T12:00:00Z` (or use **Use next UTC minute** on the first machine and copy that exact timestamp to the others). Pick one role per display:

- **Shared reel** follows the saved sequence and its scheduled interruptions. Use an offset in whole seconds, from 0 to 36,000, to stagger the sequence. An offset of zero follows the same screen as the other zero-offset reels.
- A named composition or built-in display stays on that screen. All coordinated monitors use elapsed time from the same start for animations; the reel offset only affects which screen is shown.

Click **Start coordinated playback**, then **Run display**. Before the start the clock holds at zero; a configured fade/blank transition can leave the reel dark until the start. The clock catches up after a window is throttled instead of counting rendered frames. No LAN listener, peer discovery, message bus or account is needed. Each machine must have the same project, clock and relevant source snapshots. Keep the project unchanged while the monitors are running. Editing the reel or scheduled interruption settings stops coordination in that window. Clock changes can jump the playhead; this is wall-clock alignment, not genlock or frame-level sync.

**Export this monitor HTML** makes a standalone display with that monitor's selected role, start and offset embedded. Opening the file starts the coordinated display automatically. Export one file per role. Use Esc or double-click to return to the editor, then Stop to end coordinated playback. Ordinary **Save project** and **Export display HTML** do not arm coordination. Imported JSON project files never arm it. No external data polling is enabled by the export.

Local MCTL event interruptions are disabled during coordination because different polling times would otherwise desynchronise the reel. Deterministic scheduled interruptions still work. A true shared live-event coordinator and LAN feed are separate future work; the existing MCTL bridge remains loopback-only. Data updates, actual device clocks, fonts and rendering latency can differ. If the monitors need identical current data, supply the same snapshot on each or configure each authorised local bridge independently. Not tested against physical multi-monitor hardware.

Tests: `node tests/monitor_clock.cjs` checks the actual shipped clock functions; `python tests/monitors.py` checks two independent Chromium windows and both portable export paths. The tests use explicit timestamps, not a network clock. All upstream Solarify and MCTL credit notices remain unchanged.


## v0.20: Shared recording feed and event coordination

The local bridge now caches a single validated recording snapshot for one second, under a lock. This reduces repeated SQLite work when several windows poll. It remains read-only, loopback-only and same-origin; no LAN or remote control API is exposed. It can be used for several displays driven by one PC.

To enable a shared event rule, start the bridge with an explicitly selected local JSON configuration:

```bash
python mctl_bridge.py --db /path/to/recording.sqlite --event-rule examples/shared-event-rule.json
```

The example rule accepts any new recorded event (empty vehicle/kind filters), displays a generic fictional message for five seconds, and is **not** an actual flight warning rule. Change the two filters to exact recorded strings if required. A rule has four keys: `kind`, `vehicle`, `duration` (1–15 whole seconds) and `message` (up to 48 characters). Without the flag, shared data works but shared alerts are disabled.

Open the bridge URL on each local display, load the same project, set the same UTC epoch and select the monitor role. Start coordinated playback, then tick **Shared bridge alerts and data (local server)** in each window before entering kiosk mode. Each opted-in window polls every two seconds. Ordinary bridge polling is still optional. The first successful server snapshot establishes the event baseline. New matching records younger than two minutes schedule one alert with an absolute UTC start three seconds ahead; repeated records are ignored, and the server imposes a 30-second cooldown. The independent reel clock continues underneath the alert. Both reel and fixed-screen roles return to the screen appropriate for the current time. If a request fails, the last valid data is retained and any previously received alert expires at its original end time. Late or throttled clients may miss part or all of an alert; this is not frame synchronisation.

Stopping coordinated playback or loading a project disarms the shared channel. No exported HTML or saved project automatically starts polling. The browser only accepts the local bridge; no remote URL or instructions are accepted from a recording.

Fictional system charts now draw both imported asteroid-belt boundaries, including a shaded band where the width is visible at the selected scale. The surface instrument draws schematic rings for bodies flagged as ringed by Solarify. Ring radii and tilt are illustrative, not additional measurements or generated orbital elements.

Tests: `python tests/shared_feed.py` uses real loopback HTTP with a synthetic database and tests deduplication, cooldown, filters, invalid rules and host/origin rejection. `python tests/shared_monitors.py` exercises the browser handling of a controlled shared envelope in two Chromium windows. No physical display, running MCTL installation or LAN deployment was tested. The full Solarify generator is still not bundled; use the local converter until the upstream files can be recovered and tested.

## v0.21: Native Solarify projects, moon maps and diagnostics

The standard `index.html` still imports converted snapshots without any dependencies. For native Solarify custom projects, build a separate single-file editor from a trusted local Solarify checkout:

```sh
python build_solarify.py /path/to/Solarify holo-with-solarify.html
```

The builder includes the original `src/tables.js`, `src/system.js`, the MIT notice and SHA-256 fingerprints, plus the shared conversion adapter. It never downloads or executes project content; the supplied checkout contains executable code and must be trusted. Open the resulting HTML, add a Solarify fictional system component and import a native custom project directly. A regular Solarify real-system project is not supported by this importer; use Solarify navigation instead. The existing CLI converter remains available and uses the same adapter. The output filename must not already exist. This optional build was tested against a fixture generator, not the upstream checkout.

Select **Body surface** before selecting a moon. Both converted and native imports retain moon maps when present, subject to the same 64-asset and 48 MiB project limits. Switching away from the surface view returns to the moon's parent planet. Moon images are decorative generated-world textures.

The **Planetary diagnostics** view displays generated radius, surface gravity, temperature, pressure, orbital period, moons and rings. Escape speed is derived from radius and surface gravity assuming a sphere; missing data stays missing. No numerical claim about an actual planet is implied.

## v0.22: Managed monitor deployment

The controller can now serve a single saved HOLO project to up to 32 named monitors. The operator selects the project, common UTC epoch, role, reel offset and whether each monitor starts shared recorder polling. The original v0.22 directory showed **configured assignments** only; v0.23 adds browser check-ins (see below). No monitor has permission to edit the server's configuration through HTTP.

1. Save the project in the workshop. Copy `examples/monitor-deployment.json` and adjust the project path (relative to the manifest directory, or absolute), epoch, IDs and roles. Fixed roles ignore offsets; `reel` uses its offset in seconds. Custom screen IDs use `compose:s1`, etc. The epoch must be a valid whole-second UTC timestamp in 2000–2099. The manifest alone controls managed launches.
2. Start MCTL recording as before, then run the bridge:

```sh
python mctl_bridge.py --db /path/to/recording.sqlite --deployment examples/monitor-deployment.json --event-rule examples/shared-event-rule.json
```

3. Open `http://127.0.0.1:8765/monitors` for the launch directory. Click the appropriate monitor, or set the browser's kiosk start URL to `http://127.0.0.1:8765/monitor/recon` (replace `recon` with its assigned ID). Explicitly configured `live: true` starts shared polling on that managed route. Plain workshop pages and portable files still require explicit opt-in.
4. To change assignments in v0.23, edit or replace the trusted local manifest; managed kiosk displays pick up accepted revisions automatically. Synchronise the computers' system clocks using their normal time service. Browser fullscreen remains user- or kiosk-launcher-controlled.

### Separate computers without exposing the recorder

The HTTP bridge remains on `127.0.0.1`. For a trusted display computer (e.g. a Pi), use an existing authorised SSH account on the controller and a local port forward. Run the following **on the display computer**, replacing `displayuser@controller` with your own account and host:

```sh
ssh -NT -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ForwardAgent=no -L 127.0.0.1:8765:127.0.0.1:8765 displayuser@controller
```

Keep the local and controller port numbers identical, even if you choose another bridge port: the bridge checks the exact Host header. Verify the controller's SSH host-key fingerprint independently before accepting it; do not disable host-key checks. Use a dedicated least-privilege SSH account/key, restrict local forwarding to the bridge destination on the server (`AllowTcpForwarding local`, `PermitOpen 127.0.0.1:8765`), disable agent/X11 forwarding and use your normal SSH hardening policy. The browser then opens the same loopback URL on each display. No LAN HTTP port, reverse proxy, port-forward from the internet, remote shell integration or automatic discovery is required by HOLO.

Trust boundary: any process/user able to reach either end's loopback forwarding port can read the configured display project and recording data. Monitor IDs are assignments, not credentials. Do not use these instructions to expose the service to untrusted users or shared machines. The bridge limits concurrent requests to 48 and applies a ten-second socket timeout. These limits are not a public-service DoS defence. SSH installation, account configuration, tunnel supervision and physical network tests are outside this release.

Managed pages embed data-only JSON with script delimiters escaped; no request parameter chooses a local file. POST and other mutation routes are not provided. The browser performs its normal full project validation before starting playback. If the bridge is unreachable, an already-loaded display keeps its local reel and last validated recorder snapshot. v0.23 automatically applies accepted project and assignment changes in managed kiosk mode. Scheduled alerts expire normally.


## v0.23: Monitor check-ins and configuration updates

The existing deployment manifest format remains unchanged. Start the controller using the same command and kiosk URLs as v0.22. Managed displays check in approximately every five seconds, even when their assigned shared recorder feed is off. The directory at `/monitors` refreshes every ten seconds and reports:

| State | Meaning |
|---|---|
| Not seen | No check-in since the controller started or the assignment was introduced. |
| Checking in | Most recent check-in less than 20 seconds ago. |
| Late | Last check-in 20–59 seconds ago. |
| Not responding | Last check-in at least 60 seconds ago. |
| Previous revision | The most recent check-in named an older deployment revision. |

Check-ins are transient controller memory, one per configured ID. They are not hardware telemetry, proof of working pixels, a count of browser instances or evidence of a fresh MCTL feed. Browser throttling, tunnel failures and controller restarts affect the statuses. Two browsers using the same assigned ID share that status.

The controller checks for modified manifest/project files at most once every three seconds, when requested by a monitor or the directory. Save using atomic file replacement where possible. The controller rejects malformed or structurally invalid inputs and holds the last accepted deployment, showing a warning. A SHA-256 content revision identifies the accepted deployment. Changing either the project or the assignments may update all managed displays.

When a managed monitor receives a new revision, it obtains a revision-specific data-only project and runs the normal browser project validation before changing the existing composition. Valid changes keep the same page and use the assigned UTC epoch. Fullscreen is not explicitly toggled. The monitor follows the revised shared-feed setting. A failed update leaves the working display in place and the directory can show its previous revision. If a monitor is removed, its existing display does not switch off remotely; it keeps its last local composition and the assignment disappears from the directory. Close it explicitly.

Return to the workshop (Esc or double-click) before making local edits. Updates are paused outside managed kiosk mode; the coordinated session must be active to receive them. Save any local edits separately, since the controller's managed project is authoritative when you resume managed playback. The Coordinated monitors panel reports controller status. Portable exports and ordinary workshop pages never arm managed check-ins.

No new listener, remote configuration write route, identity claim or authentication mechanism has been introduced. The same loopback and SSH-forwarding trust boundary applies. The existing recorder event rule still requires a bridge restart to change.

## v0.24: Unattended kiosk deployment (Linux / Raspberry Pi)

The kiosk supervisor is an optional Python 3.11+ utility for a dedicated display
computer with a logged-in graphical desktop and an installed Chromium browser.
It launches one named managed display, preserves working playback during
controller outages, and supervises its own browser process. You do not need
to run the editor or recorder on the display computer.

### 1. Controller

Run the v0.24 bridge with the same deployment manifest and recording database.
Assignments and project settings are still managed on the controller. Older
project versions remain readable.

### 2. Display computer

Copy this package to the intended desktop user's home directory. For a remote
controller, establish the loopback SSH forward described in v0.22. Confirm
that the directory is accessible at `http://127.0.0.1:8765/monitors`. Run:

```sh
python3 ~/holo-terminal/kiosk/kiosk_supervisor.py --monitor navigation \
  --fallback ~/holo-terminal/kiosk/standby.html
```

Replace `navigation` with the correct manifest ID. Use `--port` if you have
changed the bridge and forwarded port. The default browser detection tries
Chromium, Chromium Browser and Google Chrome, in that order; `--browser`
accepts a trusted installed Chromium executable. Run as the desktop user, not
root. The launcher does not change display resolution, rotation, power
settings or desktop login policy.

The supplied standby page is an offline status message, not a live display.
Alternatively, point `--fallback` at a trusted portable HTML export of your
own composition (a static saved snapshot). Without this option, the supervisor
waits at startup without launching a browser until the assignment is ready.

### 3. Behaviour

- Startup: probe the assigned controller ID over loopback roughly every five
  seconds. If the controller or assignment is not available, use local standby
  if explicitly selected. Once it becomes available, close the standby browser
  and start the managed display.
- A managed display already running stays open if the controller disappears,
  an assignment is removed, or the tunnel drops. The v0.23 browser client
  retains its local reel and last accepted data, and reconnects when available.
- A closed/crashed browser is relaunched after a minimum 15-second delay. If
  the controller is unavailable, use the specified fallback or wait.
- A watchdog restarts a browser after 90 continuous seconds of successful
  readiness probes without a recent managed check-in (under 20 seconds old).
  This gives slow boots and browser recovery time to settle. The watchdog is
  adjustable with `--watchdog 60` through `--watchdog 600`; use
  `--watchdog 0` to disable it. During desktop maintenance, stop the supervisor
  first, otherwise closing Chromium will cause it to reopen.
- The launcher owns a private temporary Chromium profile and process group
  for each launch. It does not open a personal browser profile, and refuses
  a second supervisor with the same ID in the same user's runtime directory.
  Ctrl+C or SIGTERM stops the supervised browser and removes its temporary
  profile. Abrupt power loss/SIGKILL can leave stale profiles or child
  processes; this is not a system-wide process manager.

The watchdog measures browser check-ins, not physical video output or the
state of the MCTL recorder. Assign one unique monitor ID to each supervised
browser. Do not launch a second managed browser with the same ID: the
controller cannot distinguish their check-ins. A structurally accepted but
browser-invalid project can trigger restart attempts; correct the project
on the controller. The watchdog does not intentionally interrupt a browser
during controller outages. It cannot validate actual pixels, window
placement, HDMI connectivity or screen power.

### 4. Start on graphical login

Edit `kiosk/holo-kiosk.desktop.example` to use your absolute installation
paths and assigned ID. Save the resulting file as
`~/.config/autostart/holo-kiosk.desktop` (create that directory if needed).
This is a desktop autostart example, not a system-wide installer. Verify
that your desktop honours XDG autostart entries. If you need boot without
manual sign-in, configure desktop auto-login yourself on the dedicated
physical display device, taking account of its security implications.

For a remote controller, an optional user-level systemd example is supplied
in `kiosk/holo-tunnel.service.example`. Edit the account, host and ports.
Verify and establish the controller host key through an authorised secure
channel first; ensure the dedicated SSH account can authenticate non-interactively
without exposing the recording to other users. Copy your edited file to
`~/.config/systemd/user/holo-tunnel.service`, then in that user's session:

```sh
systemctl --user daemon-reload
systemctl --user enable --now holo-tunnel.service
```

The example reconnects after SSH exits and fails closed on an unknown host
key. It uses a loopback-only forward. Keep the monitor controller port and
forwarded local port identical. To stop the tunnel run
`systemctl --user disable --now holo-tunnel.service`. Remove the desktop
autostart entry and terminate the supervisor to disable kiosk startup.

No unattended credentials are installed or generated. Chromium is launched
without disabling its sandbox. The readiness route exposes only assignment
ID, revision, configuration warning and time since last check-in to the
existing trusted loopback boundary; supervisor probes do not forge browser
presence. No new HTTP listener or remote control route is introduced.

## v0.25: Fictional spacecraft engineering

Add **Engineering / simulated** from the custom composition editor. Four
views are available:

- **Systems overview:** bus loading, coolant effectiveness, drive output and core temperature.
- **Power bus:** generator capacity, total demand, remaining capacity, and a distribution schematic with five consumer branches (drive, habitat, avionics, auxiliary and cooling).
- **Thermal diagnostics:** illustrative core, manifold, drive and return readings with individual fictional limits.
- **Propulsion:** drive command, delivered output, scenario-specific derating, supplied electrical load and a schematic output pulse trace.

Set a seed, command (0–100%) and simulated condition: nominal, overload, cooling
fault or drive fault. All values are generated from the same deterministic
model, evaluated at the composition animation time. Two components with the
same settings and time share readings, irrespective of view; synchronised
managed screens use their shared UTC epoch. The simulation reserves essential
loads first, allocates remaining power proportionally between drive and
auxiliary, and never assigns more power than is available or requested.
Temperature and efficiency values are illustrative relationships, not a
thermodynamics or flight-control model.

Every instrument visibly labels its source as SIMULATED. These are not
MCTL recorder measurements, real spacecraft specifications or control
commands. The existing MCTL panel remains the way to display recorded data.

Load `examples/engineering-reel.json` for a four-screen, one-minute diagnostic
reel demonstrating nominal operation, cooling failure, electrical overload
and drive derating. Each screen uses two matching engineering components.
To make a single monitor hold one view, assign its composition ID in the
existing managed deployment manifest. Project files and standalone exported
HTML retain engineering settings. The new project format is version 25;
earlier versions remain accepted.

## v0.26: Damage control and environmental monitoring

Four more views are available under **Engineering / simulated**:

- **Life support:** habitat power supply, average air-quality and pressure indices, and reserve index.
- **Hull integrity:** six labelled compartments with damage and isolation status.
- **Compartment environment:** independent pressure and air-quality indices for the same compartments.
- **Incident chronology:** active and pending stages of the cascading-failure drill.

The percentages are fictional indices of design nominal, not measured atmospheric
composition, pressure units, or real safety thresholds. Damaged compartments
remain damaged and isolated during the recovery stage; the model restores
available power and undamaged habitat functions rather than magically repairing
the hull.

The new **Cascading failure drill** repeats every 120 seconds using the
composition animation clock; seed, command and clock must match between views.
Its timeline is:

| Time | Stage |
|---|---|
| 0 s | Normal watch |
| 12 s | Hull impact |
| 24 s | Coolant loss |
| 40 s | Bus brownout |
| 60 s | Habitat degraded |
| 80 s | Isolation and recovery |
| 120 s | Repeat drill |

This is a visual storytelling model with scripted transitions, not a numerical
spacecraft physics or safety model. Essential power loads are served in
habitat, avionics, cooling order, then drive and auxiliary share the remainder.
When supply drops below essential demand, the model shows partial or zero
allocation. Every allocation remains non-negative and the total delivered
power never exceeds either capacity or demand.

Load `examples/cascade-reel.json` for six screens with paired instrument views
and a two-minute sequence. For exact correspondence between screen transitions
and drill stages, start coordinated playback using an explicit shared UTC
epoch and zero reel offset. Fixed-role managed monitors with matching settings
also show the same drill time, allowing each screen to represent a different
department. Local reel playback uses elapsed time since the sequence started, so loading
the example begins the drill and the reel together. Fixed local previews use
the application's animation clock. All earlier project versions remain
accepted; new saves use version 26.

## v0.27: Review fixes

No new project format. Saves still use version 26, and older files load as before.

**Workshop**

- The preview is visible when you open the page, and stays put while you work down the sidebar. It used to sit well below the fold, which wasn't ideal for a preview.
- Resizing a component to its limit and back no longer squashes it.
- Plotter lettering: V, W, M and Y are readable, B, D and G don't pass for 8, O and 6, and `, ! ? ' ( ) % _` now draw instead of leaving a gap.
- Clear planet map and Clear imported font take those assets out of the project.
- Closing the tab with unsaved changes asks first. There's still no autosave.
- Arrow keys no longer move components during coordinated playback.
- Moving a component while its image or font is loading doesn't lose the import.

**Playback**

- An error in one drawing no longer stops the display for good. It keeps the last good picture, reports the fault and tries again on the next frame.
- In local playback the cascading-failure drill now waits during scheduled interruptions, so it stays in step with the reel. Coordinated monitors still share plain elapsed time.
- Recorder polling no longer wipes phosphor trails every two seconds.
- The mouse pointer is hidden over a running display.
- Very eccentric fictional orbits (0.8 and up) are placed properly.

**Bridge and kiosk**

- Large projects reach displays on slow links. The bridge used to allow ten seconds for the whole transfer; it now allows ten seconds for each 64 KB piece. The browser allows a minute for a project update.
- A broken transfer closes cleanly, rather than having an error page written into the middle of the project.
- Successful polls aren't logged, so an unattended controller doesn't slowly fill its disk.
- A port already in use gives a plain message instead of a traceback.
- The kiosk supervisor copes with Chromium still writing to its temporary profile at shutdown.

Checks: `tests/regressions.py` has one for most of the above. `tests/bridge_browser.py` runs real Chromium against the real bridge, with a synthetic recording.

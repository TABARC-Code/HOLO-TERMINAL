# Credits and upstream references

## MCTL

- Project: [LiamDroog/mctl](https://github.com/LiamDroog/mctl), by LiamDroog.
- Upstream licence: GPL-3.0-or-later ([licence](https://github.com/LiamDroog/mctl/blob/main/LICENSE)).
- Inspected repository tree: `42fca23fd20c6109c94df58664903b90882402ef` (workspace version 0.2.0).
- CSV schema and writer reference: [mctl-store/src/lib.rs](https://github.com/LiamDroog/mctl/blob/main/crates/mctl-store/src/lib.rs).
- CLI reference: [src/main.rs](https://github.com/LiamDroog/mctl/blob/main/src/main.rs).
- Coordinate frame and recording reference: [mctl-sim/src/engine.rs](https://github.com/LiamDroog/mctl/blob/main/crates/mctl-sim/src/engine.rs).
- Time representation: [mctl-core/src/time.rs](https://github.com/LiamDroog/mctl/blob/main/crates/mctl-core/src/time.rs).

HOLO//TERMINAL v0.10 implements an independent JavaScript CSV reader and display components for the upstream export format. No MCTL Rust code, binaries, images or fonts are distributed in this package. This credit is also present in the HTML source and editor. Any future reuse or distribution of MCTL code must retain its notices and comply with its licence.

## Globify

Since v0.30 the Mercator reading, latitude span and polar caps are adapted from Globify (MIT, copyright 2026 Viruzodro). Its licence sits beside that code in `index.html`, so it travels with portable exports.

[TABARC-Code/globified](https://github.com/TABARC-Code/globified) inspired the planetary display. This package draws planets with its own WebGL and Canvas 2D code, not Globify's implementation.

## Scientific data

NOAA Space Weather Prediction Center: [planetary Kp index](https://www.spaceweather.gov/products/planetary-k-index). The optional NOAA adapter is independent of MCTL.

Since v0.32, live aircraft positions come from [adsb.lol](https://www.adsb.lol/), made available under the [Open Database Licence](https://opendatacommons.org/licenses/odbl/1-0/). The bridge fetches them when started with `--air`. None are stored in this repository.

### v0.11 recording bridge

`mctl_bridge.py` independently reads the recorder schema described in the same upstream `mctl-store/src/lib.rs` reference. It runs alongside MCTL as a read-only local service. LiamDroog is credited in the Python module, the JavaScript adapter and the workshop. No upstream implementation, artwork, font or executable is distributed. The bridge exposes recorded measurements and estimates, not a direct spacecraft connection.

### v0.12 contact and event displays

MCTL by LiamDroog provides the recording format and the data consumed by these instruments. The display transformations and event matching are independent code. Approximate Greenwich mean sidereal time reference: [US Naval Observatory, Computing Approximate Sidereal Time](https://aa.usno.navy.mil/faq/GAST). No MCTL frame-transform implementation is included.

### v0.13 contact rosters and event messages

MCTL by LiamDroog remains the independent recording source. The roster selection, plotting and fictional message presentation are new HOLO//TERMINAL code. Original IDs, timestamps, source, frame and quality are retained; aliases are display labels only.

### v0.14 deep-space displays

MCTL by LiamDroog supplies the recorded GCRF vectors. The dual projection and range calculations are independent HOLO//TERMINAL code; no MCTL implementation has been copied. Additional upstream references: [default vehicle configuration](https://github.com/LiamDroog/mctl/blob/main/config/default.toml), [World / DeepView](https://github.com/LiamDroog/mctl/blob/main/crates/mctl-core/src/world.rs), and [interplanetary coordinate conventions](https://github.com/LiamDroog/mctl/blob/main/crates/mctl-astro/src/interplanetary.rs). The latter is used to distinguish the upstream heliocentric view from the geocentric recording schema, not as a source of copied code.

## Solarify (v0.15)

- Project: [TABARC-Code/Solarify](https://github.com/TABARC-Code/Solarify), version 0.7.0, MIT.
- Inspected repository tree: `956275cad2edeb7c5c4956094ba675e367fae407`.
- Adapted source: [src/orbits.js](https://github.com/TABARC-Code/Solarify/blob/main/src/orbits.js), specifically the planetary element table, Kepler solver, coordinate projection and date conversion. Copyright and full MIT notice are retained in `vendor/solarify/LICENSE` and embedded in `index.html` and portable exports.
- Planetary elements and method: [NASA JPL approximate positions](https://ssd.jpl.nasa.gov/planets/approx_pos.html), Table 1, 1800–2050.

The MCTL overlay uses independent coordinate conversion code and Solarify's approximate Earth-Moon barycentre, not MCTL's Rust implementation. The Solarify system builder and rendering engine remain upstream; no Three.js, images or fonts from Solarify are bundled.

### Solarify fictional-system transfer (v0.16)

`solarify_export.cjs` uses the original Solarify `src/system.js` generator from a local checkout selected by the operator. It reads the version 1 custom project format documented in Solarify's `src/app.js`, decodes the saved link and calls the original generator. Solarify by TABARC-Code (MIT), inspected tree `956275cad2edeb7c5c4956094ba675e367fae407`. The converter and snapshot viewer are independent glue code; upstream `system.js` and `tables.js` are not distributed here. The existing orbital port and its MIT notice remain embedded. Generated planets and survey characteristics are fictional.

### Solarify moon and surface transfer (v0.17)

Solarify by TABARC-Code (MIT), `src/system.js` moon records and `src/app.js` project maps and circular moon convention, inspected tree `956275cad2edeb7c5c4956094ba675e367fae407`. The converter and viewer are independent integration code. User-supplied textures retain their own licences; no Solarify textures or third-party images are bundled.

### v0.18 stellar and travel instruments

Solarify (TABARC-Code, MIT, https://github.com/TABARC-Code/Solarify), inspected `src/system.js` stellar body fields and `src/orbits.js` Hohmann, light-time and constant-acceleration models. The converter reads `spt`, `Teff`, `L`, `massSun` and `spanGyr` from the original generator; the travel view adapts its formulae. The full MIT notice remains included. Values are fictional model outputs, not observational measurements.

### v0.20 shared feed and ring/belt presentation

The shared bridge independently reads MCTL recorder data by LiamDroog (GPL-3.0-or-later); no upstream Rust code is copied. The fictional belt widths and ring flags originate from Solarify by TABARC-Code (MIT); display graphics are independent, schematic renderings. Existing upstream notices remain in the source and portable HTML.

### v0.21 optional Solarify generator

The optional `build_solarify.py` includes the original `src/tables.js` and `src/system.js` from a user-supplied trusted checkout of [Solarify by TABARC-Code](https://github.com/TABARC-Code/Solarify), MIT. It embeds the upstream licence and source SHA-256 fingerprints in the output HTML. The base distribution does not include these two upstream modules. `solarify_adapter.js` is the shared HOLO conversion layer, credited in its own source. MCTL attribution is unchanged.

## v0.27

Solarify's Kepler solver now starts at pi for very stretched orbits (0.8 and up), because the old first guess could wander off. Solarify has the same fix. The method, the planet table and the MIT notice haven't changed.

## v0.22

Managed monitor assignments and the launch directory are independent HOLO//TERMINAL code. The read-only MCTL recording bridge continues to credit LiamDroog (GPL-3.0-or-later); Solarify by TABARC-Code (MIT) and existing Globify references are unchanged. SSH port forwarding uses an externally installed SSH client/server; no SSH implementation, binaries or keys are bundled.

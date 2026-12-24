# v0.26 test notes

These are the v0.26 notes, kept for the record. For where things are now, see [STATUS.md](STATUS.md).

Ten suites passed on this run: five Node, five Python.

The big one was `cascade.cjs`, which pokes the damage-control drill 1,440 different ways. Every second of the two minutes, different seeds, different throttle. It checks the power adds up, the hull stays broken once it's broken, and the same settings always give you the same disaster.

`engineering.cjs` did another 288. The other three Node suites cover managed playback, the monitor clock and the Solarify export, and the Python ones cover the bridge, the kiosk and the shared feed. The new cascade reel loads as a managed project too.

Drawing was checked with stand-in canvas calls rather than real pixels.

And it's a made-up drill. Don't go using it for actual engineering.

Author: TABARC-Code

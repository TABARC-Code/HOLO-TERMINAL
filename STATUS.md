# Where it's got to (v0.28)

Most of the old v0.20 wish list is done. Not all of it, but most.

| Thing | Where it's at |
|---|---|
| Shared events and data across screens | Done. Loopback only, and that's on purpose |
| Sensor sweep sky plot | Done in v0.28. No pass prediction |
| Rings and asteroid belts | Done. Ring sizes are for looks |
| Moon textures | Done in v0.21 |
| More retro instruments | Done. Engineering deck in v0.25, damage control in v0.26 |
| Multi-monitor over SSH, plus the kiosk supervisor | Built, v0.22 to v0.24 |
| Solarify generator inside HOLO | Partly. `build_solarify.py` makes it from your own checkout |
| Globify WebGL | Still to do |
| Live MCTL world state | Still to do |
| A real Pi and a real CRT | Still to do |

## Tests

33 suites, all passing. 28 Python, 5 Node.

I also threw 38,475 odd combinations of part, size, font and time at the renderer to see if it'd fall over. It didn't.

Run them as a normal user, not root. The kiosk supervisor won't run as root and it's right not to, so its test won't either.

```sh
pip install playwright pillow
for f in tests/*.py; do python "$f" || echo "FAIL $f"; done
for f in tests/*.cjs; do node "$f" || echo "FAIL $f"; done
```

You'll want Chromium at `/usr/bin/chromium`. Last run was on Linux, with Python 3.13 and Node 22.

## Next

1. Get it on the Pi with a proper screen. That's where it's meant to live.
2. Run the Solarify build from a real checkout.
3. Sort out portrait. It letterboxes at the moment, which looks a bit sad.
4. Pick a licence. There isn't one for HOLO's own code yet, so for now you can look but you can't reuse it.

Author: TABARC-Code

<p align="center">
  <img src="dist/soupglasses/1-soupglasses.gif" alt="@soupglasses"><br>
  <img src="dist/soupglasses/2-sofie.gif" alt="Sofie, she/her"><br>
  <img src="dist/soupglasses/3-finnes-dev.gif" alt="finnes.dev">
</p>

# Badge

Hand-drawn animations for the [FOSSASIA Badge Magic](https://badgemagic.fossasia.org/)
LED name badge, the red 44 by 11 one from 40C3. The Badge Magic app gives the badge
scrolling text and a few fixed effects. Here every frame is drawn in Python, then sent
over USB or through the app. The animations above are the example badge.

## What the badge can do

- Each of the 44 by 11 LEDs is lit or dark, with nothing in between.
- The badge holds eight messages. After an upload it plays them in turn. The button next
  to the USB port steps through them one at a time, each on repeat, and then returns to
  playing them all.
- A message is at most 42 frames, and all messages together about 120.
- Eight speeds run from 2.5 to 45 frames a second, so 42 frames last between 17 seconds
  and under one.

The exact limits and rates are the constants at the top of `ledbadge.py`, and the build
stops with an error when a badge does not fit them. [RESOURCES.md](RESOURCES.md) says how
they were found and where this badge differs from the upstream documentation.

## Make your own

You need [uv](https://docs.astral.sh/uv/). This was made on the badge's stock firmware,
which shows up as `LSLED` over Bluetooth. The open firmware plays frames differently and
was not tried: see RESOURCES.md before using this with it.

A badge is a script in `badges/`. This one, saved as `badges/hello.py`, moves a name
across the display:

```python
from pathlib import Path

from ledbadge import COLS, Message, build, draw_text, load_sprites, text_width

BOLD = load_sprites(Path("assets/bold.txt"))


def hello() -> list:
    width = text_width(BOLD, "Sofie")
    return [draw_text(BOLD, "Sofie", x, 1) for x in range(COLS, -width, -2)]


build(Path("dist/hello"), [Message(name="1-hello", frames=hello(), speed=4)])
```

```sh
uv run -m badges.hello
```

The build writes `dist/hello/`: `badge.bin` holds every message for USB, and each message
gets a `.json` for the app, a `.gif` that plays it, and a `.png` of every frame. Watch the
`.gif` before uploading. The `.png` lays the same frames side by side, which shows a
glitch in a single frame that the animation hides.

A frame is a Python set of the lit `(x, y)` positions, counted from the top left, so two
pictures combine with `|`. An animation is a list of frames.

The fonts and pictures in `assets/` are text files: a name, then rows of `#` for lit and
`.` for dark. The fonts hold only the letters the messages above needed, so add the ones
you are missing.

`badges/soupglasses.py` is the script behind the three messages above. For advice on
what fits the display and reads from a metre away, see
`.agents/skills/make-badge/SKILL.md`, which is written for a coding agent.

## Put it on the badge

### 1. Over USB, on Linux

Connect the badge, leave its buttons alone, and run:

```sh
uv run upload.py dist/hello/badge.bin
```

The upload replaces everything on the badge. Two things get in the way:

- A button press takes the badge off USB until it is plugged in again.
- Linux opens the badge's `hidraw` device for root only. To give the logged-in user
  access, put this rule in a file in `/etc/udev/rules.d/` that sorts before
  `73-seat-late.rules`, then plug the badge in again:

  ```
  KERNEL=="hidraw*", ATTRS{idVendor}=="0416", ATTRS{idProduct}=="5020", TAG+="uaccess"
  ```

### 2. Through the Badge Magic app

Each `.json` file is one message, in the form of a badge the app exported.

1. Copy the `.json` files to the phone.
2. In the app, open Saved Badges, choose Import, then Import from file, once per file.
3. Tick the imported badges in slot order and press Transfer. The order of ticking
   becomes the order of the slots.

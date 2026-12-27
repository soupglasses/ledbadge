<p align="center">
  <img src="dist/soupglasses/1-soupglasses.gif" alt="@soupglasses"><br>
  <img src="dist/soupglasses/2-sofie.gif" alt="Sofie, she/her"><br>
  <img src="dist/soupglasses/3-finnes-dev.gif" alt="finnes.dev">
</p>

# LED Badge

Draw your own animations in Python for the
[FOSSASIA Badge Magic](https://badgemagic.fossasia.org/) LED name badge, the red one
with 44 by 11 LEDs from 40C3. You can watch the result as a GIF before you send it to
the badge. The three animations above come from
[`badges/soupglasses.py`](badges/soupglasses.py).

## Make an animation

You need [uv](https://docs.astral.sh/uv/) and a clone of this repository. Run every
command from the root of the clone.

Start from [`badges/hello.py`](badges/hello.py), which scrolls one word across the
display. Build it:

```sh
uv run badges/hello.py
```

<p align="center">
  <img src="dist/hello/1-hello.gif" alt="Hello">
</p>

The build writes a folder in `dist/` named after the script. For each message it holds a
`.gif` to watch, a `.png` with every frame as a still, and a `.json` for the Badge Magic
app. `badge.bin` holds all messages for the upload over USB.

For your own animation, copy `badges/hello.py` to a new file in `badges/`, change it,
and build that file.

## Draw frames

A frame is the set of lit LEDs as `(x, y)` positions counted from the top left corner,
so two drawings combine with `|`. The badge plays the messages in the order you pass
them to `build`.

The functions you draw with are at the top of
[`src/ledbadge/__init__.py`](src/ledbadge/__init__.py). The fonts `BOLD` and `REGULAR`
have every printable ASCII character. Pictures live in a text file beside the script:
[`badges/soupglasses.txt`](badges/soupglasses.txt) holds the pictures that
`badges/soupglasses.py` draws.

The badge has little memory, so an animation can only have so many frames, and the build
stops with an error when it has too many. The constants at the top of
`src/ledbadge/__init__.py` hold the limits and the frame rate of each speed.

For advice on designing for a display this small, read
[the make-badge skill](.agents/skills/make-badge/SKILL.md).

## Put it on the badge

Use either USB or the app.

### 1. Over USB, on Linux

Plug the badge in and run this with your script's name in place of `hello`:

```sh
uv run ledbadge-upload dist/hello/badge.bin
```

The upload replaces everything stored on the badge. Leave the badge's buttons alone
until the upload is done, because a press disconnects it from USB.

If the upload fails with `PermissionError`, your user is not allowed to open the badge.
Copy [`udev/70-ledbadge.rules`](udev/70-ledbadge.rules) to `/etc/udev/rules.d/` as root
and plug the badge in again.

### 2. Through the Badge Magic app

1. Copy the `.json` files to your phone.
2. In the app, open Saved Badges and choose Import, then Import from file. Repeat this
   for each file.
3. Select the imported badges in the order you want them on the badge, then press
   Transfer.

## Switch between messages

After an upload the badge plays all messages one after another. Press the button next to
the USB port to stay on the first message. Each further press moves to the next message,
and a press on the last one returns to playing them all.

## Other firmware

This project was tested only with the firmware the badge ships with. For the open
[badgemagic-firmware](https://github.com/fossasia/badgemagic-firmware), set `FRAME_WIDTH`
in `src/ledbadge/__init__.py` to `COLS`, and expect the speeds to differ.
[RESOURCES.md](RESOURCES.md#telling-the-firmware-apart) explains how to tell which one
you have, and goes deeper into the data format, the firmware, and the hardware.

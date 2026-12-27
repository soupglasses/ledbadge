# Resources

## How the stock firmware behaves

Both points below were observed on a 40C3 badge with its stock firmware. The comments on
the constants in `src/ledbadge/__init__.py` record the other places where it differs
from the upstream documentation.

### Telling the firmware apart

The stock firmware calls itself `LSLED` over Bluetooth and `wch.cn CH583` over USB, and
has a single HID interface. The open firmware calls itself `LED Badge Magic` and adds a
serial port. Both use the same USB ID, so the ID does not tell them apart.

### Speed

In animation mode the stock firmware plays faster than the upstream documentation says.
`FPS` in
`src/ledbadge/__init__.py` holds the rates measured on a 40C3 badge, and `animation_fps`
in the USB tool's `lednamebadge.py` holds the documented ones. To measure them again,
upload one message per speed, each a loop of dark frames with one fully lit frame, and
count the flashes over twenty seconds. The frame rate is the flashes times the frames in
the loop, divided by twenty.

## Upstream projects

The [Badge Magic](https://badgemagic.fossasia.org/) site is the official starting point.

### The app

[badgemagic-app](https://github.com/fossasia/badgemagic-app) is the phone and desktop
app. Read it to learn what the app accepts and sends:

- `lib/others/file_helper.dart` defines what Import accepts.
- `lib/models/` defines the saved badge file.
- `lib/view/save_badge_screen.dart` turns the selected badges into slots.
- `lib/others/data_to_bytearray_converter.dart` builds the bytes the app sends over
  Bluetooth.

### The open firmware

In [badgemagic-firmware](https://github.com/fossasia/badgemagic-firmware), `BadgeBLE.md`
documents the data format, which USB and Bluetooth share, and `src/animation.c` shows
how each mode plays. The README explains how to tell badge hardware apart. It also warns
that flashing cannot be undone, because the stock firmware cannot be read back.

### The USB tool

[led-name-badge-ls32](https://github.com/fossasia/led-name-badge-ls32) uploads to the
badge over USB from the command line. Its README documents the modes and animated
images, and `lednamebadge.py` is a second implementation of the data format.

### The board

In [badgemagic-hardware](https://github.com/fossasia/badgemagic-hardware),
`schematics/BadgeMagic.kicad_pcb` shows how the LEDs are mounted, which is what the
`.gif` previews imitate.

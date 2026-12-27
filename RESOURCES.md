# Resources

## Upstream

- [Badge Magic](https://badgemagic.fossasia.org/) is the official page. It links the app,
  the firmware, and the USB tool below.
- [badgemagic-app](https://github.com/fossasia/badgemagic-app) is the phone and desktop
  app. `lib/others/file_helper.dart` defines what Import accepts, `lib/models/` the saved
  badge file, `lib/view/save_badge_screen.dart` how ticked badges become slots, and
  `lib/others/data_to_bytearray_converter.dart` the bytes it sends over Bluetooth.
- [badgemagic-firmware](https://github.com/fossasia/badgemagic-firmware) is the open
  firmware. `BadgeBLE.md` documents the data format, which USB and Bluetooth share, and
  `src/animation.c` shows how each mode plays. Its README explains how to tell badge
  hardware apart and warns that flashing cannot be undone, because the stock firmware
  cannot be read back.
- [led-name-badge-ls32](https://github.com/fossasia/led-name-badge-ls32) is the USB
  command line tool. Its README documents the modes, the memory limit, and animated
  images, and `lednamebadge.py` is a second reading of the data format.
- [badgemagic-hardware](https://github.com/fossasia/badgemagic-hardware) is the open
  board design. `schematics/BadgeMagic.kicad_pcb` places the 484 LEDs as oblong parts
  turned 45 degrees on a square grid, which is the look the `.gif` previews draw.

## What the badge taught us

The upstream documents cover several badges and firmwares. These are the points where
they left a choice open or did not match the badge this repository was made on. Each
names the constant in `ledbadge.py` that holds the value.

- **Which firmware it runs.** The stock firmware names itself `LSLED` over Bluetooth and
  `wch.cn CH583` over USB, with a single HID interface. The open firmware names itself
  `LED Badge Magic` and adds a serial port. Both use USB ID `0416:5020`.
- **Frame width** (`FRAME_WIDTH`). In animation mode the stock firmware steps 48 columns
  per frame and shows the first 44. The open firmware steps 44, so a message built for
  one drifts sideways on the other.
- **Speed** (`FPS`). The stock firmware plays animation mode several times faster than
  the table in the USB tool, which was made on older badges. To measure it, upload one
  message per speed, each a loop with one frame fully lit, and count the flashes over
  twenty seconds.
- **Message length** (`MESSAGE_CHUNKS`). The header gives each message's length two
  bytes, and the USB tool fills a whole badge with one message. On this badge a message
  over the limit plays cut short, and every message after it shows shifted sideways or
  goes missing.
- **Memory** (`MEMORY`). The header and all messages share it. The USB tool warns that
  writing more damages older badges, and this was not tried here.
- **The date in the header.** The app and the USB tool fill it in. The badge plays the
  same with zeroes, which keeps the built files identical between builds.
- **USB.** A button press takes the badge off USB until it is plugged in again, so an
  upload needs it connected and untouched.

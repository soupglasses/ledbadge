"""Send a payload file to a badge connected over USB."""

import sys
from itertools import batched
from pathlib import Path

USB_ID = "00000416:00005020"
REPORT = 64


def find_badge() -> Path:
    for device in Path("/sys/class/hidraw").iterdir():
        if USB_ID in (device / "device/uevent").read_text():
            return Path("/dev") / device.name
    sys.exit("No badge found. Connect it over USB and switch it on.")


def main() -> None:
    data = Path(sys.argv[1]).read_bytes()
    with find_badge().open("wb", buffering=0) as badge:
        for report in batched(data, REPORT):
            # The leading zero is the HID report number.
            badge.write(b"\0" + bytes(report).ljust(REPORT, b"\0"))


if __name__ == "__main__":
    main()

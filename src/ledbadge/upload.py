"""Send a payload file to a badge connected over USB."""

import sys
from argparse import ArgumentParser
from itertools import batched
from pathlib import Path

USB_ID = "00000416:00005020"
REPORT = 64


def find_badge() -> Path:
    for device in Path("/sys/class/hidraw").iterdir():
        if USB_ID in (device / "device/uevent").read_text():
            return Path("/dev") / device.name
    sys.exit("No badge found. Plug it in again, and leave its buttons alone until the upload.")


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path, help="the badge.bin that a badge script built")
    data = parser.parse_args().payload.read_bytes()
    with find_badge().open("wb", buffering=0) as badge:
        for report in batched(data, REPORT):
            # The leading zero is the HID report number.
            badge.write(b"\0" + bytes(report).ljust(REPORT, b"\0"))

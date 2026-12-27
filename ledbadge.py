"""Draw animation frames for an 11x44 LED badge and encode them for the badge."""

import json
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import batched
from pathlib import Path

from PIL import Image, ImageDraw

ROWS, COLS = 11, 44
# The stock firmware steps 48 columns per animation frame and shows the first 44.
# The open firmware steps 44.
FRAME_WIDTH = 48
# Frames per second of the stock firmware's animation mode for speeds 1 to 8, counted on a
# badge: a frame lasts a whole number of 22 ms display refreshes.
FPS = tuple(1000 / (22 * refreshes) for refreshes in (18, 12, 9, 7, 5, 3, 2, 1))
MEMORY = 8192
SLOTS = 8
# The stock firmware misplaces every message that follows one longer than this.
MESSAGE_CHUNKS = 255
ANIMATION = 5

type Frame = set[tuple[int, int]]
type Sprite = list[str]


@dataclass(slots=True, kw_only=True)
class Message:
    name: str
    frames: list[Frame]
    speed: int

    @property
    def chunks(self) -> list[bytes]:
        """The frames side by side, cut into pieces 8 columns wide: one byte per row."""
        width = len(self.frames) * FRAME_WIDTH
        rows = [[False] * width for _ in range(ROWS)]
        for i, frame in enumerate(self.frames):
            for x, y in frame:
                if 0 <= x < COLS and 0 <= y < ROWS:
                    rows[y][i * FRAME_WIDTH + x] = True
        return [
            bytes(sum(bit << (7 - n) for n, bit in enumerate(row[x : x + 8])) for row in rows)
            for x in range(0, width, 8)
        ]

    @property
    def options(self) -> int:
        return (self.speed - 1) << 4 | ANIMATION


def load_sprites(path: Path) -> dict[str, Sprite]:
    """Read sprites from a text file: blocks split by blank lines, a name, then rows of # and ."""
    blocks = (block.splitlines() for block in path.read_text().strip().split("\n\n"))
    return {name: rows for name, *rows in blocks}


def draw(sprite: Sprite, x: int, y: int) -> Frame:
    return {
        (x + dx, y + dy)
        for dy, row in enumerate(sprite)
        for dx, pixel in enumerate(row)
        if pixel == "#"
    }


def text_width(font: dict[str, Sprite], text: str) -> int:
    return sum(len(font[char][0]) + 1 for char in text) - 1


def glyphs(font: dict[str, Sprite], text: str, x: int) -> Iterator[tuple[Sprite, int]]:
    """Each letter's sprite with the column it starts at, one dark column between letters."""
    for char in text:
        yield font[char], x
        x += text_width(font, char) + 1


def draw_text(font: dict[str, Sprite], text: str, x: int, y: int) -> Frame:
    return set().union(*(draw(sprite, left, y) for sprite, left in glyphs(font, text, x)))


def payload(messages: list[Message]) -> bytes:
    """Everything the badge stores, as sent over USB: the header, then every message."""
    if len(messages) > SLOTS:
        raise ValueError(f"{len(messages)} messages do not fit the badge's {SLOTS} slots")
    header = bytearray(64)
    header[:4] = b"wang"
    for i, message in enumerate(messages):
        if len(message.chunks) > MESSAGE_CHUNKS:
            limit = MESSAGE_CHUNKS * 8 // FRAME_WIDTH
            raise ValueError(f"{message.name} has {len(message.frames)} frames of at most {limit}")
        header[8 + i] = message.options
        header[16 + 2 * i : 18 + 2 * i] = len(message.chunks).to_bytes(2)
    data = bytes(header) + b"".join(chunk for message in messages for chunk in message.chunks)
    if len(data) > MEMORY:
        raise ValueError(f"{len(data)} bytes do not fit the badge's {MEMORY}")
    return data


def app_json(message: Message) -> str:
    """One saved badge, in the form the Badge Magic app exports and imports."""
    return json.dumps(
        {
            "messages": [
                {
                    "text": [chunk.hex().upper() for chunk in message.chunks],
                    "flash": False,
                    "marquee": False,
                    "speed": f"0x{message.options & 0xF0:02x}",
                    "mode": f"0x{ANIMATION:02x}",
                    "invert": False,
                }
            ]
        },
        separators=(",", ":"),
    )


def build(directory: Path, messages: list[Message]) -> None:
    """Write the files for USB and for the app, and previews of every message."""
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "badge.bin").write_bytes(payload(messages))
    for message in messages:
        (directory / f"{message.name}.json").write_text(app_json(message))
        preview_gif(message, directory / f"{message.name}.gif")
        preview_sheet(message, directory / f"{message.name}.png")


def _led(size: int, colour: str) -> Image.Image:
    """One LED as the badge mounts it: an oblong part turned 45 degrees."""
    fine = size * 4
    along, across = 0.29 * fine, 0.145 * fine
    corners = [
        (fine / 2 + end * along + side * across, fine / 2 - end * along + side * across)
        for end, side in ((1, 1), (1, -1), (-1, -1), (-1, 1))
    ]
    image = Image.new("RGB", (fine, fine), "black")
    ImageDraw.Draw(image).polygon(corners, fill=colour)
    return image.resize((size, size), Image.Resampling.LANCZOS)


def preview_gif(message: Message, path: Path) -> None:
    """The animation at the badge's frame rate, drawn the way the badge looks."""
    size = 12
    lit, unlit = _led(size, "#ff2a1a"), _led(size, "#2b0806")
    images = []
    for frame in message.frames:
        image = Image.new("RGB", (COLS * size, ROWS * size), "black")
        for y in range(ROWS):
            for x in range(COLS):
                image.paste(lit if (x, y) in frame else unlit, (x * size, y * size))
        images.append(image)
    duration = round(1000 / FPS[message.speed - 1])
    images[0].save(path, save_all=True, append_images=images[1:], duration=duration, loop=0)


def preview_sheet(message: Message, path: Path) -> None:
    """Every frame in order, four to a row, as plain dots for checking the drawing."""
    led, gap, per_row = 5, 6, 4
    width, height = COLS * led + gap, ROWS * led + gap
    lines = list(batched(message.frames, per_row))
    sheet = Image.new("RGB", (per_row * width + gap, len(lines) * height + gap), "#444")
    canvas = ImageDraw.Draw(sheet)
    for row, line in enumerate(lines):
        for column, frame in enumerate(line):
            left, top = gap + column * width, gap + row * height
            canvas.rectangle((left, top, left + COLS * led - 1, top + ROWS * led - 1), fill="black")
            for y in range(ROWS):
                for x in range(COLS):
                    box = (left + x * led + 1, top + y * led + 1)
                    box += (box[0] + led - 3, box[1] + led - 3)
                    canvas.ellipse(box, fill="red" if (x, y) in frame else "#2a2a2a")
    sheet.save(path)

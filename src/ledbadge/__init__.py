"""Draw animation frames for an LED badge and encode them for the badge."""

import json
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import batched, pairwise
from pathlib import Path

from PIL import Image, ImageDraw

ROWS, COLS = 11, 44
# Columns the stock firmware advances per animation frame. It shows only the first COLS.
# The open firmware advances COLS, so a message built for one drifts sideways on the other.
FRAME_WIDTH = 48
# Frames per second by speed, measured in the stock firmware's animation mode, where a
# frame lasts a whole number of display refreshes.
FPS = tuple(1000 / (22 * refreshes) for refreshes in (18, 12, 9, 7, 5, 3, 2, 1))
# The upstream USB tool warns that writing more than this damages the display.
MEMORY = 8192
SLOTS = 8
# The stock firmware misplaces every message that follows one longer than this.
MESSAGE_CHUNKS = 255
ANIMATION = 5

type Frame = set[tuple[int, int]]
type Sprite = list[str]
type Font = dict[str, Sprite]


def load_sprites(path: Path) -> dict[str, Sprite]:
    """Read sprites from a text file: blocks split by blank lines, a name, then rows of # and ."""
    blocks = (block.splitlines() for block in path.read_text().strip().split("\n\n"))
    return {name: rows for name, *rows in blocks}


def load_font(name: str) -> Font:
    """A font that comes with the package."""
    font = load_sprites(Path(__file__).parent / f"fonts/{name}.txt")
    font[" "] = font.pop("space")
    return font


REGULAR, BOLD = load_font("regular"), load_font("bold")


def draw(sprite: Sprite, x: int, y: int) -> Frame:
    return {
        (x + dx, y + dy)
        for dy, row in enumerate(sprite)
        for dx, pixel in enumerate(row)
        if pixel == "#"
    }


def text_width(font: Font, text: str) -> int:
    return sum(len(font[char][0]) + 1 for char in text) - 1


def glyphs(font: Font, text: str, x: int) -> Iterator[tuple[Sprite, int]]:
    for char in text:
        sprite = font[char]
        yield sprite, x
        x += len(sprite[0]) + 1


def draw_text(font: Font, text: str, x: int, y: int) -> Frame:
    return {pixel for sprite, left in glyphs(font, text, x) for pixel in draw(sprite, left, y)}


def _led(size: int, color: str) -> Image.Image:
    """One LED as the badge mounts it: an oblong part turned 45 degrees."""
    fine = size * 4
    along, across = 0.29 * fine, 0.145 * fine
    corners = [
        (fine / 2 + end * along + side * across, fine / 2 - end * along + side * across)
        for end, side in ((1, 1), (1, -1), (-1, -1), (-1, 1))
    ]
    image = Image.new("RGB", (fine, fine), "black")
    ImageDraw.Draw(image).polygon(corners, fill=color)
    return image.resize((size, size), Image.Resampling.LANCZOS)


@dataclass(slots=True, kw_only=True)
class Message:
    name: str
    frames: list[Frame]
    speed: int

    @property
    def chunks(self) -> list[bytes]:
        """The frames side by side, in the pieces the badge stores."""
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

    def app_json(self) -> str:
        """One saved badge, in the form the Badge Magic app exports and imports."""
        return json.dumps(
            {
                "messages": [
                    {
                        "text": [chunk.hex().upper() for chunk in self.chunks],
                        "flash": False,
                        "marquee": False,
                        "speed": f"{self.options & 0xF0:#04x}",
                        "mode": f"{ANIMATION:#04x}",
                        "invert": False,
                    }
                ]
            },
            separators=(",", ":"),
        )

    def write_gif(self, path: Path) -> None:
        """The animation at the badge's frame rate, drawn the way the badge looks."""
        size = 12
        lit, unlit = _led(size, "#ff2a1a"), _led(size, "#2b0806")
        images: list[Image.Image] = []
        for frame in self.frames:
            image = Image.new("RGB", (COLS * size, ROWS * size), "black")
            for y in range(ROWS):
                for x in range(COLS):
                    image.paste(lit if (x, y) in frame else unlit, (x * size, y * size))
            images.append(image)
        # A GIF times frames in hundredths of a second, so each frame ends on the nearest one.
        tick = 100 / FPS[self.speed - 1]
        ends = [10 * round(tick * n) for n in range(len(images) + 1)]
        duration = [end - start for start, end in pairwise(ends)]
        images[0].save(path, save_all=True, append_images=images[1:], duration=duration, loop=0)

    def write_sheet(self, path: Path) -> None:
        """Every frame in order, as plain dots for checking the drawing."""
        led, gap, per_row = 5, 6, 4
        width, height = COLS * led + gap, ROWS * led + gap
        lines = list(batched(self.frames, per_row))
        sheet = Image.new("RGB", (per_row * width + gap, len(lines) * height + gap), "#444")
        canvas = ImageDraw.Draw(sheet)
        for row, line in enumerate(lines):
            for column, frame in enumerate(line):
                left, top = gap + column * width, gap + row * height
                inside = (left, top, left + COLS * led - 1, top + ROWS * led - 1)
                canvas.rectangle(inside, fill="black")
                for y in range(ROWS):
                    for x in range(COLS):
                        x0, y0 = left + x * led + 1, top + y * led + 1
                        color = "red" if (x, y) in frame else "#2a2a2a"
                        canvas.ellipse((x0, y0, x0 + led - 3, y0 + led - 3), fill=color)
        sheet.save(path)


def payload(messages: list[Message]) -> bytes:
    """Everything the badge stores, as sent over USB."""
    if len(messages) > SLOTS:
        raise ValueError(f"{len(messages)} messages do not fit the badge's {SLOTS} slots")
    # The date stays zero, which the badge accepts, so a rebuild gives identical files.
    header = bytearray(64)
    header[:4] = b"wang"
    for i, message in enumerate(messages):
        if not 1 <= message.speed <= len(FPS):
            raise ValueError(f"{message.name} has speed {message.speed} of 1 to {len(FPS)}")
        if len(message.chunks) > MESSAGE_CHUNKS:
            limit = MESSAGE_CHUNKS * 8 // FRAME_WIDTH
            raise ValueError(f"{message.name} has {len(message.frames)} frames of at most {limit}")
        header[8 + i] = message.options
        header[16 + 2 * i : 18 + 2 * i] = len(message.chunks).to_bytes(2)
    data = bytes(header) + b"".join(chunk for message in messages for chunk in message.chunks)
    if len(data) > MEMORY:
        raise ValueError(f"{len(data)} bytes do not fit the badge's {MEMORY}")
    return data


def build(script: str, messages: list[Message]) -> None:
    """Write the files for USB and for the app, and previews of every message."""
    directory = Path("dist") / Path(script).stem
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "badge.bin").write_bytes(payload(messages))
    for slot, message in enumerate(messages, 1):
        name = f"{slot}-{message.name}"
        (directory / f"{name}.json").write_text(message.app_json())
        message.write_gif(directory / f"{name}.gif")
        message.write_sheet(directory / f"{name}.png")

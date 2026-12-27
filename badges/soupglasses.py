"""Three messages: @soupglasses, Sofie with she/her, and finnes.dev."""

from itertools import count, islice
from pathlib import Path
from random import Random

from ledbadge import (
    COLS,
    ROWS,
    Frame,
    Message,
    build,
    draw,
    draw_text,
    glyphs,
    load_sprites,
    text_width,
)

ROOT = Path(__file__).parent.parent
REGULAR = load_sprites(ROOT / "assets/regular.txt")
BOLD = load_sprites(ROOT / "assets/bold.txt")
SPRITES = load_sprites(ROOT / "assets/sprites.txt")


def shift(frame: Frame, dx: int, dy: int) -> Frame:
    return {(x + dx, y + dy) for x, y in frame}


def roll(old: Frame, new: Frame) -> list[Frame]:
    """The old picture leaving over the top while the new one follows from below."""
    return [shift(old, 0, -rows) | shift(new, 0, ROWS - rows) for rows in (2, 5, 8, 10)]


def soupglasses() -> list[Frame]:
    """Steam sweeps in soup beside "@soup", then glasses that look about, then clears."""
    random = Random(1)

    def soup(t: int) -> Frame:
        rise = t // 2
        steam = {
            (x + (y + rise) // 2 % 2, y) for x in (3, 6, 9) for y in range(5) if (y + rise) % 5 != 0
        }
        return steam | draw(SPRITES["bowl"], 1, 6) | draw_text(REGULAR, "@soup", 15, 1)

    def glasses(look: str) -> Frame:
        x, y = 0, 3
        eye = SPRITES[f"eye-{look}"]
        frame = draw(SPRITES["glasses"], x, y) | draw(eye, x + 1, y + 2) | draw(eye, x + 7, y + 2)
        return frame | draw_text(REGULAR, "glasses", 13, 1)

    def sweep(old: Frame, new: Frame, front: int) -> Frame:
        """A band of steam crossing to the right, with the new picture behind it."""
        end = front + 10
        noise = {(x, y) for x in range(front, end) for y in range(ROWS) if random.random() < 0.45}
        ahead = {(x, y) for x, y in old if x >= end}
        behind = {(x, y) for x, y in new if x < front}
        return ahead | noise | behind

    soups = map(soup, count())
    looks = (("left", 4), ("right", 4), ("left", 3), ("centre", 2), ("closed", 2), ("centre", 3))
    return [
        *(sweep(set(), next(soups), front) for front in range(-6, COLS, 15)),
        *islice(soups, 9),
        *(sweep(next(soups), glasses("left"), front) for front in range(-6, COLS, 12)),
        *(glasses(look) for look, frames in looks for _ in range(frames)),
        *(sweep(glasses("centre"), set(), front) for front in range(0, COLS + 15, 15)),
    ]


def sofie() -> list[Frame]:
    """ "Sofie" between two sparkles rolls in, over to "she/her", and out."""
    sparkles = draw(SPRITES["sparkle-large"], 1, 0) | draw(SPRITES["sparkle-small"], 39, 7)

    def wave(font: dict, text: str, y: int, t: int) -> Frame:
        """The text centred, with the letter at position t lifted by one row."""
        letters = enumerate(glyphs(font, text, (COLS - text_width(font, text)) // 2))
        return set().union(*(draw(sprite, x, y - (i == t)) for i, (sprite, x) in letters))

    def name(t: int) -> Frame:
        return sparkles | wave(BOLD, "Sofie", 1, (t - 2) // 2)

    def pronouns(t: int) -> Frame:
        return wave(REGULAR, "she/her", 2, (t - 1) // 2)

    return [
        *roll(set(), name(0)),
        *(name(t) for t in range(13)),
        *roll(name(13), pronouns(0)),
        *(pronouns(t) for t in range(15)),
        *roll(pronouns(15), set()),
    ]


def finnes_dev() -> list[Frame]:
    """A block cursor types "finnes.dev" in bold, shows it whole as a link, and erases it."""
    text = "finnes.dev"
    cursor_width = 5

    def cursor(x: int) -> Frame:
        return {(x + dx, y) for dx in range(cursor_width) for y in range(1, 10)}

    def typed(count: int, blink: bool = True) -> Frame:
        """The first letters, moved left as far as it takes to keep the cursor in view."""
        end = text_width(BOLD, text[:count]) + 3
        frame = draw_text(BOLD, text[:count], 1, 1)
        if blink:
            frame |= cursor(end)
        return shift(frame, min(0, COLS - cursor_width - 1 - end), 0)

    def link(underline: int) -> Frame:
        """The whole address, with an underline drawn from the left."""
        length = min(underline, text_width(REGULAR, text))
        return draw_text(REGULAR, text, 0, 1) | {(x, 9) for x in range(length)}

    whole = link(COLS)

    def erased(x: int) -> Frame:
        """The cursor on its way back to the start, with nothing left behind it."""
        return {(px, py) for px, py in whole if px < x} | cursor(x)

    return [
        *(typed(count) for count in (0, 1, 1, 2, 3, 3, 4, 5, 5, 6)),
        typed(6, blink=False),
        typed(6),
        *(typed(count) for count in (7, 7, 8, 9, 9, 10)),
        typed(10, blink=False),
        typed(10),
        *roll(typed(10), link(0)),
        *(link(15 * t) for t in range(1, 4)),
        *[whole] * 8,
        *(erased(x) for x in (35, 24, 13, 2)),
        set(),
    ]


if __name__ == "__main__":
    build(
        ROOT / "dist/soupglasses",
        [
            Message(name="1-soupglasses", frames=soupglasses(), speed=4),
            Message(name="2-sofie", frames=sofie(), speed=4),
            Message(name="3-finnes-dev", frames=finnes_dev(), speed=4),
        ],
    )

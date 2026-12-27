---
name: make-badge
description: Designs, draws, builds, and uploads animated messages for the LED name badge in this repository. Use when asked to make a new badge, to add or change a message, or to put a badge on the device.
---

# Make a badge

A badge is a script in `badges/` that draws up to eight messages and builds their files.
`badges/soupglasses.py` is the worked example: read it before writing another.

## 1. Settle the content

Each message needs its text and its slot. Ask for what the request leaves open, and take
the rest of the design on yourself.

## 2. Design within the display

- The display is 44 columns by 11 rows, and an LED is either lit or dark.
- Frames are scarce: the constants at the top of `ledbadge.py` limit one message and
  all of them together, and the build stops when they do not fit. Still frames cost the
  same as moving ones, so a hold of one second costs as many frames as `FPS` gives the
  message's speed. A slower speed makes the same frames last longer and move in coarser
  steps.
- `assets/bold.txt` reads from furthest away and fits five or six letters.
  `assets/regular.txt` fits ten or eleven. A longer text needs an idea of its own: two
  screens with a transition, or a line that moves while it is typed.
- Give each message one small picture or character with a life of its own, such as
  steam that rises or eyes that look around. Plain text with an effect on top reads as
  weak next to it.
- Let a word stand still for about a second before it changes, and spend four to six
  frames on a transition.
- Bring each message in from an empty display and take it out to one, with a transition
  that belongs to its picture. The badge plays a message on repeat and also plays all
  of them in turn, and both read as jerks when a message starts or ends mid-picture.

## 3. Draw and build

1. Add the glyphs and pictures the messages need to `assets/`.
2. Write `badges/<name>.py` with one function per message that returns its frames. A
   frame is the set of lit `(x, y)` positions, so pictures combine with `|`, `&` and
   `-`.
3. Build with `uv run -m badges.<name>`.
4. Read `dist/<name>/<message>.png` for every message and fix what the drawing shows.

## 4. Put it on the badge

1. Ask for the badge to be connected over USB, then run
   `uv run upload.py dist/<name>/badge.bin`.
2. When the upload reports no badge, ask for it to be plugged in again: a button press
   takes it off USB.
3. Say what each slot should show and ask what looks wrong. Change the frames from the
   answer, rebuild, and upload again until the wearer is content.

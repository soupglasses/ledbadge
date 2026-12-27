# LED Badge

This project draws animated messages for an LED name badge that someone wears. A message
works when a person a meter away reads it at a glance and enjoys watching it. Only the
wearer can judge that, on the badge itself: a preview shows the drawing, but not the
brightness, the glare, or how fast the motion feels.

To make, change, or upload a message, follow `.agents/skills/make-badge/SKILL.md`.
Before you change how messages are encoded, timed, or sent, read the comments on the
constants in `src/ledbadge/__init__.py`, which record where the stock firmware departs
from what upstream documents, and find the upstream documents through
[RESOURCES.md](RESOURCES.md).

## The drawings

- Draw letters and pictures as text sprites, so that a person can see a shape and
  correct it in the file that holds it. Scripts place the sprites and move them.
- Look at every frame you changed in the `.png` preview before you upload it or call it
  done. A flaw in a shape is plain there and hidden in the code.
- Rebuild the previews in the same change as the drawing, so that the README shows what
  the code draws. It shows the `.gif` previews, the only files in `dist/` that git
  tracks.

## The wearer and the badge

- You cannot see the badge, so what the wearer sees is your result. After each upload,
  say what should appear, ask one open question about it, and work from the answer as
  given.
- Build for the firmware the badge already has. Replace it only when the wearer asks for
  that, because the stock firmware cannot be put back.

## Language

Write documentation, comments, and names in US English, even when your other
instructions use British spelling.

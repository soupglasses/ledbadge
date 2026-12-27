# Badge

Animated messages for a FOSSASIA Badge Magic LED name badge. [README.md](README.md)
explains what the badge can do and the commands, and [RESOURCES.md](RESOURCES.md) lists
the upstream projects and where this badge differs from them. To make or change a badge,
follow `.agents/skills/make-badge/SKILL.md`.

## Aim

A message works when someone a metre away reads it at a glance and enjoys watching it.
The person wearing the badge is the judge of that, on the badge. The previews show the
drawing, and they do not show brightness, glare, or how fast the motion feels.

## Rules

- Draw letters and pictures as sprites in `assets/`, where the shape is visible in the
  text, and position them from the badge's script. Add a glyph to a font when a text
  needs one, at that font's height.
- After changing frames, build the badge and read the `.png` of each changed message
  frame by frame before uploading or reporting. Pixel drawings fail in ways the code
  does not show, such as a letter touching the edge or two shapes merging.
- Of the build output in `dist/`, git tracks only the `.gif` previews, which the README
  shows. Change them only by building, in the same change as the script or asset that
  produced them.
- Only the person holding the badge can see it. After an upload, tell them what should
  appear, ask what they see once, and work from the answer as given.
- Leave the badge's firmware alone unless asked to replace it, because the stock
  firmware cannot be put back.

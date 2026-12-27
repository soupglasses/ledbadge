---
name: make-badge
description: Designs, draws, builds, and uploads animated messages for the LED name badge in this repository. Use when asked to create a badge script, to add or change a message, or to put messages on the badge.
---

# Make a badge

A script in `badges/` draws all the messages of one upload. Read
[README.md](../../../README.md) for the commands and `src/ledbadge/__init__.py` for the
drawing functions, limits, and speeds. The existing scripts show how a script is put
together. Their designs were made for their own texts, so design each new message for
what it says.

## Settle the content

The wearer decides what the messages say and in which order they play. Ask when the
request leaves that open. The design is yours: make a choice and let the wearer react to
it on the badge, which is easier than describing a design in advance.

## Design for a glance

- Give reading the most time. A passerby looks for a moment, so show text whole and
  still for long enough to read it before anything changes.
- Use the heaviest font the text fits in, because it reads from farthest away. When a
  text fits in neither font, divide it into parts that make sense alone, or move it
  through the display slowly enough to read.
- Use motion to draw the eye to the text. One small picture that moves beside still text
  holds attention better than an effect on the letters.
- Keep a transition just long enough to be seen as movement, so that the frames it
  saves go to the text.
- Plan the frames of all messages together, because they share the badge's memory and a
  still frame costs as much as a moving one. A slower speed makes the same frames last
  longer and the motion less smooth.
- Let each message enter an empty display and leave it empty. The badge repeats one
  message or plays all of them in turn, so a last frame runs straight into a first
  frame.

## Draw and build

1. Draw the pictures as sprites in a text file beside the script. Add a glyph to a font
   in `src/ledbadge/fonts/` only for a character the font lacks, at the font's height.
2. Build, then read the `.png` preview of each message from the first frame to the last.
   Correct the drawing and build again until every frame shows what you meant.

## Put it on the badge

1. An upload replaces every message on the badge, so include every message the wearer
   wants to keep in the script.
2. Ask the wearer to plug the badge in just before you upload and to leave its buttons
   alone, because a button press disconnects it from USB. When the upload finds no
   badge, ask for it to be plugged in again.
3. Change the messages from what the wearer reports, and upload again until the wearer
   is content. When the badge and a preview disagree, the badge is right.

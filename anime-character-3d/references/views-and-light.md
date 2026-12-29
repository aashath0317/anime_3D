# Shapes for each view, light, lines

## Views
Blend shape keys by camera angle, all with soft curves: `front` (0 to 30 degrees), three-quarter as resting shape, `side` (42 to 86), `back` (128 to 162). Allowed changes: small moves in depth - the front of the face turns further back at the side view, the far cheek gets slimmer and the ear comes closer to the side strand in three-quarter. **Never change the height, length or size of anything while the camera turns** (bun, ponytail, ears, scarf): the eye sees it at once. Measure it: for every 15 degrees take top, lower end and middle of each hair part; bun and ponytail must stay at 0.00, everything else below .05 in height. A slow full turn must not jump at any angle: compare each picture with the next one.

**Moved parts turn with their new place.** The side view turns the front of the face backwards, more the further out a point lies. A closed lash or a wide open mouth lies further out than at rest, so with the turn of the old place it sinks into the skin. For every pose key make a second key `<name>Side` = turn at the new place - turn at the old place, and set it to `<name> x side` after each change of face or camera. Check closed eyes, laughing and shouting at exactly 90 degrees.

## Light
- Emission only: one light colour, one dark colour, hard edge. No world light and no real shadows on the figure.
- Face and hair are lit through simple smoothed directions stored as attribute, so that there is one clean edge. A front view needs almost no shade on the face.
- Drawn shade: under the fringe (same outlines, moved down; close thin slits), under the chin over the whole front of the neck, lids, below the nose, folds.
- Light turns with the camera when the camera goes round a standing figure.

## Lines
Inverted hull, near-black (#08080B), about .06 units on the head and .08 on the body. Zero thickness round eyes and mouth (own lines there). Fade out at roots, never at the top of the head or the outline has a hole.

## Blender traps
New shape keys can start switched on: set value 0. Attributes and keys must exist before points are merged. A decal needs .05 distance or it flickers. A mouth or eye hole needs the outline's thickness masked for 46 to 70 px round it.

# Shapes for each view, light, lines

## Views
Blend shape keys by camera angle, all with soft curves: `front` (0 to 30 degrees), three-quarter as resting shape, `side` (42 to 86), `back` (128 to 162). Allowed changes: small moves in depth - the front of the face turns further back at the side view, the far cheek gets slimmer in three-quarter. The ear sits on the bone and never moves. **Never change the height, length or size of anything while the camera turns** (bun, ponytail, ears, scarf): the eye sees it at once. Measure it: for every 15 degrees take top, lower end and middle of each hair part; bun and ponytail must stay at 0.00, everything else below .05 in height. A slow full turn must not jump at any angle: compare each picture with the next one.

**Moved parts turn with their new place.** The side view turns the front of the face backwards, more the further out a point lies. A closed lash or a wide open mouth lies further out than at rest, so with the turn of the old place it sinks into the skin. For every pose key make a second key `<name>Side` = turn at the new place - turn at the old place, and set it to `<name> x side` after each change of face or camera. Check closed eyes, laughing and shouting at exactly 90 degrees.

**Check the views between the drawings.** Front, side and back can match and the view between side and back still looks bad, because nobody drew it. Look at every 45 degrees. When a view is missing, ask the user for one more picture of exactly this angle instead of guessing.

## Light
- Emission only: one light colour, one dark colour, hard edge. No world light and no real shadows on the figure.
- Face and hair are lit through simple smoothed directions stored as attribute, so that there is one clean edge. A front view needs almost no shade on the face.
- Drawn shade: under the fringe (same outlines, moved down; close thin slits), under the chin over the whole front of the neck, lids, below the nose, folds.
- Light turns with the camera when the camera goes round a standing figure.

## Lines
Inverted hull, near-black (#08080B), about .06 units on the head and .08 on the body. Zero thickness round eyes and mouth (own lines there). Fade out at roots, never at the top of the head or the outline has a hole.

Fold lines and seams are thin tubes on the cloth. **Their outside must look outwards** (measure the signed volume, flip when negative). Turned inside out they show only a thin broken rim, and the whole drawing looks weak and torn. An open cloth edge has no outline of its own: roll it in by two rows, or draw a dark band of 2 px along the edge in the material.

**Calm shade.** Light on the true normals of a remeshed form gives a wobbly edge. Smooth the normals over the net (8 rounds for small parts, 26 for coat and boots) and set them as custom normals. A drawn shadow that is thrown from the front must not end where the form turns away sideways: hold its sideways coordinate before that place and end it on a line of equal depth.

## Blender traps
New shape keys can start switched on: set value 0. Attributes and keys must exist before points are merged. A decal needs .05 distance or it flickers. A mouth or eye hole needs the outline's thickness masked for 46 to 70 px round it.

## The eye from the side

- The iris becomes a narrow oval (about half as wide as high, a third of the width of the eye) and sits at the front edge of the eye. A wide, round iris in the middle looks at the camera, not forward.
- The inner corner is out of sight. The upper lash ends at the front edge with a short tip and does not run down round the corner; the white meets the skin there without a line.
- The iris slides over the ball, also in the side key. Moved off the ball it shows through the closed lid: always check asleep and laughing from the side.
- Do this in the side key only. Give the small iris (shock) and the closed lid their own side correction, or they are squeezed twice.

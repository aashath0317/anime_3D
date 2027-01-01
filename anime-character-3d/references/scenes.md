# A whole scene after a reference film

A reference film is studied on the own computer: length, framing, movement and reason of every shot. It is never copied into the result and never sent anywhere. Own people, own place, and another story before anything is published.

## Order

1. **Shot list first.** For every shot: seconds, what the camera shows, how it moves, and why the shot exists. Cuts are found by the colour distribution, not by eye.
2. **Movement once, cameras many times.** Bake the movement as plain points (one file per picture, every visible part). All shots use the same baked movement: 44 pictures of a walk carry ten shots. Slow acting is baked on every second picture, points go straight in between.
3. **Cameras by numbers.** Measure where the eyes of the person are in the reference (share of width and height) and how high a head is. Then: picture height in units = head height / share; middle of the picture = eye + (share - 0.5) times the size. Mean position over the whole movement, not one picture.
4. **Close shots need more movement than wide ones.** In a close shot the head goes up and down by nearly the whole picture height. Move the baked figure as a whole (down and to the front at the same time) instead of baking again. For a quiet close shot take a part of the movement away.
5. **Layers:** place, people, falling snow, light. A camera that stands still needs one picture of the place. In close shots the place is out of focus: round soft spots, not a smear.
6. Ten test pictures of all shots on one sheet, next to the reference, before the long render.
7. Draw 8 pixels more than the picture on every side and cut them off, so no outline sticks to the border.

## Other faces on a baked movement

Every expression is kept as a difference in the coordinates of the head and added with the turn of the head. Speech: a list of moments and mouth shapes, each comes and goes softly. Blinks are short bells (0.06 s).

**Wide eyes:** the lid goes up, a drawn lash often stays behind and cuts through the iris. Find the real edge in every picture (looking from the front: where eyeball changes to skin) and lay the lash on it.

## Winter wood (`scripts/forest.py`)

`larch`, `bush`, `wood` (scatter with a minimum distance and a free way), `ground` (soft hills, hollows, footprints), `vn` (noise without pattern), `Look` (colour of the mist, where it begins, how deep it is). Flat colours, no light sources, 0.3 seconds a picture. Mist makes the depth: the farther, the closer to one colour.

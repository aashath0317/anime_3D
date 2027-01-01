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

**Exact points.** A difference may only be added to the same points it was measured on. Parts that were hidden or cut off change the order: find every point again by its rest position, and stop when one has no partner.

## Things in the hands and on the back

- **Cloth in a hand:** the palm stays outside the cloth (distance = thickness of the cloth + half a finger), the fingers nearly straight (5 to 10 degrees per joint). With more bend the tips sink in and look cut off. Look at one large picture of the hand before rendering the shot.
- **Load on the back:** the upper body leans forward, both hands hold the straps in front of the chest, so the arms do not swing. Basket and straps are baked with the chest, a little late.

- **A hand round a stick** (broom, pole): three directions decide it. Along the stick; from wrist to fingers, at a right angle to the stick; the palm is the cross product of both. Wrist = point on the stick, minus 1.75 units along the hand, minus 0.6 along the palm (chin to eye 2.73). Fingers 0.8 to 0.9 closed. Both hands hang on the stick, the stick moves, not the other way round.

## Following a far person with the camera

Write down where the person stands in the picture in the reference at the start and at the end (share of the width). The person walks on an arc round the camera with the speed of the steps; the direction of the camera is calculated from that share in every picture. A camera turned by feeling overtakes the person.

## Turning round, stopping, running off

- **Turn on the spot:** never turn the whole figure on sliding feet. First the head (0.35 s), then foot, other foot, first foot again, each lifted, each 70 to 140 degrees; the body turns between them.
- **Stop:** the phase of the step follows the way, so the steps get slower with the speed. The head goes a little too far and comes back.
- **Shock:** 0.13 to 0.16 s, head back, shoulders up, eyes wide; then half of it fades in 0.7 s. That one may look like a jump in the measurement.
- From the side turn the camera 16 degrees to the front, or a wide eye cannot be seen.

## Many cameras, one place

Build a street once and put all cameras of the scene in it. Houses from boxes with one function (posts, bars, paper, two snowy roofs), detail only near the camera. From the picture of the reference: the heads of near and far people give the height of the camera and the horizon. If the distance between two people does not fit both shots, move them for each shot, nobody notices.

**Far people get a pattern of false lines on their clothes.** The renderer rounds depth to 16 bit before it is saved, so a 32 bit file does not help: at 64 units the steps are 0.03, at 200 units 0.125. Subtract a fixed number from the depth inside the measuring material, only behind a limit, so every person is measured between 30 and 70. Near people stay as they are.

## A feeling that speaks

Angry plus "ah" added together opens the jaw twice and pushes the tongue through the gap. Mix feeling and speech shape to ONE face, bake that as one difference, and fade between the silent face and these. Brows belong to the feeling, the mouth to the speech shape.

A friendly answer needs more than the corners of the mouth: lift the brows a little too, or a serious face stays serious.

## Night

Change the colours of the materials, not the brightness of the finished picture: snow in grey blue (36 50 64 to 136 162 178), wood nearly black, mist darker than the snow. People are multiplied with about 0.56 red, 0.66 green, 0.74 blue. One warm window: a flat warm colour behind it and a soft glow over its edge. In a warm room the light falls from one side over face and jacket as a soft slope.

## Focus from near to far

Real lens blur in Blender: the focus distance goes from the near thing to the far person in 1.5 to 2 seconds, with a soft start and end. In the middle of the way the lens opens a little more, so one sees the change. The camera turns at the same time.

## Speed

- Outlines: `lines_near` works only where the figures are. The same lines, for a small figure many times faster.
- Thousands of trees: one mesh for all of a group, and the height of the ground for all places in one call. Asking for every tree alone made 9 seconds into more than 3 minutes.
- Pictures are made by one program and outlined by three others at the same time. A helper renames a file before it takes it, so nobody takes it twice.

## Winter wood (`scripts/forest.py`)

`larch`, `bush`, `wood` (scatter with a minimum distance and a free way), `ground` (soft hills, hollows, footprints), `vn` (noise without pattern), `Look` (colour of the mist, where it begins, how deep it is). Flat colours, no light sources, 0.3 seconds a picture. Mist makes the depth: the farther, the closer to one colour.

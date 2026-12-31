# Movement, face and film

For a figure that is already modelled. Tools: `scripts/motion.py` (its test: `python motion.py`), lines with `scripts/depthlines.py`.

## Make a light copy first

One script turns the finished figure into the moving one: hair locks to 34 rings of 22 points, clothes and shoes decimated (1.2 million points -> 330,000), hands apart from the head. No part may hold empty (NaN) points: check every part, one bad lock makes the whole picture fail. A picture then needs about 0.2 s for skeleton, cloth, hair and face.

## Skeleton

- Weights come from position, with soft borders of about one unit at neck, waist, elbow and knee. Rigid things (bracer, pouch, boot top) belong to one bone.
- Clothes that hide an arm often have no upper sleeve. Before he swings the arms, build the sleeve up into the shoulder, or it ends in an open tube.
- Legs in contact with the ground are led by the foot (`Step`, `leg`), legs in the air or lying by angles.
- A fall is pelvis first: height, tilt and time of the landing are set, limbs follow 2 to 4 pictures late, the body sinks in and comes up a little.

## Mouth and lids

- Closed lips are one skin. Cut it open along the lip line (`bisect_plane`, then `split_edges`), give each new edge its side (above, below), delete the old inside. Without the cut the skin stretches over the open mouth.
- The opening is full in the middle and zero at the corner: `sqrt(1-(x/corner)^2.2)`. The corner goes down with a quarter of the jaw. Behind the opening a dark room, upper teeth, lower teeth only when the lip shows them, one line round the opening.
- The shadow caster of the head must open with the jaw, or the chin gets shadow spots.
- The lid moves only the skin in front of the ball. Points of the socket behind the ball stay, or they come out through the iris.
- Tired and afraid: mouth corners down (smile -0.5 to -0.8), brows up at the nose. With neutral corners an open mouth looks like a smile.
- Eyes go first, the head follows 0.1 to 0.2 s later, chest last and least. A blink lies in the turn of the head.

## Cloth

- Measure the grid from the finished cloth with rays from outside. Stop when the hit jumps to the far side: the ray has gone under the hem. The grid must give the resting form back exactly: compare standing still with the original before anything moves.
- A slit skirt is woven from separate panels, joined only above the slit.
- After the cloth is laid over the figure, check the finished points once more: outside the limbs, and outside the real trousers along the cloth's own direction. The nearest point is wrong between the legs. A cloak over a shirt is pushed away from the chest axis: its edge curls, and pushing along the edge's own direction tears the opening.
- Lining and outside keep their distance when they are pushed, or the shade turns into speckles.
- A cloak calms with `calm=.955`, a skirt with `.985`. Flaps that jump from side to side between two pictures need more calm.

## Light and lines in a moving film

- Two suns: one that only he gets, one for the place. Tree shadows running over the face flicker.
- Cloth does not cast shadow on itself.
- From the side: light from the camera's side gives patches on a lowered face; from behind the camera and 30 degrees tilted it gives one clean edge along the jaw. Try five directions on three pictures before drawing the shot.
- Far figure: scale the depth by `pixels per unit / 95` before `lines`, or slopes fill with ink. Close-up: half the resolution is enough and four times faster.
- What stands in front of him (snow, trunk) gets no line from him. Test this rule on a picture where he stands before a far background: a rule that is too wide eats his outline.
- While lines are measured, a flat lid closes the open mouth, and no measured line is drawn close around it: the mouth has its own line.

## Camera

- Follow the middle way of the head over one step and take only 40 % of each bounce.
- Aim at the real place of the head from the skeleton, never at a guessed height.
- Small irregular shake for running (0.3 units), nearly none for quiet pictures.

## Snow, breath

- Snow keeps prints: a height field that is pressed down by feet and body, with a small rim. The pressed volume tells how much snow flies.
- Flakes have a fixed place in the world and are projected with the camera; two boxes, near and far, the near ones soft.
- Flying lumps: uneven, small, blue below and white above, plus soft powder. Round big dots look like foam.
- Breath: soft clouds from the mouth in the rhythm of the jaw.

## Order of work

Three pictures of every shot first, on one sheet, corrected until all are right. Then every picture. Learn rhythm, distances and camera from films, never their figures, places or pictures.

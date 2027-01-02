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

The stages of a feeling, with numbers: `face-acting.md`.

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

## From one feeling to the next

A face that changes everywhere at the same time looks like a mask being exchanged. Each part has its own start and its own speed:

| Part | Starts after | Speed against the brows |
|---|---|---|
| gaze (the eye jumps) | 0, it is the first | 0.09 s, always |
| brows, lids | 0 to 0.02 s | 1 |
| cheeks, nose | 0.07 s | 1.1 |
| mouth, jaw | 0.10 to 0.12 s | 1.1 |
| head | 0.05 s, follows the gaze a little | 1.7 |

- **Length of a change:** fright 0.22 to 0.26 s, ordinary 0.35 s, sad, tired, relieved 0.5 to 0.6 s, a yawn 0.75 s. Brows and mouth go about 5 % too far and come back, lids never (they would cut into the eye).
- Left and right are never exactly together (0.02 to 0.04 s).
- **Blinks** (shut in 0.085 s, closed 0.04 s, open in 0.16 s) belong to a change of gaze or feeling. While the lid is down, widened eyes go back.
- **Nothing stands still:** small jumps of the eye by 1 degree every half second, a slow drift of the head below 1 degree, breath.
- Laughing: jaw and head shake together about 4 times a second and get weaker. Shouting: the jaw opens and closes in syllables. Sobbing: a short gasp every 1.2 s, a trembling jaw between.
- The tongue comes after the jaw and is back before the jaw closes.
- **Running water** is built new for every picture from its way down the cheek: it stops, runs on, the second eye follows later, and at the end it gets thinner and dries. Blush, rings and drops fade or swell. Nothing is only switched on.
- Rendering: one animation run with the pose set in a handler before each picture (`frame_change_pre`, persistent data) gives the same pictures in half the time of single renders. Two or three Blenders at once; when the memory of the graphics card is full, more of them are slower.

## The same body in near and far shots

- Small living movements (sway, breathing) belong to the size of the shot. What keeps a whole figure alive throws a mouth across a quarter of a very close picture: take it down to a quarter there.
- A new posture (more lean) moves the head. Move the whole figure so that the head, or in a close shot the mouth, stays where it was in the picture. Breath, snow and light that belong to the mouth follow the mouth.
- When the feet are seen, the ground goes exactly as fast as the body really walks, the camera evenly, and the footprints stand where the shoes come down.

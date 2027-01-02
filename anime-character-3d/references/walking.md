# Skeleton and walk

## Skeleton
- Put each joint where the drawn body bends: shoulder inside the top of the sleeve, elbow at the bump, knee at the folds of the trousers, ankle above the sole. Hips, 3 parts of the spine, neck, head, shoulder blades, 3 joints for each finger.
- The armature comes **first** in the list of modifiers, before subdivision and outline. Switch on "preserve volume".
- **One rule for the whole trunk** (by height) for coat, shirt, sash, skirt, lapels. Layers with different rules cut through each other when she bends.
- **Shoulder: one wide soft field, never an edge.** Coat and sleeve are one cloth. Weight along the arm from 1.5 units before to 2 units behind the joint, only inside the thickness of the arm, then smoothed about 25 times round the joint. Collar and scarf follow the chest, not the shoulder blade.
- Parts that lie on another part (lapels, collar, seams) take the weights of the nearest points below them.
- Hair and face hang on the head alone. The scarf follows the chest, only its upper roll half the neck.
- Enlarge **both shoulders in at least 8 phases**, from the front, side and back, before showing anything.

## Walk (`scripts/gait.py`)
Feet first, then the legs: heel strike, flat foot at 9 %, heel off at 36 %, toe off at 62 % of the cycle. The hips are lowest just after the heel strike, move over the standing foot, turn against the chest. The arm swings against the leg of its side, the hand a little later.
- `check(frames)`: slip of the standing foot 0, no leg too short, no joint faster than about 10 degrees of change a picture.
- Knee snaps at the heel strike: stride too long or hips too high. Standing leg too bent: hips too low.
- A calm woman: less arm swing (.8), more hips (6 degrees), narrow steps. A wide coat: arms 15 degrees out.
- When she notices the camera: eyes first (5 pictures), then the head (25 pictures) with a blink in between, then the smile.

## Clothes and hair in the walk
1. Simulate in the world with the posed body, without her way forward (she walks on the spot, wind from the front stands for her speed). Store the movement in the **resting** space of the figure; the skeleton carries it.
2. The legs push the coat out as capsules that move with the bones. This is what makes the coat open with each step.
3. The shape of hair hangs on the head but meets scarf and back in the space of the chest.
4. A wound scarf sits on the neck (`wound scarf`), coat and sash get their weight (`hang`): see `cloth-movement.md`, "Walking". A scarf that lies on a collar may move only as far as it has room there: movement at most 75 % of the resting distance. Upper roll free.
5. Shapes for each view use the angle between the **turned head** and the camera, not the angle of the body.
6. Light: surfaces lit by a stored direction (face, hair) need the sun in the space of the head, all others in the world. Put the sun more in front than at the side when the camera is at her side, or she walks in her own shadow.

Blender: file names for renders must be complete paths, a relative one lands on the root of the drive.

## From a computed walk to a natural one

A computed cycle has right feet and still looks like a machine. In this order:

1. **Knees first.** Search step length and hip height together: about 5 to 10 degrees at the heel strike, 20 to 25 under load, 10 to 15 when standing, 55 to 60 in the swing. Standing knees over 20 look like crouching. A calm adult: step pair about 1.1 m, one cycle about 26 pictures at 24 a second.
2. **No two steps alike.** Three cycles or more, with small differences that repeat exactly over the loop (`motion.LoopNoise`). A noise fed with stretched times does not close: compare the largest change of speed at the seam with the other heel strikes.
3. **What hangs comes late:** hair on the head, jacket hem on the hips, each on a soft spring (`motion.follow`, about 2 to 2.6 swings a second), as three shapes with a share that grows from the root to the free end.
4. **Cloth over cloth swings only as far as it has room** (`motion.share`). Belt and trousers show through a hem otherwise. Give the hem more width, then count points outside the jacket that lie deeper than the cloth is thick: 0.
5. **Hands:** fingers half closed, the outer ones more, a little more open in front. Spread fingers look like a doll.
6. Breath in the chest, one blink every two to three seconds (shut in 2 pictures, open in 4), a head calmer than the body.
7. The bare foot shrinks inside the shoe **towards two places**, ankle and ball. With one place the toes swing out through the sole. Count it over the whole cycle.

Test on a plain floor with marks that run back with the measured speed: a sliding foot shows at once. Real speed first, then slow.

## A recorded walk when the computed one is not enough

People see at once whether a walk is real. If the computed walk is not accepted, do not polish it for hours: take a recording of a real person with a free licence (read the licence, keep the credit in a text file beside it, ask the user before the download). One recording for each figure, or they walk like twins.

1. Read it (`motion.load_bvh`), turn it to the walking direction, cut whole cycles from one foremost left foot to a later one (`motion.close_loop`).
2. **Trunk and head:** take only the difference from the mean of the recording. The mean posture stays the one of your figure.
3. **Arms:** take only the direction of upper arm and forearm, seen from the chest. The turn round the own length stays with the chest, otherwise sleeves tear and palms look outwards.
4. **Legs:** ankles from the recording, scaled by leg length, knees by inverse kinematics with your own leg lengths. Shorten the step to about 0.9 when the hips would sink more than 3 % of the leg. Compare the knee angle with the recorded one in every picture: about 5 at the heel strike, 60 to 70 in the swing.
5. **Feet:** lock them again (`motion.lock_foot`), one place for each contact from the mean of all flat pictures, not from a single one. Lift the shoe where the sole would dip into the floor.
6. Hair, hem, breath, blinks and half closed fingers go on top, as with the computed walk.
7. **Check the way of the arms, also in a real recording.** Not every person swings calmly: one recording had the upper arm 35 degrees behind the body and never in front, which looks wrong on a drawn figure. A calm walk seen from the side: upper arm from about 13 back to 15 forward, forearm from 6 back to 38 forward, almost straight behind and bent in front. The hand behind stops just past the hip. Keep the timing of the recording (`motion.calm_swing`). Then count hand and sleeve points inside jacket and trousers over the whole cycle: 0.
8. **A woman and a man do not carry their arms alike.** Seen from the side, hers: upper arm 9 back to 18 forward, forearm 7 back to 46 forward (more bend in front), the arm behind hangs almost straight beside the hip. Her chest is lifted about 3 degrees over a hip tilted 1 to 2 degrees forward. Arms that come closer to the body press into a loose jacket: hold them off 1 to 3 degrees more until the sleeve count is near 0.
9. **Fingers lie side by side.** A ready skeleton stands with the hand spread like a fan. Turn every first joint in the plane of the hand towards the middle finger (about 85 % of the angle), the thumb a third of its way, then curl all fingers half.
10. **Lines in movement:** a back or sleeve that turns away steeply gets one thin edge (the line tool does this by itself). Where trousers push against the shoe many tiny folds flicker from picture to picture: set a calm place on each ankle (`--eyes=...;x,y,z,r,-1`, taken from the foot joint in every picture).

## Heavy walk (load on the back, deep snow)

- About 1.1 steps a second. **Down fast, up slowly:** a third of the step to sink, two thirds to rise. Up and down 2.5 to 3 units (head 5.4 units high).
- When the body sinks it also leans 5 to 7 degrees more to the front, the head stays up.
- Feet stand 62 percent of the time and go back exactly as fast as the ground, otherwise they slide. Lift high (4.5 units), toes hang in the air.
- Weight goes to the standing side: half a unit sideways, 2 to 3 degrees of sway, shoulders turn against the hips.
- His knee comes up and pushes the hanging foot of the carried person aside. Without it the foot goes through the trousers.
- One cycle of two steps is enough for all shots when it closes exactly (44 pictures at 24 a second).

## Joints that keep their thickness (`scripts/joints.py`)

Two big bones alone crush the cloth in a bend and wring it in a turn. Helper bones between them share the work. Ready-made figures often have them already (`ShareBone`, `Twist01`, `Twist02`), and they do nothing until the movement drives them: look for them first.

| Joint | Helper |
|---|---|
| elbow, knee | one bone that stands half way in the bend |
| upper arm, thigh | the roll grows from the shoulder or hip outwards: 35 %, 80 % |
| forearm, shin | the roll of the hand or foot grows towards it: 45 %, 88 % and 30 %, 75 % |

Measured on a dressed man: trousers at a knee bent by 100 degrees 78 % -> 90 % of their thickness, jacket at the elbow 84 % -> 89 %, a wrist turned by 80 degrees 87 % -> 97 %. Helpers that are children of each other add up: give each only its own part.

## Before you use a movement file

- **Left is left.** Some files name the sides the other way round. The figure then walks with crossed legs, and from the side nobody sees it. Compare the two hip joints with the direction he looks (`joints.swapped`) each time a file is loaded, and look at the walk **from the front**.
- Two files are joined in a moment when he stands. The feet keep the place where they stand. Each foot moves over to the new file only while it is in the air.
- A turn: work in the direction he looks (take the turn of the hips out, pose him, put it back). The knee points where its own foot points.

## Legs: what goes wrong, and the check

- **The direction of a foot comes from its sideways axis, never from heel to toe.** At the push-off the foot stands upright, the way from heel to toe tips over, foot and knee turn round by 180 degrees and the back leg becomes a bow. It lasts one or two pictures in every step, and people see it at once (`joints.foot_yaw`).
- **Nobody walks in a squat.** Knees: 5 to 14 degrees at the heel strike and when standing, 15 to 28 in the middle of the step (more with a load), 60 to 75 in the swing. When all are above 24, the hips are too low: give them the height at which the standing leg is nearly straight, and lower them only where a wide step needs it.
- Run `joints.leg_faults` on both legs over all pictures before the first render, and look at the legs of every second picture side by side, without jacket and wood round them.

## Joining two recordings

- The second one starts from the place where the first one **really is at that moment**, not from where it would end. Otherwise the whole body jumps half a centimetre in one picture, and everything that hangs on it trembles.
- A recording that ends in the middle of a movement runs out softly (`motion.soft_end`).
- Check hips, chest and head with `motion.jerks`. A shaking strap or hand is often a jump of the body.

## A load with real weight

- **A strap that carries weight cannot wave.** It is pulled tight: straight where it hangs free, on the shortest way where it lies on the body. A strap on springs shakes by more than a centimetre and everybody sees at once that the load weighs nothing.
- Simulate the load, not the strap (`scripts/load.py`): a solid body in kilograms with gravity (`fall`), held by the straps, leaning on back and hips with friction. Then pull the straps tight between load, shoulder and fist (`tight`). Solve everything in the coordinates of the chest, and smooth the chest before it drives the physics, or the jerks of the picture rate shake the load.
- **The strap presses.** Flat and wide on the shoulder, round where it hangs free (`band`). All layers below give way together: jacket, shirt, skin (`give_way`). A strap that stands on the shoulder like a handle looks like wire.
- The straps are fixed near the middle of the load, on the side of the back. Ends on the outer side look cut off. In a close shot show how they are fastened: a loop or ring on the load with the strap going through it. A band that just stops at the weave looks like a cut plank.
- **The body pays for it:** it leans until all the weight stands over the feet (`lean`: 15 kg about 13 degrees), hips a little lower, shoulders pulled down, fists closed tight.
- Measure: `shake` of every strap against the chest below 2 mm in a walk, pull in the straps near the real weight, load never deeper than 2 to 3 cm in the clothes.

## A turn with a load

Head first (it leads the hips by about 40 degrees in the middle), chest with the hips, hands stay on the straps. The load is heavy and **goes with the back**: it moves 2 to 3 cm and 3 to 6 degrees against it, no more. No springs for the load or its straps (see below). Hem and open front of the jacket hang back more than in a walk. Straps end inside the load, never in front of it. Zip and seams get the offset of the cloth under them plus a hair of height, or they tear in the fast pictures.

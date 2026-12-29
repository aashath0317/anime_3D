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

# Start from a ready base mesh

A good free base saves the skull, the body and clean loops round eyes and mouth. The character on it is still your own.

## Before anything: the licence

- Read the licence page and the notes inside the file. "Free download" often means private use only: no paid work, no open-source release.
- Safe for paid work: CC0. Good ones: the *Human Base Meshes* bundle of Blender Studio (heads, bodies, hands, feet, eyes, jaw) and MakeHuman. Never put a mesh with another licence into a public folder.
- Unpack into an empty folder, open the file with scripts switched off (`--disable-autoexec`).

## Choose

Loops round mouth and lids, a hollow mouth and a hollow eye socket count more than a pretty face. Take the head "for animation", not the one for sculpting, and a neutral one: a strong style makes all characters look related.

## Sew head and body

1. Bring both to the same units (chin 0, eye line, look along -Y) and lay the eyes of the head on the eyes of the body.
2. Find a closed edge loop round the neck in both (`livinghead.ring`). Cut there, bridge the loops (different numbers of points are fine), split faces with more than four corners.
3. Calm three rings above and below. No open edge may be left.
4. Work on the light mesh and put the smoothing on top. Shapes stay clean and quick.

## Mouth

- Measure how each point follows the jaw: 1 on lower lip and chin, 0 on upper lip and skull, a soft solution over the skin between.
- **The inner side of a lip follows its own lip.** Take the shorter way along the skin to decide. If not, it stands like a curtain in front of the teeth.
- A lip moves as one round roll. Only the skin between lip and chin is squeezed.
- The jaw turns and slides forward (`livinghead.jaw`).
- **Teeth stand close behind the lips** (about a tenth of the mouth width above, a fifth below). What keeps them back is the thickness of the lips inside: let the hollow grow forward (`grow`), then search the place (`fit_row`). Keep the lower teeth short, the fold above the chin is thin.
- A full row, not a pointed one, or a gap shows beside the teeth when the head turns.

## Lids

- They turn round the centre of the eyeball (`livinghead.lid`), about 90 % the upper one. The movement ends at the fold, the brow stays still.
- Measure the closing line on the final shape of the eye. Push lids only forward, never sideways.
- The inner layer of the lid always stays behind the skin.

## Two keys for everything that turns

A jaw or a lid that turns needs a key in the middle as well as at the end. With only one, the points take the straight way and cut through teeth or eyeball.

## Check

Part against part in every second picture, **and the skin against itself** (`through`): a hole in the chin is not seen by the first check.

## Sculpt

- The base gives a neutral person. The sculpt gives planes and muscles: temple planes, cheekbone, jaw corner, neck muscles to the collarbones, shoulder caps, chest, back. Get a clay reference from four sides first and compare at the same angles, arms in the same pose.
- **Write it as lines with width and height** (`livinghead.sculpt_field`), and keep it as its own layer (Multiresolution: subdivide, move the fine points along their normals, reshape). Skeleton and shapes stay below it, strength is one number.
- **A plane needs width.** A cheekbone as a narrow ridge looks like a stripe, a hollow as a narrow groove like a dent. Widths of .3 to .6 for planes, .15 to .25 for bones and tendons (chin to eyes = 2.73).
- **Keep the lids free** (`keep`). A wide cheekbone reaches them and pushes them into the eyeball. Run the collision check again after each sculpt.
- Arms that go down take the collarbone with them (about 11 of 35 degrees). Without it the shoulders look shrugged.
- Flat colour hides a sculpt. Few thin strokes where a form ends carry it over: neck, collarbones, chest, middle of the belly, shoulder blades. Short strokes alone on a cheek look like scars.

## Lines on moving skin

- A line hung on the coarse net below sinks into the smoothed skin when the mouth opens wide. Bind it to the fine skin itself (Surface Deform, at rest).

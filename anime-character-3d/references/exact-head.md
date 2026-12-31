# An exact bare head from a drawing

When the user wants the head of a drawing, do not bend an older character towards it and do not build a face from loose tables. Numbers can improve while the picture still looks wrong. Start from a real head and pull it onto the drawing.

1. **Base**: a neutral adult head from a free generator (MakeHuman base, CC0). It already has real lids, nose wings, lips and ears. Bring it to the units of the drawing: chin 0, eye line, tip of the nose.
2. **One grid for both**: render the base with a flat camera on exactly the pixels of the drawing, front and side, and lay the same grid over both.
3. **Named points**: about 25 on one half (eye corners, both lids, lid crease, nose wing, mouth corners, lip edges and line, ear outline, jaw) and about 18 on the profile. Front gives x and height, side gives depth and height. `kit.match_points` moves them all exactly.
4. **Outlines**: read forehead, nape, cheeks and the border of front and side from the drawing, pull again, four or five rounds. Read the outline of the model from its surface, not from its corners: a coarse mesh has none at some heights.
5. **Skull**: `kit.dome`, one smooth ball. Never pull it with single points: a crest, a dent or bumps appear, although every point is right.
6. **Eyes**: a ball just behind the lids. Its curve must be behind the outer corner, which lies much further back than the inner one. Then press the crease above the upper lid.
7. **Compare**: drawing, model, and both laid over each other, front, turned, side. The angle of a turned drawing is rarely what was asked for: render every 2 degrees and take the best overlap. Then look from eight sides, also from behind. A right outline in one view can hide a dent.

## Ears, nostrils, neck

- **Ear**: do not push grooves into old folds, both sets remain visible. Take out the inside of the ear, make the cut edge a smooth, evenly spaced curve, and grow a new inside from that edge (circle after circle to the centre, each slow wave of the edge fading out). On it lie: groove inside the rim, fold round the bowl, bowl, the root of the rim running into the bowl, ear hole, notch, flat lobe.
- **Nostrils**: a real base has them, facing down. Give them depth where they are. A new hole at another place tears the skin.
- **Neck**: two muscles run from behind the ears to the pit of the throat, with a hollow on their inner side.

## From the bare head to an anime head

**Grow the anime head from the good bare head. Never bend an old, weaker face towards it**: its bumps and seams stay, in clay and in colour, however well the numbers fit.

- Move the bare head and its eyeballs together with one soft field: `match_points(..., soft=.004, wide=.3)` with about 50 named points, most of them fixed or moved only a little.
- What makes it young and drawn (shares of chin to eyes): eye opening about 1.7 times as high and 1.15 times as wide, mostly outwards; nose tip 5 % further back and a little higher, wings a third narrower; mouth a quarter narrower, lips thinner; chin and front of the jaw narrower by 3 %. Skull, ears, back of the jaw and neck stay.
- Too much at the jaw looks pinched, too little skin under a bigger eye gives bags: bring the skin under the lid forward and relax it. Relax the nostrils to a hint.
- Show it in the same clay as the bare head, from eight sides. Colours, lashes and hair only after the clay is right.

Only when this head is right come anime eyes, hair and clothes.

## Shade on the new head

- Plain soft clay hides what a viewer needs. Show the head twice: clay in one strong side light with real shadows, and in two flat skin tones with eyes, lashes and brows.
- One light from the front above and a little to the side makes the shade, no painted shadow.
- The outline shell and the drawn lines must not throw shadows (`visible_shadow = False`), otherwise the skin turns dark and patchy.
- Take the normals for the shade from a softened copy of the head (about 26 relax steps, ears left out). The form stays, the shade gets few large, clean shapes.
- Iris, pupil and lights are painted on the ball by their place on it, so they stay the same from every side.

## Lines only where depth happens

A line means: here one form drops away or goes behind another. Do not place lines by feeling, measure the depth: `kit.depth_line(parts, path, view, width)`.

- It measures how far the skin bends away beside the path. No depth, no line. Much depth, full line. So every line grows and fades by itself, and it keeps its place from every side.
- **Small folds** (ear, lower lip, neck muscle): measure close, `reach=.1`, about .04 of chin to eyes.
- **The edge of a big form** (jaw over neck): measure wide and one-sided, `reach=.5, least=.085, full=.15, step=True`. A round cheek bends away on both sides alike and gets no line. At the jaw one side stays and the other drops to the neck: that difference is the depth. Measured close, the jaw has none. Measured wide without `step`, cheeks get scratches or the jaw loses its line.
- Good paths: jaw (ear lobe, corner of the jaw, chin), groove inside the ear rim, edge of the ear bowl, notch of the ear, under the lower lip, front edge of the neck muscles.
- Real depth is not always worth a line. At the nose wings and over the upper lip lines make an anime face old and fussy, there the shade is enough. Flat cheeks and temples get none.
- The jaw line runs, in shares of chin to eyes (depth behind the nose tip, height above the chin), through (1.05, .59), (.99, .41), (.81, .26), (.66, .18), (.50, .12), (.32, .02). Without it face and neck run into each other from the side.

## Boy or girl from the same head

Every new face grows from the same good bare head by named points (`kit.match_points`), never from another character's face. All numbers in shares of the distance eye line to chin:

| | Boy | Girl |
|---|---|---|
| Eye opening | .23 high, .33 wide | .19 to .22 high, .36 wide, set a little further apart (.02), outer corner higher than the inner |
| Upper lash | plain, even, .025 thick | bold, .04 thick, ends in a wing behind the corner that points up; two short lower lashes outside |
| Brow bone | visible | set back by .03, forehead round |
| Nose | short, bridge visible | narrower, tip .02 further back, nostrils nearly closed |
| Mouth | .32 wide | .31 wide, corners level or a touch up, small tint under the lower lip |
| Jaw | corner at the height of the mouth | no corner: one curve from ear to chin, chin .06 narrower |
| Neck | | a sixth slimmer, back of the neck too |

- Narrow the chin, **not the cheeks beside the mouth**. If these go in as well, the mouth stands out like a muzzle and the face looks starved.
- Hanging mouth corners by one or two pixels already make a sad face. Check the corner in colour.
- Less shade on a girl's face: start the dark tone much later than on cloth (.10 instead of .26 of the light), and let only the fringe throw a shadow, not the side strands.
- Finished hair on a new head: same chin and eye line, then lay the skull below the hair with `kit.tuck_under` at the back and top only. On the forehead or round the ear it makes dents.
- Show the bald head in clay and colour first, then with hair: hair hides a weak form.

## Match a certain face, not only its type

Table values and measures taken by eye give a relative, not the person. When pictures of the character exist:

1. Bring front and side picture into the pixels of the head: same eye line, same chin, same middle. Enlarge both with a grid.
2. Read targets: eye corners, top and bottom of the opening, iris, nostrils, mouth, tint, brow from the front; nose tip, bridge, lips, mouth corner, chin from the side.
3. Set the named points **to these places** (absolute, not "a little narrower").
4. `kit.fit_face_lines`: profile from the side at about 23 rows, outline from the front below the ears at about 13 rows. Five rounds leave less than one pixel.
5. Lay drawing and model side by side on the same grid, correct, look again. Then three-quarter.
6. Side and three-quarter drawings disagree about the depth of the eyes: from the side they are drawn wide, which would hide the far eye in three-quarter. Take the depth between both; far eye and a strip of skin beside it must stay visible at about 28 degrees.
7. `kit.calm_face_light` and a lamp that turns only 80 % with the camera: the face stays clean from both sides.
9. The light normals go into a point attribute that only the material reads (`calm_face_light(..., attribute="fn")`), never into the skin itself, or Blender's grey view shows false flat patches. Switch on backface culling in the grey view so the ink shell does not cover the skin; sink the shell softly at the nostrils, never cut a hole.
8. Chin and jaw get one clear line from the front picture. Take the ink shell away inside the nostrils, two short strokes and the shade under the nose are enough.

## Cute, not a triangle

A drawn chin copied to the pixel becomes a wedge in 3D: the ink hides how straight it is.
- **Jaw**: a round bow. Half widths in shares of the distance eye line to chin: .42 at .26 above the chin, .34 at .17, .29 at .13, .23 at .09, .17 at .05, .12 at .02. No straight stretch from ear to chin.
- The chin is round from below too: the points beside it lie nearly as far forward as the middle.
- **The middle of the face must not stand out like a muzzle.** Drawn profiles exaggerate nose and lips. Take only about two thirds of the way: nose tip .13 in front of the bridge, lips .02 behind the bridge, mouth corners and the cheeks beside them moved forward with them.
- Judge both in Blender's grey view from the front and at 50 degrees. Anime colours hide them.

## A grown man from the same head

- Get a bald, clean-shaven view of the same person first and fit the bare head to it. Under beard and hair the real jaw and skull cannot be read.
- Move the ear as one piece, never point by point.
- A stern look comes from the brows: straight, lower at the nose, close to the eye. The eye itself stays calm, the upper lid covers the top of the iris.
- **Ear in colour:** give it one calm light and put only the bowl and the back in shade (`kit.ear_shade`). Its real normals make patches. On a very small or finely folded ear the edge of the shade can still be a little rough: look at it large.
- With an open collar the whole neck cannot be dark. The throat lies in the shadow of the chin, with a soft V as its lower edge, the chest below it is in the light.

## Eyes that look awake

- Measure the open part of the eye, not the eye with its lashes. After fitting, print the height of the opening: lids end up closer than their target points, so aim a little wider (about 5 percent of the eye height on both sides).
- **The iris must show round sides.** When it is taller than the opening, only its straight middle is left and it looks like a box. Make it only a little higher than the opening.
- The upper lash lies on the edge of the lid, it does not cover the opening, and its inner end stays short.
- An extra line beside the mouth in the turned view means the cheek next to the lips falls back too far. Fill the cheek, do not hide the line.

## The jaw fits in front and side, but looks wrong when the head turns

Front outline and profile alone do not fix the jaw. Between them the form stays round, and no line or shade can hide that. Use the turned view as a third measure:

1. **Find its real angle first.** Compare the skull outline of the turned drawing with the 3D head at 24 to 54 degrees and take the best fit. "Three-quarter" is often 40 degrees, not 35. Render at the same angle, or the comparison means nothing.
2. **Read the edge of the jaw** (where the shade begins) at about nine heights in the side view (depth) and in the front view (width). Check it with the turned view: width = (depth x sin angle - place in the picture) / cos angle. When all three agree, it is the true edge.
3. **Take the skin points of the present edge once** (`kit.jaw_edge`) and keep these same points until the end. Searching the edge again after every step chases a moving target.
4. Pull ridge and end of the bend to the measured line together with profile, front outline, the outline of the turned head, the line under the chin and the front of the neck. Small steps, then smooth only along the jaw.
5. **The chin stays round.** Drawings often contradict themselves there: the turned outline lies behind the middle of the chin. Forcing it makes a sharp ridge.

A jaw that is right runs low from the earlobe to a clear corner and then almost straight to the chin. Then the shadow of the neck shows it without a line.

**The back edge, from the earlobe to the corner,** is part of the jaw and easily forgotten. A base head lets the cheek run softly into the neck there, and then no shade and no line can show it:

- Read it in the side view too, about five points from the earlobe down to the corner.
- Let the neck lie about .15 units deeper right behind it, fading out towards the nape. The cheek itself stays.
- The shade of the neck begins exactly at this edge and goes up to the earlobe. The cheek is lit right down to it. A strip of shade above the edge makes the jaw look higher than it is.
- **With or without a line:** both are possible, ask the drawing and the user. If there is a line, it follows the whole edge from the earlobe round the corner to the chin. Make it a round thread (`kit.round_line`). A flat ribbon gets thin where the skin turns away, exactly in the turned view.

## Likeness is in the small things

When the outline fits and it still looks like another person, enlarge the eyes of drawing and model four times, one above the other:

- No skin between lash and eye. The lower edge of the lash is the edge of the lid. `ribbon` lines grow upwards from the given curve, so give their lower edge.
- The outer end of the upper lash is a wedge that points down and out. Inner end short.
- Height, slope and distance of the brow decide the mood: high and arched is friendly, low and falling to the nose is calm and sharp.
- Pupil size, dark ring, height of the light spot, colour: measure them.
- Thickness of the mouth line, shade under the lower lip and at the inner end of the eye.

# The head as a real form

## Before modelling: what is there
| Part | Real form | What goes wrong without it |
|---|---|---|
| Skull | ball for the brain case, wedge for the face, jaw as its own block | flat mask, head too shallow from the side |
| Face front | one flat front plane that turns quickly to the side at the outer corner of the eye | egg head, far eye too narrow |
| Socket | the eye lies deeper than brow and cheek, deepest at the inner corner | eyes look like stickers |
| Eyeball | ball of about .9 of the eye's width as radius, both hidden behind the lids | no gaze, no blink, wrong side view |
| Lid | skin with thickness that lies on the ball | the ball shows through the closed lid |
| Nose | ridge from the brow, tip, two wings, nostrils under the tip, a base plane below | wedge or beak from the side |
| Lips | upper and lower roll, a line between, corners deeper than the middle | flat paper mouth |
| Jaw | turns below the ear | chin stays when the mouth opens |

Proportions to test against the drawing: eyes below half of the head's height; room for one more eye between the eyes; nose half way between upper lid and chin; mouth a little above half way between nose and chin; ears between brow and nose.

## Proportions of a real head (measured, shares of the height from chin to crown)
| What | Value |
|---|---|
| depth of the skull without the nose | .88 (a drawn head may be .75, below that the back looks cut off) |
| half width at cheek, eye, temple | .32, widest a little higher and further back |
| nose sticks out in front of the forehead | .11, tip at .35 of the height, base at .31 |
| middle of the eye | .50, in anime .42; eyeball .05 behind the forehead |
| half width at mouth, chin | .30, .25 |
| **how far the face has turned back** at .45, .6, .75, .85, .95 of its half width (share of the depth, at eye height) | .06, .08, .11, .14, .24 |

The last row is the curve of the face: nearly flat round the nose and eyes, slow turn over the cheekbone, quick but soft turn at the temple, then tangent to the side of the head.

## One smooth skin, looked at in grey
- Forehead, temple, cheekbone, cheek, jaw and side of the head are **one** surface. The typical fault is a mask pressed onto a head: a fold down the middle, a step where front and side meet, rings one above the other.
- Every horizontal section is one closed curve: `depth = a(1-exp(-(t/.36)^2)) + b t^2 + (1-a-b)(1-(1-t^p)^(1/q))`, t = place across the half width, about a .09, b .24, p 9, q 2.2. No slope in the middle, vertical tangent at the side. All tables over the height (width, front, back) are smoothed before use.
- Forms on it, soft and broad: brow, inner eye corner, cheekbone, slight hollow below it, fold beside the nose, wings of the nose, lips, chin. The crown is a dome, the chin runs in a bow into the underside.
- The skin never lies behind the eyeball, or white specks come through beside the eye.
- **Look at it with `scripts/clay.py` before any colour, line or hair**, from 7 sides. Two flat tones hide every bump. The rule `face-smooth` measures it in every build.
- Drawn faces are flatter in three-quarter and turn more in the side view. Do that with view keys made from the same formula with other a, b, p, so that they stay smooth.

## Surface
Describe the face as depth `y(x, z)`: profile line in the middle (measured on the side drawing), width per height (measured on the front drawing) and a table that says how fast the front turns away. Store it as table over **(place across the width, height)**, not over (x, z): along the jaw the width changes quickly and a plain x/z table gives a torn outline. Add the small forms (wings of the nose, lips, inner eye corner, cheek bone) as soft bumps of .03 to .05 of a head-width unit.

## Openings
1. Take the drawn outline of the white of the eye and a slit for the mouth. These are holes.
2. Lay 4 rings round each hole (3, 7, 12, 18 px in drawing space) and fill the rest with an even net (constrained Delaunay, `mathutils.geometry.delaunay_2d_cdt`). Put one straight line of edges down the middle of the face, or the profile gets scallops.
3. Roll the edge of the lid inwards (.13 units) so that it has thickness and touches the ball.
4. Join the front to the back of the head only after the shape keys are made; the keys follow the joined points.

## Eyeball
- Fit the ball to the hole: try centres across the width, take the one with the smallest depth error round the rim. Below .05 units is good.
- Skin near the hole takes its depth from the ball minus the lid thickness (.055). Decide this by **where the point is now**, not where it was at rest, or the closed lid sinks behind the ball.
- Iris = own disc that lies on the ball (.01 to .02 in front), with the accepted drawing of the iris as picture. Gaze = the disc slides on the ball (keys left, right, up, down). Small iris for shock.
- White with a drawn shade under the upper lid. Lashes and brows are own forms that stand out from the skin (more towards the tips), so they are seen from the side as well.

## Blink: a closed eye is its own drawing
Do not pull the open lashes down over the eye. They stretch, get corners and look wrong. Give every part of the lid **one form with the same points in each pose**, so that they flow into each other without a jump:

| Part | open | asleep | laughing |
|---|---|---|---|
| Lash band (top and lower edge, 9 points each from inner to outer corner) | along the upper lid, thickest over the iris | one smooth thick curve that hangs down a little, thickest in the middle | the same band as an arch upwards |
| 4 lash points (tip and broad root) | wing and tail at the outer corner | two below and one above at the outer end | three at the outer end, pointing up and out |
| Lid fold | long thin line above the lid | short thin line, close above the inner half | short arch above the inner half |
| Shade beside the nose | narrow at the inner corner | larger, up to the brow | larger, up to the brow |

- Fold and shade are own thin forms. Painted on the skin they are squeezed together with it.
- Both lids move to one meeting line: asleep it lies near the lower lid, laughing in the middle (the lower lid comes up).
- The skin above unrolls over a long way (75 px, evenly). Over a short way it folds and tears. Below it ends before the cheek (38 px), or the blush is pulled out of shape.
- The outer lash ends close behind the corner of the eye (at most a tenth of the eye's width beyond it), open, asleep and laughing alike. Further out the face turns away, and from the side a long tip is pulled into a line that runs under the hair.
- All curves smooth, never straight pieces between a few points.
- The way between is a curve over the ball: helper key = (true half-closed place) - (middle of open and closed), driven with `4b(1-b)`.
- Look at the blink in steps 0, .3, .6, .85, 1 from the front and from three-quarter.
- Laughing uses the laughing eye, not the sleeping one.

## Neck into jaw

- The neck is not a pipe pushed into the head. It widens softly just below the jaw line, at the sides and behind, not under the chin.
- Give the neck enough rings (about 90 over its length), or the widening shows as steps in grey.

## Another person from the same head

- A boy, a man, a child: change the **space**, not single points (`kit.warp`): wider jaw, broader chin, lower eyes, longer nose. Skin, eyes, lids, mouth, teeth and ears take the same change in every shape, so nothing slides apart. Small numbers: 4 to 12 % is already another person.
- Boy or man: thick straight brows a little closer to the eyes, short lashes without single points, no lip colour, a flat mouth line, a wider neck.
- The closed mouth is one line or two short lines with a clear gap (see "A drawn face"); a line that only gets thin in the middle looks broken.
- **An eye shape ends before the temple** (`kit.keep_temple`): a lid that pulls the skin beside the ear leaves dark specks when the eye closes.
- The front of the neck meets the jaw half way to the chin, or a gap shows from the side. It must stay below the floor of the mouth, or skin shows inside the open mouth.
- Give each person an own picture for skin details (nose shade, lip). Taking over the picture of another figure brings its lips and nose along.

## Neck and shoulders are one skin (`kit.neck_shoulders`)

Measured on a slender teenager, in shares of the head's height (chin to top of the hair):

- **Under the chin there is a corner.** The underside of the jaw runs back almost level for about .19, then the neck goes down. One slanted line from chin to collar is the most common fault and makes a thick, shapeless throat.
- **Straight sides from the front**, half width .18, down to about .07 below the chin. Then the slope into the shoulders begins suddenly: half width .28 at .16 below, .52 at .27 below. A slow curve makes an hourglass or a vase.
- **From the side** it is about .40 deep under the jaw, its middle lies straight under the ear, and it leans: the back edge moves backwards on the way down.
- Do not build a separate pipe and push it into the body. Neck, throat pit, collar bones and the slope of the shoulders belong to one surface; shirt and collar lie over it.
- Lines: two neck muscles from behind the jaw to the pit of the throat, only their lower two thirds; collar bones from the pit outwards, thin. Shade under the jaw ends behind the jaw corner and is a soft field on the points, or its edge shows stairs.
- Broader for a strong man, slimmer for a girl. The height stays the same.

## A drawn face, not a round one

A face can have the right size and still look like a doll, because its lower half is one round U. Drawn faces are built from straight and bent parts. Half widths measured on a boy, eye line 2.73 above the chin:

| Height above the chin | round face | drawn face |
|---|---|---|
| 1.2 to 1.8 (cheek) | 1.50 to 1.69 | 1.54 to 1.74, nearly straight down |
| .9 to 1.2 (**jaw corner**, at mouth height) | 1.35 | 1.31, here the direction changes |
| .5 | 1.01 | .89 |
| .35 | .85 | .69 |
| .1 (chin) | .48 | .37 |

- Cheek straight, corner, nearly straight line, small chin. `kit.jaw` does this inside `kit.warp`, so mouth and teeth follow. Do not judge by eye: measure both at the same heights, the factor is drawing divided by model.
- **Eyes** look younger and softer when they are taller, not wider: iris a little higher than wide. About 10 % is enough.
- **Nose from the front**: one short line on the ridge with a small shade on one side, painted on the skin. No triangle, no nostrils. The same line reads right in three-quarter view, so no extra line is needed that depends on the view.
- **Closed mouth**: two short lines with a gap in the middle, thicker in their middle than at the ends. Below it one very small shade.
- A boy: only one thin line under the eye, no single lower lashes; brows as thick as the upper lid line or thicker, close to the eye.
- Check afterwards: side view unchanged, laughing, shouting and closed eyes still clean.

## A calm look

- An iris that is visible all round looks startled. The upper lash is a real band, not a thin line: its lower edge covers the top of the iris, its thickness closes the old upper edge of the opening. Move the light spot in the eye down so that the lash does not cut it.
- Measure the opening of the lids (rays from the front, where the eyeball is hit before the skin) and put the lower eye line on this edge. A curve guessed by eye lies across the white.
- Light normals of the face come from a softened copy of the head. Mouth, nose and the hollow round the eye get one round form, otherwise they throw patches. After that the nose needs its two small marks and a small shade again, or the front has no nose.
- When the face is dark from the side although the light is right, look at the threshold of the skin's colour ramp. Skin changes to shade later than cloth (about .10 to .125).

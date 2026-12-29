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
- All curves smooth, never straight pieces between a few points.
- The way between is a curve over the ball: helper key = (true half-closed place) - (middle of open and closed), driven with `4b(1-b)`.
- Look at the blink in steps 0, .3, .6, .85, 1 from the front and from three-quarter.
- Laughing uses the laughing eye, not the sleeping one.

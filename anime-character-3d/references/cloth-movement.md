# Every fabric moves in its own way

Principle: the designed shape is the shape at rest, gravity is already in it. Every point is pulled back to it by a spring that is hard at the seam and soft at the free edge. The threads keep their length. The body pushes the cloth out. So the clothes look exactly as designed when she stands still, and real when she moves.

| Fabric | swing `w` | calms `z` | against folds `bend` | wind `air` | looks like |
|---|---|---|---|---|---|
| wool coat | 7 | .32 | .7, plus `big` .6 for large folds | .5 | heavy, one big wave, late and slow |
| knit scarf | 13 | .38 | .35 | .5 | follows closely, small lag |
| wound scarf, collar, cap | 34 | .95 | .35 | .1 | sits on the body, only a breath of movement |
| light sash, ribbon | 4.6 | .17 | .12 | 1.35 | flies, whips, takes long to rest |
| silk or thin skirt | 5.5 | .2 | .2 | 1.1 | soft waves |
| leather | 11 | .45 | .95 | .25 | nearly rigid, only the edge moves |
| hair | 5.6 | .26 | chain | .8 | one curve, tips last |

`w` is in radians per second at the free edge (a pendulum of the length of a coat has about 5). Bigger = shorter, stiffer.

## Walking: do not let the steps swing the cloth up
Each step pushes the cloth once. When the cloth's own rhythm `w` is near the rhythm of the steps (6.28 x steps a second, about 11 for a normal walk), every push comes at the right moment and it bounces more and more. A scarf with `w` 13 did exactly that.
- Ask first: `cloth.swings_up(fabric, steps_per_second)`. Above 1.0 for something that should be calm: change it.
- What is wound or tied to the body: far **faster** than the steps (`w` 30 or more, `z` near 1). What hangs long and heavy: far **slower** (`w` 5 to 7).
- Long cloth needs its weight: `hang` 30 for a coat, 24 for a sash. Up and down it follows at once, only sideways it swings. Without it the cloth is squeezed into waves whenever the hips drop.
- Measure the finished movement against the chest: a wound scarf stays below .1 units.
- Fold lines on moving cloth lie on the cloth over their whole length. A line that dips in and out flickers and looks like shaking.

## How to use it
1. Clothes that swing are open nets with rows from the seam to the free edge. `free` = 0 at the seam, 1 at the edge.
2. Simulate in the world with the real movement of the body, store the result in the space of the body. Then the figure can stand still in the render while camera and light go round her: the picture is the same and shapes that depend on the view stay right.
3. Collision with legs: an ellipse for every height is fast and exact enough. Sash against coat: a ray from the front.
4. Halves of a coat never cross the middle. **A seam that is sewn must stay sewn**: average both edges after each step down to the slit, or the coat opens to the waist.
5. Hair is a chain of about 30 nodes that keeps its length. Turn the hair with the chain, do not only shift it, or it kinks.
6. Seams, pockets, lines and lights ride on the four nearest cloth points. Check that knee lines are not bound to the coat.
7. Test with one fast full turn (1.7 s) that stops, then a gust of wind. Look at the start, the fastest moment, the stop and 1 s later.

8. Smooth the finished movement of heavy cloth a little (5 light rounds over the net) against crumbs at the edge of the light, and close the sewn seam again after it.

Numbers that worked: 30 pictures a second, 3 steps each, 5 rounds of length repair, 225 pictures in about 65 s.

Traps: many small folds on heavy cloth = wind pattern too fine or `big` missing; coat above 45 degrees hits the hands = raise `w`; everything moves at the same time = fabrics too similar.

## The pattern has to move with the cloth

Somebody marks a strap and says "this stands still", although the strap moves: then look at its **pattern**. Spots, grain, weave and dirt that read the place in the room stay in the air, and the cloth slides under them. In a film made from baked points this happens with every pattern that uses the texture coordinate Object or Generated or the geometry Position.

- Once, in the rest pose: `anchor.anchor(objects)` (`scripts/anchor.py`). Every point remembers its first place, the pattern reads that place. `anchor.sliding(objects)` names the materials that still slide.
- Check with the eye: cut the same piece of the strap out of four pictures. The same spots must be in all four.
- Two measures say whether something lives: how much a part changes **its own shape** during the shot (best rigid fit from picture to picture, the rest is the change), and how far it moves **against the chest**. Hair, straps, collar and jacket at zero are a statue that is pushed around, however good the walk is.

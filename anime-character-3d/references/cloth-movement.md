# Every fabric moves in its own way

Principle: the designed shape is the shape at rest, gravity is already in it. Every point is pulled back to it by a spring that is hard at the seam and soft at the free edge. The threads keep their length. The body pushes the cloth out. So the clothes look exactly as designed when she stands still, and real when she moves.

| Fabric | swing `w` | calms `z` | against folds `bend` | wind `air` | looks like |
|---|---|---|---|---|---|
| wool coat | 7 | .32 | .7, plus `big` .6 for large folds | .5 | heavy, one big wave, late and slow |
| knit scarf | 13 | .38 | .35 | .5 | follows closely, small lag |
| light sash, ribbon | 4.6 | .17 | .12 | 1.35 | flies, whips, takes long to rest |
| silk or thin skirt | 5.5 | .2 | .2 | 1.1 | soft waves |
| leather | 11 | .45 | .95 | .25 | nearly rigid, only the edge moves |
| hair | 5.6 | .26 | chain | .8 | one curve, tips last |

`w` is in radians per second at the free edge (a pendulum of the length of a coat has about 5). Bigger = shorter, stiffer.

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

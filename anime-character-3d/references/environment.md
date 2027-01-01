# The place: models, lines, distance, animals

A place is judged like a figure: real forms first, then light, then lines. A tree made of a tube and a bird made of balls stay a tube and balls, whatever is drawn on them.

## 1. How far he moves

The ground never decides how far somebody walks, the step does. A foot that stands goes from +A to -A under him in ST x N pictures, so the ground passes by exactly 2A / (ST x N) in each picture. `steps.py` gives speed, phase and footprints from these three numbers.

- Measure it in the finished baked movement: points of the shoe that are down, middle value of their way per picture, against the way of the body. Anything but 1.00 slides. Shots built by feeling stood at 0.70 to 0.85.
- Camera, background and footprints use the same distance. When the camera goes with him, the place passes at his speed.
- Footprints lie one step apart, left and right, and appear in the moment the foot comes down.
- A slower walk is the same cycle played slower (`rate`), never a shorter way.
- **Also when the feet are not in the picture.** In a close shot of head and shoulders the body still moves by steps: the phase of the cycle is computed from the distance (`phase = way / cycle length`), never from the clock. Then he cannot tread on the spot or slide backwards.
- **Coming to a stop:** count the steps in the reference first, often it is only one. The last foot stands, the upper body goes on over it (about 5 degrees), stays there for half a second, and then the weight goes back. The chest follows 0.07 s later, the head 0.10, the shoulders 0.14. The way back comes from the lean, not from sliding the figure.
- **Starting to run:** a tiny pull back (0.2 s), then the speed grows for 0.4 s at 3.5 m/s2 and stays. The head leads because the lean comes first.
- **Check:** the nose of the figure in the picture against the reference at 20 moments. A constant difference is the camera, a changing one is the movement.
- **Feet in snow** sink in: the same snow once more as its own layer in front of the figure, so it covers the soles.

## 2. Models

- Take real forms: a model with a licence for the work, or own geometry built like the real thing. A rendered picture that is sold as "3D" has no form; look for the file type before buying.
- Flat colours in two or three tones by the light, no photo textures. Texture detail becomes a few drawn strokes.
- Snow is its own thin body on everything that looks up (branches, roots, stumps, leaves, roofs), never white paint.
- A trunk grows out of the ground: roots visible, a small ring of snow round it. Near trunks get their own, smaller bark pattern; a pattern made for far trees turns into loops when it is near.
- Things in front need shade under them on the snow, otherwise they float.
- Near things lie low in the picture, the middle stays free for the one who acts. Foreground, middle, far wood: three depths, and the lens is sharp on one of them.

- Stacked things follow how they are stacked: every piece falls into the lowest place where it rests on others (`woodpile.py`). Firewood is round, half or quarter, with bark, a cut face, one or two cracks from the heart and a piece of a year ring, and a soft cap of snow on what looks up. Polygons with three, four or five corners look like cut paper.
- Much snow lies in thick layers with a round front lip (`slab`), one step for every step of the thing below.
- Boards, tiles and window bars: every loose piece gets its number by itself (`envpass.parts`), then the line tool finds the gaps.

## 3. Lines: why, where, how

A line is drawn for one of four reasons only:

1. One thing ends **in front of** another (a step in the measured depth).
2. A surface **breaks** at an edge (the direction jumps).
3. Two **parts meet** (every part has its own number: wing and body, feather and feather, leaf and leaf, board and board).
4. **Snow ends** on something.

Nothing else gets a line. A round belly, a neck, a smooth trunk have an outline and nothing inside. A ring round a neck shows that the thing was put together from separate balls.

How strong: near thick, far thin and paler, nothing on far mountains. Thicker on the side away from the light. Inner lines thinner and broken. Where many lines crowd, fewer. Snow gets only long ridges, blue-grey. The colour is a dark version of the thing. **The line belongs to the size of the thing**: small things near the lens (bird, leaves, shoots) get about 0.35 to 0.45 of the width of a trunk at the same distance (`thin`).

Order: place with colours, measured pictures at twice the size, lines over the colours, then the blur of the lens from the depth over both. Lines drawn after the blur look glued on.

Traps: part numbers only from 0 to 30 (k/64), rounded, not cut off, otherwise grain appears in the shade. Two feathers or boards in the same plane flicker: put them 0.05 apart like tiles.

## 4. An animal

- One closed body. Head, neck, breast, belly and tail are one skin. Wings, long feathers and eyes are their own parts on it.
- Colours by the direction of the surface: breast and belly (looks forward and down) warm and light, back and crown grey. Soft border between them.
- Feathers are tiles: the wing cover outside, the shorter feathers over the longer ones.
- Eye: dark ball on the bulge of the head, thin pale ring, small highlight above and in front. Radius about a quarter of the head.
- Movement from the joints: feet stay where they are, the body tips round the hips, the neck bends in three places one after the other (base, middle, head), every point turned by its own share of the angle so nothing collapses. The neck gets longer when it listens (and a little thinner) and shorter when it rests.
- Birds move in short steps: 3 to 5 pictures of movement, then still. Up in stages, a look to one side, and when it hears something the neck goes up in 5 pictures with a small overshoot.
- Look at the reference before animating: what does the animal do, and for whom? A bird that lifts its head and looks to one side tells the viewer where somebody comes from. The camera turns the same way, one even speed.

## 5. Check

One sheet with six moments of the shot next to the reference: where is the bird in the picture, when does he come in, which depth is sharp. Then one picture at full size: double lines, grain, floating things, lines inside round forms.

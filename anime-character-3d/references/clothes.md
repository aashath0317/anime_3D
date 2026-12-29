# Clothes

Think of fabric and fit first: stiff or soft, tight or loose, where it is held (shoulder, waist, belt) and where it is free.

- A stiff coat hides the body, stands out at the shoulder seam and is pressed in at the chest. A soft shirt shows the body. Loose cloth hangs from the highest point and gathers above an edge that stops it (cuff, belt, hem).
- Outline first: shoulder point, elbow bumps, waist, hem. Then the few folds inside. Folds appear where cloth is pressed together (inside of the elbow, armpit, waist, knee) and where it is pulled.
- Sleeve and body of a coat: join, voxel remesh, melt the seam, then set the shoulder point and draw the seam as a thin line. An arm must never look attached.
- Borders are part of the material: light band, thin black line, cloth. A coat needs a lining in its own colour, it shows as soon as the coat moves.
- A scarf is **one cloth**: upper roll, deep crease, lower roll. Give the profile (outwards, height) at the front, side and back and sweep it round the neck; put the ink exactly into the crease.
- Shade that only belongs to the resting pose (shadow of the coat on the trousers) must not be painted on the leg, it stays there when the coat flies.

## Layers: nothing goes through anything
Order from inside to outside: body, shirt, trousers, coat, lapels, scarf, sash, hair.
1. Run `scripts/collide.py` for all views. Parts that are built into each other on purpose and hidden go into `--ok`.
2. Push the **outer** part out, never dent the inner one.
3. Strands: push whole rings, the same amount for the ring, smoothed along the strand. Single points give ragged edges.
4. Wide cloth (scarf): find the needed push per point, take the largest of the neighbours, blur it strongly, then move. On the shoulders lift upwards, at front and back push outwards. Pushing outwards on the shoulders turns a scarf into a cape.
5. Let the last rows of the lower edge lie close on what is below (.10), or the edge stands off like a collar.
6. Measure crossings **during the fastest movement** as well, not only at rest. Loose hair is pushed out again in every picture against the clothes as they are in that picture, a whole height of hair together.
7. Repeat for every shape key the part can take. Drawn lines and lights take the movement of the nearest cloth points.

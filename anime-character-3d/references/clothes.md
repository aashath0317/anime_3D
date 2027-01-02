# Clothes

Think of fabric and fit first: stiff or soft, tight or loose, where it is held (shoulder, waist, belt) and where it is free.

- A stiff coat hides the body, stands out at the shoulder seam and is pressed in at the chest. A soft shirt shows the body. Loose cloth hangs from the highest point and gathers above an edge that stops it (cuff, belt, hem).
- Outline first: shoulder point, elbow bumps, waist, hem. Then the few folds inside. Folds appear where cloth is pressed together (inside of the elbow, armpit, waist, knee) and where it is pulled.
- Sleeve and body of a coat: join, voxel remesh, melt the seam, then set the shoulder point and draw the seam as a thin line. An arm must never look attached.
- Borders are part of the material: light band, thin black line, cloth. A coat needs a lining in its own colour, it shows as soon as the coat moves.
- A scarf is **one cloth**: upper roll, deep crease, lower roll. Give the profile (outwards, height) at the front, side and back and sweep it round the neck; put the ink exactly into the crease.
- Hem: a point of the hem has the same height in front and behind at the same distance from the middle, or the lining looks out below the other side. A slit is a narrow triangle with a point, its border follows it.
- Trousers: few large forms. Pulled in below the knee, one bag that rests on the boot, tight and smooth on the thigh. Many small waves look like a hose.
- **Shade on a coat is drawn, not lit.** Light on the real surface gives random blots. Draw few clear shapes from the pictures: one curve under the chest with a light field on the lower ribs, a pointed fold at the armpit, folds above the belt, darker lapels below the chest. One picture for what looks forward, one for what looks back (switch where the surface turns sideways), at three points per point of the drawing, or the edges wobble in close-ups.
- The dark underside of a sleeve is measured on the arm itself (angle round the arm, place along it), with pointed folds reaching up at the bends. Thrown on from the front it misses as soon as the arm is slimmer than in the drawing.
- Shoulders slope from the neck to the shoulder point. Flat and boxy shoulders come from a bump put on the joint.
- Belt or sash: flat in front and behind, small folds only at the sides and running into the knot. The knot is a core with one band wrapped over it, the ends come out below it.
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

## A sash or belt band

- Draw its folds in the band's own direction: one axis round the waist, one across the height. Then they stay right from every side.
- Few folds, long and pointed. They pull into the knot from both sides. Many parallel stripes look like wood; a short wide fold looks like a dark spot.
- Shade the lower edge with gaps, and keep the back calm: one or two soft folds.

## Jacket, trousers, trainers

- **Join only closed forms** (`kit.one_cloth`). A sleeve or trouser leg with an open end vanishes when parts are melted to one cloth. The function closes ends and stops when a part got lost.
- Jacket: body sections and two arms as one cloth, smoothed only round the shoulder. The line between body and sleeve is a colour border on this cloth: from the shoulder point down into the armpit, never further along the inside of the sleeve.
- Open jacket: the shirt lies a step deeper between the two front edges, with its own line at each edge. Below the hem the shirt is wider than the trousers, inside the hem it is narrower than the jacket.
- Ribbed collar, cuffs and hem are bands of their own that bulge a little, with thin lines all round.
- Trousers: hips and both legs one cloth, smoothed strongly at the crotch, or dark dents stay there. Folds only at knee and hem. The hem ends in a plain closed edge that sinks over the shoe.
- Trainers: upper, white middle sole, coloured sole; the foot turned outwards about 17 degrees, the toe lifted a little.

## There is a body inside the clothes

Clothes built as boxes and tubes make a puppet. Put these forms into the numbers of the sections before any fold:

- **Torso from the side is an S**: the chest is furthest forward at the height of the armpits, the shoulder blades are furthest back a little higher, the back is hollow at the waist, the seat goes back again. A torso with the same depth everywhere looks like a barrel.
- **From the front**: a slope from the neck to the shoulder point, widest just below it, narrower at the waist. The arm starts lower than the shoulder line, or the shoulder gets a bump.
- **Leg**: full thigh, narrow knee, calf, narrow ankle. From the side the knee is in front, the calf bulges backwards and the ankle stands behind the knee. Straight tubes are the first thing a viewer calls wrong.
- Upper arm and forearm are nearly equally thick in a jacket, the sleeve gathers above the cuff.
- Check the body in grey from the side first: that view shows a box at once.

## Right outline, still wrong: clothes painted on the body

Lay three outlines over each other before correcting anything: the drawing, a real body, the model. If they agree and the figure still looks stiff, the fault is not the body but the clothes:

- **Each garment is a layer of its own with room between.** Shirt first, then the jacket as an open shell. Shirt and jacket as one surface with two colours look like a printed doll.
- Build the jacket closed (`one_cloth`), then open neck, front and hem with `cut_open`. Hem and cuffs are bands that pull the wide cloth together, the cloth hangs over them a little.
- **The collar stands on the edge that is really there** (`band_on_edge`), lies close to the neck and falls forward to the open front as a V. A neck hole that is too wide turns it into a cape.
- The jacket is as long as the hips, sleeves reach the wrist. Room: about 10 % wider than the body at the chest, more just above the hem.
- **Folds are drawn shades** (`fold_shade`): long, thin, pointed at both ends, few. They start where cloth is pulled or pushed: armpit, inside of the elbow, above cuffs and hem, crotch as a small star, knee, ankle. Not the same curve everywhere, or they look like smiles.

## Dress a body from a drawing (the way that worked best)

1. **One scale.** Bring figure and head to the same unit: pixels between eye line and chin in the drawing against the head model. Then every edge of the drawing is a place in 3D.
2. **Read tables, not impressions.** For each garment at 10 to 15 heights: half width from the front, front and back edge from the side. Enlarge the drawing with a grid. Level slices from these tables lie on the outline at once.
3. **Skin only where it shows**: hands of the finished body turned into the pose, neck and throat cut off just below the shirt. Skin that runs on under a shirt shines through.
4. **Layers**: shirt, trousers, open jacket, bands (hem, cuffs, collar), welts, shoes. Give shells real thickness, then edges get their line.
5. **Leave air between sleeve and body below the armpit**, wider than two voxels, or both melt together and the seam breaks.
6. Seam of the sleeve with `kit.part_border`, cut edges with `kit.clean_edge`.
7. **Folds are form** (`kit.real_folds`): the light then makes the shade, right from every side and in clay. Lines only in the valleys. This replaces painted fold shades. Few folds, not mirrored smiles: slanted, running from the pushed side.
8. **Look at the clay for ghosts**: where legs join the hips a step can look like a second garment under the trousers. Smooth the whole hip, keep crotch folds short and shallow.
9. Same line weight on head and clothes, or the face looks pale beside the body.
10. Count crossings of all neighbouring layers. Hands against trousers is the usual one: they must hang clear.

## Long coat with sash and scarf

- **Coat, skirt of the coat and sleeves are one closed cloth** from one table (neck to hem), then neck, front, hem and slit are cut. The waist is in the table; the sash only lies on it.
- Move the cut points exactly onto front edge, hem line and slit before `clean_edge`, or a slanted hem keeps steps.
- **Hem**: drawings show it low in front in the front view and low behind in the side view. In 3D both cannot be true. Let it hang nearly level, a little higher at the sides.
- Border bands as a distance field: the smallest distance to front edge, hem and slit, one colour under a fixed width, a thin line beside it. The inside of the shell gets the lining colour.
- **Lapels and collar are own pieces laid on the coat** between two curves read from the front. Corners stay straight lines between points; a spline rounds them.
- Folds of the skirt: three long shallow folds on each side, wide as a hand, no line in them. They only shape the shade.
- **Sash**: band, knot as an own form at the side, two ends of different length. Each end lies in front of everything below it (measure coat, shirt and trousers together, take the foremost point of each row).
- **Scarf**: `kit.swept_ring` from three profiles. A scarf made for another body tears when it is pushed; build it new.
- Skin of the forearm ends inside the cuff, a high shirt collar ends inside the scarf, the ponytail is moved behind the back of the coat.
- The hands hang beside the wide skirt, not in it: turn the wrist outwards before moving the arm.


## Few folds, and how strong they are

- With lines drawn from depth, the depth of a groove is the width of its line. A long quiet fold in the picture (a thin line down the shirt) needs a shallow groove: mix the cloth about 60 percent towards its smoothed form there. A deep groove turns the same fold into a black slash.
- Trousers in boots: a bulge over the rim belongs there, but only a few percent wider than the leg above it. More looks like a balloon, and the lower legs seem bent. Scale the cross-sections round the middle line of the leg, softly in height, and check that nothing new goes through the boot.

## Shirt, vest, belt, boots: many layers on one body

Order: shirt, trousers, belt, vest, collar, small parts, boots. For each cloth: closed form -> `one_cloth` -> `melt` -> lay it over the layer below -> cut -> folds -> border -> thickness last.

- **Cut on the exact line** (`kit.cut_line`). Taking away whole points leaves teeth, and smoothing them afterwards rounds the corners that should stay sharp.
- **A sewn border hides every cut** (`kit.binding`), narrow and in the colour of the cloth. Make it before the cloth gets its thickness.
- **Lay layers over each other before they get thickness** (`kit.lay_over`), measured on one single skin. Measure a vest on the shirt without its sleeves: the arm would push the armhole out and tear its edge.
- **Lay the collar down last,** on top of the vest. Its leaf is narrow at the neck and longest at the point. A leaf that spreads evenly looks like a cape.
- **Rolled sleeves and turned boot tops** are closed rolls (`kit.turned_edge`), slightly wavy and tilted, never an exact ring.
- In the opening of a vest the shirt swells forward a little. From the side it must stand in front of the edge of the vest.
- Take away the skin that nobody sees. Keep a margin under the openings (neck, cuffs), and check that no speck of it comes through.
- Pocket lines, darts and seams have no depth: lay thin strips on the cloth in ink and name them in `--drawn` of the line tool.
- **Shade on cloth:** take the light from a copy of the cloth smoothed 7 to 9 rounds. None gives spots, 15 and more leave the folds without shade.

## Cloak, hood, tunic, laced leather

- **A cloak rests on the shoulders and the arms,** so its cross-section is a broad rounded box, not an ellipse: an ellipse has no depth at the sides and the arms come through. Read its width at the shoulder every 20 pixels.
- Under a cloak take the cloth below away completely, except in the opening. What is not there cannot come through.
- **Hood lying down:** one closed ring with three profiles (`kit.swept_ring`): small in front at the clasp, a roll over the shoulder, a hanging bag behind. Give all three the same number of points at even distances. Cut the neck of the cloak far enough out that its edge lies under the hood, and push only the outer part of the hood off the cloak. Pushing the inner part too makes a crumpled edge.
- **Side slits:** cut a narrow wedge into the closed tunic, starting below the hip. The hem is almost straight; a strongly curved one gets sharp corners from the side.
- **A pouch turns towards the viewer,** halfway between the direction of the hip and the front. Exactly along the hip only its narrow side shows.
- Laces are crossed thin strips on the surface, one a little higher than the other.
- Folds: never let two lines from different views cross on one sleeve. A fold that starts with a bend gets a hook in its line; start it straight.
- Small metal parts cast no shadow.

## Clothes that move with a skeleton (from the skin outwards)

The best way for a figure with bones: **take the skin under the garment as the start of the garment.** Same points, so the bone weights fit at once and every bend works without extra care.

1. Cut the piece of skin out (torso, legs, torso with arms), with its weights.
2. Say where the cloth wants to be: skin plus room, or a form from tables (half width, front, back over the height; sleeve and leg as radius along the bone).
3. `livinghead.pull_tight`: the cloth is pulled tight, bridges small dents and never touches the skin. The big spans (chest to hem, over the seat) must already be in the tables of step 2. Hold straight legs and cuffs, or they shrink onto the body.
4. Cut hem, waist, wrists and front edges with **planes**, not along the net: straight edges and sharp corners. Merge the slivers at the cut, then set the edge points exactly onto the line.
5. Belt = a band of the trousers, a step further out. Collar = a strip along the neck edge with a profile; at the back a level line, its foot reaches down into the jacket.
6. Seams, pockets, buttons, zip and folds are thin strokes laid on the cloth by rays: from the front, from behind, or towards the axis of the arm. By nearness they get ragged on a sleeve. Each takes the weights of the cloth below.
7. **The skin under the clothes moves inwards** with a shape of its own, the bare foot gets small inside the shoe. Nothing looks out in any pose, and the net of the body stays the same.
8. Trousers fall over the shoes: measure the shoe from the axis of the leg above the hem and give the hem that room.
9. **Crotch: trousers have a longer rise than the body.** Between the legs the cloth hangs lower than the skin, about half of chin to eyes. At the height of the body the belt and the legs look too close together. Move the points between the legs down (full in the middle, nothing at the outside of the thigh), leave the body alone. Measure the lowest cloth point in the middle and end zip and back seam there. The front runs from the lap into the legs.
   - **A V at the crotch belongs to tight jeans and fitted clothes only.** Loose trousers have none. The V comes from two shallow valleys between lap and thighs, taken over from the body; every line tool finds them.
   - Do not patch it (filling, then smoothing, then filling again gives ragged edges, and smoothing pulls the cloth into the thighs). Describe the front as **one form**: a sheet over the furthest points of every level slice, that only rounds off round the gap between the legs. No valley can be left.
   - Calm the net with one step in and one step out (.55 / -.565), then it does not shrink.
   - Count skin points that lie outside the cloth along their own normal: 0, before looking at pictures.
   - What the line tool still finds there is kept quiet with a calm place (`--eyes=...;0,y,z,radius,-1`). A lap that stands further out than the thighs looks like a second garment.
10. Light for cloth: flatten the upward part of the normals (.15 to .5). Undersides then do not turn into dark patches.
11. Look at a natural stance and at **one big step** with bent elbows before showing it.

Ready-made shoes save real work, ready-made clothes rarely fit. A pair is often stored with one shoe lying on its side: take the standing one and mirror it.

## Neckline of a shirt

The knitted band of a T-shirt is about 2 cm high and lies round the base of the neck, with skin above it. A higher band stands at the throat like a plate. Measure it against the neck in centimetres, not by eye.

## When something presses the jacket in

- Everything that is sewn on goes down with the cloth: seams, zip, pocket lines, lower edge of the collar (`load.go_with`). Otherwise the zip floats in front of the shirt, and in a close side view you look past it.
- A zip lies at most .05 units above its cloth. What looks right from the front stands visibly off from the side.
- The shirt always stays under the jacket. Check it again after every step that moves the jacket, last of all.

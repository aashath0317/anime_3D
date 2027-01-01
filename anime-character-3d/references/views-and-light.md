# Shapes for each view, light, lines

## Views
Never blend shapes by camera angle: parts seem to crawl while she turns, and the figure is wrong as soon as somebody else turns it in Blender. How to fit all pictures with one form:

1. From the front only outline and height count, from the side only depth and height. So take width and height from the front picture and **depth from the side picture**; the two do not fight.
2. Three-quarter follows from both. Where the drawing differs there, the solid form wins; a small difference to the drawing is fine, a moving form is not.
3. Hair strands beside the face take their width from the front and their depth from between the side and the three-quarter picture.
4. If a view key exists from earlier work, make the side depth the resting shape and delete the key (check the front: it stays the same).

**Pose keys on the final form.** Depth of the face changes with the place. A closed lash or a wide open mouth lies further out than at rest: compute its depth at the new place, or it sinks into the skin.

**Check the views between the drawings.** Front, side and back can match and the view between side and back still looks bad, because nobody drew it. Look at every 45 degrees. When a view is missing, ask the user for one more picture of exactly this angle instead of guessing.

## Light
- Emission only: one light colour, one dark colour, hard edge. No world light and no real shadows on the figure.
- Face and hair are lit through simple smoothed directions stored as attribute, so that there is one clean edge. A front view needs almost no shade on the face.
- Drawn shade: under the fringe (same outlines, moved down; close thin slits), under the chin over the whole front of the neck, lids, below the nose, folds.
- Light turns with the camera when the camera goes round a standing figure.

## Lines
Inverted hull, near-black (#08080B), about .06 units on the head and .08 on the body. Zero thickness round eyes and mouth (own lines there). Fade out at roots, never at the top of the head or the outline has a hole.

Fold lines and seams are thin tubes on the cloth. **Their outside must look outwards** (measure the signed volume, flip when negative). Turned inside out they show only a thin broken rim, and the whole drawing looks weak and torn. An open cloth edge has no outline of its own: roll it in by two rows, or draw a dark band of 2 px along the edge in the material.

**Calm shade.** Light on the true normals of a remeshed form gives a wobbly edge. Smooth the normals over the net (8 rounds for small parts, 26 for coat and boots) and set them as custom normals. A drawn shadow that is thrown from the front must not end where the form turns away sideways: hold its sideways coordinate before that place and end it on a line of equal depth.

## Blender traps
New shape keys can start switched on: set value 0. Attributes and keys must exist before points are merged. A decal needs .05 distance or it flickers. A mouth or eye hole needs the outline's thickness masked for 46 to 70 px round it.

## The eye from the side

- The front of the eye is nearly flat: the iris looks forward like a disc, then the ball turns quickly to the outer corner. Lids, lashes and skin follow the same curve. Then the iris becomes a narrow oval from the side by itself.
- An iris that is wrapped round the curve of the face stays wide and round from the side and looks at the camera.
- Check asleep, laughing and shocked from front, three-quarter and side: the iris must never show through a closed lid.

## Fitting one view exactly onto a drawing

1. Find the scale from two safe heights (crown and chin), then render the model with the same pixels per unit, the same picture size and the same place of the chin. Lay the edges of the render in one bright colour over the drawing. Differences can now be read in pixels.
2. List them by part (eye, ear, chin, hair ends) and move each part with one soft field that takes skin, eye, lashes, outline and drawn marks along together.
3. Render front and three-quarter after every step. A drawing often shows more eye from the side than a solid head can have. Give the side only as much as keeps the whole iris of the far eye visible in three-quarter: turn the outer corner back, leave the inner corner in place.
4. Moved parts uncover others. Look for holes between strands, skin in the same depth as hair, and helpers that throw shadows (they are built again from the new skin).

## Is the side picture really a side view?

- **Check the angle before measuring.** Drawn side views are often turned five to fifteen degrees. Signs: the tip of the far eyelash behind the nose root, far hair behind the face, the inside of a collar, a long eye, a long mouth line. Render the model at 90, 85, 80 and 75 degrees beside it and compare.
- From a slightly turned picture the outline from nose root to chin and all heights can still be used, they hardly change. **The length of eye and mouth cannot.**
- Asking a picture generator to turn a picture copies the old angle. A plain description of a bald true profile without an attached picture gives a clean one.
- Useful sizes of a calm young face, 100 = eye to chin: nose root to tip 31 high, nose stands out 17 to 20, under the nose back 15, upper lip 6 in front of the lower, after the lower lip back 8, mouth to chin 37, chin 28 to 30 behind the tip of the nose, eye opening from the side about 20 long.
- `kit.fit_profile` moves the side line onto the traced outline and leaves the cheeks where they are, so the front hardly changes.

## The jaw line, when a face should have one

Some designs keep face and neck apart with the shadow alone, others need the line. With a line (`livinghead.jaw_line`, `jaw_side`, `jaw_tube`, `ride`):

- It starts just below the earlobe, goes almost straight down, bends at the corner of the jaw and runs along the lower edge to the chin. Soft bend for a slim face, a clear corner for a strong jaw. Read the first part on a true side picture; below the chin it is the edge the front view sees.
- **The shadow starts exactly at the line, and the skin above it is lit right down to it.** A strip of shade above the line looks like a second jaw.
- The shadow below is a narrow sickle: from the earlobe to the pit of the neck, widest under the chin. It is not a band round the neck.
- The line hangs on the skin and goes with it when the mouth opens. Switch the measured line off at the chin (`depthlines --eyes=...;0,-1.6,-.45,.75,3`), or two lines lie side by side.
- As thick as the outline, thin only at the ear.
- **In the exact side view only the upper part is drawn**: from the ear round the corner of the jaw and a little further (about 45 % of the way to the chin). From there to the chin the edge of the shade alone tells face from neck. The skin and the line stay one shape, only the ink shortens softly between about 65 and 82 degrees of turning (`livinghead.side_fade`). The same trick hides small front strokes, such as nostrils, that would stick out from the side.
- Check front, 35, 60, 75, 90 degrees and the wide open mouth on one sheet.

## A face that does not look flat

One skin colour, one shade colour, but the shade has to show the form. Small shapes with clean edges, the same on both sides:

- **Beside the eyes:** from the inner end of the brow down along the nose, ending in a point. This one does the most.
- **Under the tip of the nose**, on the underside itself. A little too low and it becomes a moustache.
- **Under the lower lip**, small; the upper lip in its darker tone.
- Fine strokes: the wings of the nose, the edge under the lower lip. They fade when the head turns past 60 degrees.
- A shape in the middle of the face is one closed outline over both sides. Two mirrored halves leave a notch.
- **On a light mesh paint these shapes as a map on the skin** (distance to the outline in each pixel, cut in the material). The edge stays sharp at every distance and goes with every expression.

## Everything drawn hangs on the skin

Brows, lashes, lid folds, lip lines, jaw line and strokes take the movement of the triangle they lie on, for every shape and with its bone weights. A strip hangs on its root line only: if each point looks for its own triangle, a lash tears apart when the lid closes. Test with smile, laugh, surprise, anger, sadness, shouting and closed eyes, front and turned.

Teeth: search the place that is free in all feelings together, not only with the mouth open. A smile presses the skin onto the lower row.

## Sea, lake and pool behind a figure

- Large water and drops on skin are two different things. Large water is a coloured surface with a net of wandering light lines. On a tear this net turns into noise and hides the skin: drops get the clear water of `mouth-and-feelings.md`.
- The net: thin bands cut out of a large cell pattern (a narrow peak in a colour ramp), a second one fainter and a little larger. Both drift slowly through the pattern, so the lines change their shape instead of only sliding.
- Flat look: colour without gloss, light turquoise at the shore, deeper blue towards the horizon. The lines fade out with the distance (here between 7 and 26 m), otherwise they become flicker at the horizon.
- The shore decides whether it looks like a place: an uneven edge that moves in and out slowly, a thin white line of foam, a strip of dark wet sand before it.
- Figure and ground need the same scale: pixels for one metre at the distance of the figure, and a camera that goes along with exactly the speed of the walk.

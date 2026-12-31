# An exact body from a drawing

Same way as the head (`references/exact-head.md`): a real body first, pulled onto the drawing, checked in clay, clothes later. Work with a neutral mannequin: plain oval head, no body details. The clothed character grows from it.

1. **Drawing**: front, side and back of a mannequin with lines, same height, arms a little away from the body.
2. **Base**: a free adult body with joints (MakeHuman base, CC0). Bring it to the height of the drawing.
3. **Pose first**: turn upper arm, forearm and hand at their joints into the pose of the drawing. Pulling a wrong pose into place stretches everything.
4. **Slice by slice** (`kit.slices`): at every height torso, arms and legs are separate curves. Compare each with its own piece of the outline: outer and inner edge from the front, front and back edge from the side. Pull with `kit.match_points`, about seven rounds.
5. **The armpit is a point of its own**: the highest height with air between arm and torso. Without it the chest is pulled out sideways.
   **No free piece between two measuring points.** Where nothing is measured the form swells: a chest bump just below the armpit came from a gap of 4 % of the body height. Measure at least every 1.5 %, most of all beside the armpit, the crotch, elbow and knee, where arm and torso or both legs come apart. Afterwards print the width of drawing and model every 1 %: the difference stays under 0.3 % of the height, and the line from armpit to waist only gets narrower, never wider again.
6. **Hands and feet are never stretched**: turned, moved, scaled as a whole and bent at their joints, blended in at wrist and ankle (see below).
7. **Plain skin** with `kit.calm`, which keeps the volume. Usual smoothing makes chest and seat shrink.
8. **Head and neck**: the neck is one tube that runs up into the head.
9. Lay both over each other from front, side and back, then look from turned sides.

## Relaxed hands
A straight, spread hand looks like a doll. A hanging hand is relaxed:
- The palm leans a little away from the leg (about 8 degrees), the fingers come back towards it.
- Every finger bends at its own three joints (`kit.bend_chain`, axis = the line of the knuckles). Middle joint most, first joint least; each finger from index to little finger 2 to 3 degrees more. The free base hand is already slightly bent, so add only about 8 / 17 / 11 degrees for the index finger.
- Fingers lie nearly parallel, only a small fan (4 to -3 degrees).
- The thumb hangs down in front of the palm with clear air between them. It does not stick out.
- When an arm was posed in several turns, each joint needs exactly the same turns, every one with its own rotation. One wrong rotation tears the hand.
- The wrist gets its own slices: no bump before it, no dent behind it.
- Forearm and wrist are measured in **both** views, from the elbow to the hand. In the side view the arm lies in front of the body, so an automatic outline misses its back edge: read both edges on an enlarged grid. A wrist that is right from the front can still be far too thin from the side.
- From the side the wrist is about 0.65 as wide as the palm at the knuckles, and the forearm widens steadily towards the elbow. A thin wrist makes the whole hand look slim.
- Measure on real slices (`kit.slices`), not on the nearest points: on a coarse mesh those give widths that are too small.

## Feet
- Flat on the floor, turned out about 14 degrees. Heel and toes are checked against the side view, not only the front.
- Drawn feet are often seen a little from above. Take direction and length from them, not the slanted sole.
- Toes are short and round and lie flat (`kit.round_tip`). The big toe is about half as wide again as the others. Nails of a base mesh make sharp edges on a plain figure.

Look at hands and feet enlarged, drawing above and model below. In a picture of the whole body these faults are too small to see.

## A body that will wear clothes

- **Get a body sheet before building it:** a plain grown mannequin in shorts, same stance, four sides. A body guessed from the clothed picture is wrong in shoulders, chest and calves.
- Take the muscle forms from the sheet and the size from the clothed picture. Drawn sheets of the same person often differ by 5 to 10 percent.
- **Every joint needs points in front and behind it too.** Control points that all lie in one plane fit the front view and give a body as flat as a board.
- Making all muscles of a base stronger by one factor gives a hanging chest and lumpy hips. Give the few forms that count their own shape: lower edge of the chest, shoulder muscle, shoulder blades, groove of the spine, knee, calf.
- Bare forearm: broad just below the elbow, then narrow and flat at the wrist. Build the muscles as long bells round its axis, with one groove between them.
- The neck is a piece of its own between a ring in the head and a ring on the shoulders. It leaves both in their own direction. Add the sinews from behind the ear to the collarbone, then join the skin to one part.
- Measure half a step beside the middle: a ray exactly on the middle plane can slip through the seam of the mesh.
- **The next person from the same base body:** move the joints with matched points (`kit.match_points`), each joint also in front, behind, inside and outside, and give the width of the torso at three heights by hand. A width searched automatically can catch the arm instead of the chest and blow the torso up.

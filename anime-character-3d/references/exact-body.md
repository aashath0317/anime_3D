# An exact body from a drawing

Same way as the head (`references/exact-head.md`): a real body first, pulled onto the drawing, checked in clay, clothes later. Work with a neutral mannequin: plain oval head, no body details. The clothed character grows from it.

1. **Drawing**: front, side and back of a mannequin with lines, same height, arms a little away from the body.
2. **Base**: a free adult body with joints (MakeHuman base, CC0). Bring it to the height of the drawing.
3. **Pose first**: turn upper arm, forearm and hand at their joints into the pose of the drawing. Pulling a wrong pose into place stretches everything.
4. **Slice by slice** (`kit.slices`): at every height torso, arms and legs are separate curves. Compare each with its own piece of the outline: outer and inner edge from the front, front and back edge from the side. Pull with `kit.match_points`, about seven rounds.
5. **The armpit is a point of its own**: the highest height with air between arm and torso. Without it the chest is pulled out sideways.
6. **Hands and feet are never stretched**: turned, moved and scaled as a whole, blended in at wrist and ankle.
7. **Plain skin** with `kit.calm`, which keeps the volume. Usual smoothing makes chest and seat shrink.
8. **Head and neck**: the neck is one tube that runs up into the head.
9. Lay both over each other from front, side and back, then look from turned sides.

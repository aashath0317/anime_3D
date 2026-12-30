# An exact bare head from a drawing

When the user wants the head of a drawing, do not bend an older character towards it and do not build a face from loose tables. Numbers can improve while the picture still looks wrong. Start from a real head and pull it onto the drawing.

1. **Base**: a neutral adult head from a free generator (MakeHuman base, CC0). It already has real lids, nose wings, lips and ears. Bring it to the units of the drawing: chin 0, eye line, tip of the nose.
2. **One grid for both**: render the base with a flat camera on exactly the pixels of the drawing, front and side, and lay the same grid over both.
3. **Named points**: about 25 on one half (eye corners, both lids, lid crease, nose wing, mouth corners, lip edges and line, ear outline, jaw) and about 18 on the profile. Front gives x and height, side gives depth and height. `kit.match_points` moves them all exactly.
4. **Outlines**: read forehead, nape, cheeks and the border of front and side from the drawing, pull again, four or five rounds. Read the outline of the model from its surface, not from its corners: a coarse mesh has none at some heights.
5. **Skull**: `kit.dome`, one smooth ball. Never pull it with single points: a crest, a dent or bumps appear, although every point is right.
6. **Eyes**: a ball just behind the lids. Its curve must be behind the outer corner, which lies much further back than the inner one. Then press the crease above the upper lid.
7. **Compare**: drawing, model, and both laid over each other, front, turned, side. The angle of a turned drawing is rarely what was asked for: render every 2 degrees and take the best overlap. Then look from eight sides, also from behind. A right outline in one view can hide a dent.

## Ears, nostrils, neck

- **Ear**: do not push grooves into old folds, both sets remain visible. Take out the inside of the ear, make the cut edge a smooth, evenly spaced curve, and grow a new inside from that edge (circle after circle to the centre, each slow wave of the edge fading out). On it lie: groove inside the rim, fold round the bowl, bowl, the root of the rim running into the bowl, ear hole, notch, flat lobe.
- **Nostrils**: a real base has them, facing down. Give them depth where they are. A new hole at another place tears the skin.
- **Neck**: two muscles run from behind the ears to the pit of the throat, with a hollow on their inner side.

## Laying the lesson into an anime face

- Same method, few points: eye corners, lids, middle of the eye, brow bone, cheekbone, and fixed points all round. Everything in the face moves with one field, in every feeling.
- With few points use `match_points(..., wide=.4)` (about .15 of chin to eyes). Without it every point pulls a small cone and the skin gets lumpy.
- The outer corner of the eye goes in and back until the cheek lies outside it in the turned view. That gives the outline its three steps: brow, eye, cheekbone.
- Raised brows sink into a new brow bone: lay them on the skin again in every feeling.
- Build the hair after the skull, so it follows the new form.

Only when this head is right come anime eyes, hair and clothes.

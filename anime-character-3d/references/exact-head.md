# An exact bare head from a drawing

When the user wants the head of a drawing, do not bend an older character towards it and do not build a face from loose tables. Numbers can improve while the picture still looks wrong. Start from a real head and pull it onto the drawing.

1. **Base**: a neutral adult head from a free generator (MakeHuman base, CC0). It already has real lids, nose wings, lips and ears. Bring it to the units of the drawing: chin 0, eye line, tip of the nose.
2. **One grid for both**: render the base with a flat camera on exactly the pixels of the drawing, front and side, and lay the same grid over both.
3. **Named points**: about 25 on one half (eye corners, both lids, lid crease, nose wing, mouth corners, lip edges and line, ear outline, jaw) and about 18 on the profile. Front gives x and height, side gives depth and height. `kit.match_points` moves them all exactly.
4. **Outlines**: read forehead, nape, cheeks and the border of front and side from the drawing, pull again, four or five rounds. Read the outline of the model from its surface, not from its corners: a coarse mesh has none at some heights.
5. **Skull**: `kit.dome`, one smooth ball. Never pull it with single points: a crest, a dent or bumps appear, although every point is right.
6. **Eyes**: a ball just behind the lids. Its curve must be behind the outer corner, which lies much further back than the inner one. Then press the crease above the upper lid.
7. **Compare**: drawing, model, and both laid over each other, front, turned, side. The angle of a turned drawing is rarely what was asked for: render every 2 degrees and take the best overlap. Then look from eight sides, also from behind. A right outline in one view can hide a dent.

Only when this head is right come anime eyes, hair and clothes.

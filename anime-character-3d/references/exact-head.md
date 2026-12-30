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

## From the bare head to an anime head

**Grow the anime head from the good bare head. Never bend an old, weaker face towards it**: its bumps and seams stay, in clay and in colour, however well the numbers fit.

- Move the bare head and its eyeballs together with one soft field: `match_points(..., soft=.004, wide=.3)` with about 50 named points, most of them fixed or moved only a little.
- What makes it young and drawn (shares of chin to eyes): eye opening about 1.7 times as high and 1.15 times as wide, mostly outwards; nose tip 5 % further back and a little higher, wings a third narrower; mouth a quarter narrower, lips thinner; chin and front of the jaw narrower by 3 %. Skull, ears, back of the jaw and neck stay.
- Too much at the jaw looks pinched, too little skin under a bigger eye gives bags: bring the skin under the lid forward and relax it. Relax the nostrils to a hint.
- Show it in the same clay as the bare head, from eight sides. Colours, lashes and hair only after the clay is right.

Only when this head is right come anime eyes, hair and clothes.

## Shade on the new head

- Plain soft clay hides what a viewer needs. Show the head twice: clay in one strong side light with real shadows, and in two flat skin tones with eyes, lashes and brows.
- One light from the front above and a little to the side makes the shade, no painted shadow.
- The outline shell and the drawn lines must not throw shadows (`visible_shadow = False`), otherwise the skin turns dark and patchy.
- Take the normals for the shade from a softened copy of the head (about 26 relax steps, ears left out). The form stays, the shade gets few large, clean shapes.
- Iris, pupil and lights are painted on the ball by their place on it, so they stay the same from every side.

## The jaw line

- The outline alone does not show where the face ends and the neck begins: from the side and turned, both have the same skin colour. Draw the jaw as its own black line, from under the ear lobe down to the corner of the jaw and forward to the chin.
- Path in the side view, in shares of chin to eyes (depth behind the nose tip, height above the chin): (1.05, .59), (.99, .41), (.81, .26), (.66, .18), (.50, .12), (.32, .02).
- It is a thin tube laid on the skin, thickest in the middle, running out at both ends, without a shadow. It keeps its place from every side, and from the front it joins the outline of the chin.

# Lines that draw themselves from the depth

A line shows where depth happens. The render knows the depth of every point, so it can draw the ink itself. This is the standard for a finished figure: `scripts/depthlines.py`, style `thin`. Placing lines by hand is only for the few things below.

## What it draws

- **Edge**: one form lies in front of another, the depth jumps. More depth, thicker line. A step below .035 units gets none.
- **Fold**: the surface sinks in. One smooth pen stroke, thin at a free end, full where it grows out of an edge.
- **Jaw**: turned, the skin bends softly into the neck and the depth never jumps. The tool cuts through the jaw, finds where its bend ends and draws there, wherever the neck steps back behind it.
- **Ear**: its folds, inside a box round the ear.

## What stays drawn

- **The face**: eyes, brows, mouth, nostrils. There is real depth at nose and eyes, but a line there gives eye bags and a hard nose. Only the big edges of the face count.
- **Seams**: sewn, flat, no depth. Mark them once on the cloth (`--drawn`).

## Rules learned on the way

- Depth saved as one number makes steps like height lines on a map (the render keeps 11 bits). Save it in two parts.
- Raw marks look rough and broken. Trace them, join pieces of the same fold, smooth them, draw a stroke with a thin end.
- Hair strands that only touch get no line. The crown over the side hair gets no edge. A thin hair gets a thin line, or fine neck hair becomes a dark clump.
- The line width changes softly along an outline, never in steps.
- **Two things that press on each other have no step in depth** (fingers in a fist, a tip on the palm). Give them their own part numbers; the border of two numbers is a line, the border inside one finger is not.
- In small pictures a thin inner line may not get thinner than one pixel, or it breaks into dashes.
- A band on a band (zip, braid, ribbon with a border) is built on one smooth middle line. Two strips that follow the cloth each for itself drift apart, and the lower one looks out in dark spots.
- Comparing old and new lines: take **all** hand lines out of the new picture, or the comparison lies.
- Look at chin, ear and neck hair enlarged. Faults there cannot be seen at the size of the figure.
- The lines are in the finished picture, not in the 3D window. Style `thin` for a fine face, `normal` for a strong drawing, `few` for calm clothes.
- The jaw line exists only below the ear. Where the front of the face turns to the temple there is the same change of direction, but no jaw: no line there.

## Skin is one part, and small pictures first

- A separate neck piece gets folds drawn on it like cloth: collarbone and throat turn into scratches. Join the neck to the head before measuring (same attributes on both: light normals and `neck`), let the head end softly inside the neck, and give the lower edge of the skin one clean curve under the shirt.
- When old hand lines and outline shells are still in the picture, the drawing step joins thousands of double strokes and seems to hang. Set `--remove` first.
- Correct on small pictures (two views, height 900: seconds). A view of height 3000 needs about 2.6 GB of memory: never more than two at once, more of them make the computer swap and everything slower.

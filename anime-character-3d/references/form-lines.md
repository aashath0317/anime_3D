# Form lines: the bare head first

A front view never shows depth, a side view never shows width. A face can fit both and still look like a mask when it turns. So build and judge the **bare head** - no hair, no clothes, no colours - with lines on its surface, before anything else.

## The lines

- **Red**: the middle line from the skull over forehead, nose, lips, chin to the throat = the profile.
- **Orange**: the border where the front turns into the side: temple, outside of the eye, cheekbone, then straight down beside the mouth to the jaw. A second one from the ear along the jaw to the chin.
- **Blue**: rings at forehead, brow, eyes, cheekbone, nose, mouth, chin. They show how flat or round the face is at each height.
- **Green**: loops round eye sockets and mouth.

## Reading a drawing with such lines

Front view and side view of the same head, same scale: the front gives the half width of a line at a height, the side gives its depth at the same height. Together they are points in space. Read them by colour, at 20 heights, and check that neighbours run smoothly. The numbers of a neutral head are in `kit.FORM`.

## Using them

1. `kit.form_error(face, chin, eye, nose)`: how far the model stands in front of or behind the border line, height by height. More than 3 % of the distance chin to eyes is visible when the head turns.
2. `kit.to_form(face, parts, ...)`: bends the face back to the lines, with eyes, lids, mouth and teeth, in every shape. The middle line and the front outline stay as they are.
3. `kit.form_lines(face, ...)`: draws the lines on the head. Look at front, 35 degrees and side beside the drawing.

## What usually is wrong

- **The front is too flat**: at temples and eyes, and beside the mouth, the face stands about 8 % too far forward (measured on two characters made from good front and side drawings). Turned, the far eye then lies on the outline and the cheek bulges at mouth height.
- Do not guess the direction of a correction from one turned picture. In one test the guess was to push the cheekbone forward; the lines showed that it had to go back.
- Do not squeeze the eyes to make room in the turned view: iris and lashes get out of shape. First the head, then an eye that fits into it.
- Middle line right, front outline right, turned view wrong = depth between them is wrong.

## Clean ink on a finished head

First choice: let the depth draw the lines (`depth-lines.md`). The rules below are for lines placed by hand and for the view in the 3D window.

- **One line weight** for face, hair and cloth (about .013 of the distance eye line to chin). Different weights make the face look pale and the hair heavy.
- **Every line has one source.** Outline shell or drawn line, never both at the same place: a drawn chin beside the shell gives a double chin line, a drawn crease on a scarf doubles the edge of the roll.
- **Jaw**: the line lies exactly where the bend of the jaw **ends** (`kit.jaw_line`, measured by `kit.jaw_edge` in 120 cuts), flat on the skin. The edge seen from the front (`kit.edge_line`, older) sags towards the neck between chin and corner and floats at the chin. Check it in grey from 45 degrees, a little from below. With `edge_line` the line lies on the outline of the front view. **The shade starts at the same line** (`kit.jaw_shade`): a strip of shade above the line makes the line look misplaced. From the front it is the outline, turned it runs along the ridge towards the ear and fades before the earlobe.
- **Creases make sparks**: the shell pokes through at nostrils, mouth corners and eyelids. Over the lips let it run on a smoothed copy of the skin, leave it out at the two mouth corners, sink it softly inside the eye opening and at the nostrils. Too wide a sunk area makes thin extra lines and gaps in the profile.
- **Lower lash line** lies on the edge of the lid, never inside the white.
- **Folds of cloth**: smooth the middle line of every drawn fold, lay it back on the cloth, make it thin at both ends. Shade comes from the light on calmed normals, painted masks have ragged edges.
- **Shadow of the head**: a calm copy just inside the head throws it (jaw on neck). The real nose and lids would throw blots on the face.
- Check close up: face from the front, at 28 degrees and from the side, the ear, the scarf. At the size of the whole head these faults cannot be seen.

## Face and neck without a jaw line

- **The better way for a calm face: no line, only shadow.** The head stands in front of the neck, so the neck lies in its shade. The clean edge of that shade is the jaw. The outline of the face stays.
- **Distance is shown by the depth of the shadow:** right under the jaw a darker shade (about 0.7 of the normal one, `kit.neck_shadow` with `deep=1`), further down the normal shade. The nearer two forms are, the weaker the second shade.
- The edge follows the end of the bend of the jaw (`kit.jaw_edge`) up to the ear and is smoothed on the skin, so it does not show the steps of the mesh.
- Draw the lines with `depthlines.py draw OUT --jaw=shade` and take a drawn jaw line out of the figure.
- The shadow belongs to the skin. When the key light moves to another side, set it again.

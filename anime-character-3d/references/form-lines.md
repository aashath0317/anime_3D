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

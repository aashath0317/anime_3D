# A face that plays a feeling

The face tells the viewer what is going on. A whole expression that fades into the next one looks like a mask being exchanged, however well each expression is made. Tool: `scripts/facetime.py` (every control has its own keys; `check` finds "all at once", too short, standing still). `python facetime.py test`.

## The stages of a fright (read from two films picture by picture, then tried on our own figure; 24 pictures a second)

| Stage | Pictures | What happens |
|---|---|---|
| 1. before | 2 to 5 | the opposite, small: eyes pressed shut, brows down, head dips |
| 2. half | 2 to 3 | the lids open halfway, **the brows still say the old feeling** |
| 3. wide | 3 to 4 | lids up to 150 %, one or two pictures later the brows |
| 4. mouth | 2 to 4 later | teeth together first, then the gasp |
| 5. peak | 2, never more | then eyes and mouth go back to about 60 to 70 % within 8 to 10 pictures |
| 6. living on | until the next feeling | the mouth keeps breathing: open and half closed every 8 to 9 pictures, never twice the same size. Brows nearly rest, the eyes jump |

Quiet changes use the same order with 2 to 4 pictures between the parts and no peak.

## Rules

- **Who understands first?** Gaze, lids, brows, cheeks and nose, mouth, head. At least one part still shows the old feeling while another shows the new one.
- **A mouth is never held open.** Inhale opens it, exhale closes it, and the chest, the breath cloud and the jaw use the same clock.
- A shut eye that thinks is not a still picture: the nostrils open with every sniff, the brows first rise, then draw together when he does not like what he smells.
- A blink lies just before a jump of the gaze or inside a turn of the head, two pictures closed. The eye jumps one or two pictures before the head starts.
- Teeth read as fear only when the **upper** lip goes up and both rows show. With the lower row alone it looks like a white block. In a tense mouth the tongue is drawn back.
- One side is later (0.03 s) and weaker (90 %). Lids are always together.
- The head does little. A large tilt hides the face and takes the work away from the eyes.

## From the side

- Lines of the lids are drawn lines: they end where the eyeball turns away from the viewer. `line point - middle of the eyeball`, compared with the direction to the camera; from 0.24 down to 0.11 the line dives under the skin. Measure the middle from the eyeball itself. Otherwise the inner half of the lash stands free like a hook in front of the eye.
- Hide the far eyeball with its lines, or it shines through the corner of the near one. Nostrils look down: no line from the side. The zone round the mouth in which small depth lines are left out must reach over the nostrils, or a short line under the nose comes and goes with every breath.
- A worried open mouth has its corners down. Stretched lips with both rows showing and neutral corners look like a smile.
- The lip line follows the same rule, or its far half stands out as a small loop in front of the closed lips.
- Widened eyes need more than in front: 1.5 to 1.75.

## How to work

1. Lay the film or the drawing you learn from out picture by picture, large, on the face only. Write down the picture number at which each part starts and ends. Only timing is learned, no face and no picture.
2. Write the score (one line for each control), run `facetime.check`.
3. Bake the face point by point for every picture from the real controls. Adding up whole expressions gives wrong lips.
4. Look at every second picture of the change, then at the film in real speed, next to the version before.

## Ready movements (read from hand-drawn film, picture by picture, 24 a second)

`facetime.add(score, turn(...), sigh(...), tired_blink(...), talk(...))` puts them into a score.

| Movement | Pictures |
|---|---|
| **Turn of the head** | eye jumps first. 3 of a small start (brows drop, head a little the other way), 4 to 5 for the whole turn with shut eyes and the head at its lowest, 9 in which it only arrives. The gaze then holds its target: eye = target minus head |
| **Turn of the body** | head first, shoulder 3 later, chest and cloak after that, about 24 in all. Hair and cloak hang back and arrive 4 to 6 after the body |
| **Fright out of strain** | 3 of more strain, then the eyes in 2, the mouth 1 later, the brows 3 later, 10 to settle |
| **Sigh** | breath in 8, head and chest rise, eyes close on the way, held 8, out 16 through a small dark mouth: lower lip up, corners down, only the edge of the upper teeth. Two rows of teeth look like a grin. The head ends lower than it began |
| **Tired blink** | half 2, shut 6, half 3. A normal blink is shut for 3 |
| **Talking** | a new mouth every 2 to 3. Brows, eyes and head rest until the next thought, then they move first and the word follows 2 later. Between two sentences the mouth closes |
| **Strike or sign with the arm** | slow gathering, the way itself in 4 to 5, then a pose that drifts by 2 to 3 % and never stops dead. Cloth is still on its way |

- Drawn films hold a drawing for 2 to 4 pictures. We take the timing, not the holding: every picture is new.
- **Quiet is part of acting.** After a change the face may rest for one or two seconds with only breath and one jump of the eye. A face that always moves says nothing.

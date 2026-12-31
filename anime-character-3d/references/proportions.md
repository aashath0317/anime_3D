# Proportions of the whole figure

Check these numbers **before** any clothes or details. A wrong proportion cannot be repaired by folds.

## Head

- Height of the figure in heads (chin to top of the hair): boy of 10 to 15 years about 6.5, older teenager or adult about 7 to 7.5, a real adult 7.5.
- **The eyes sit just below the middle** between chin and top of the hair (.43 to .49 from the chin). Lower than that means the skull above is too tall: press together everything above the brows, skin, ears and hair with the same change, and keep the crown round. Pressing alone makes a flat top; raising only the middle makes a cone.
- A thin body makes a head look too big. Compare shoulders and hips first, then change the head.

## Body of a slender young man (measured, half widths in shares of the whole height)

| Height | What | Half width | Depth |
|---|---|---|---|
| .87 | neck | .032 | .068 |
| .80 | shoulder with arm | .149 | .10 |
| .73 | chest without arms | .100 | .13 |
| .64 | waist | .079 | .105 |
| .48 | hip | .104 | .104 |
| .42 | thigh, one leg | .047 | .097 |
| .28 | knee, one leg | .031 | .068 |
| .22 | calf, one leg | .035 | .073 |
| .08 | ankle, one leg | .016 | .049 |

- Crotch at .48, knee at .28, wrist of a hanging arm at about the crotch, upper arm and forearm equally long.
- For a boy take about 88 % of these widths, then add the cloth: jacket 10 to 15 %, jeans 5 to 8 %. An anime neck is a little slimmer than a real one.
- Shoulders of a boy with arms: about 1.5 times as wide as hips; a box with equal shoulders and hips looks like a child's toy.

## How to check

Generate or load a free human body, take its outline from the front and the side, bring it to the same height, and compare widths at these heights. Judging by eye missed shoulders that were a quarter too narrow.

## Three outlines

`drawing (grey) + real body (blue) + model (red)`, same chin and same sole. It shows in one picture whether proportions, clothes or details are at fault. In one test the outline fitted nearly everywhere, and hours of moving widths would have changed nothing.

## Standing straight, seen from the side

- **Ear, shoulder, hip, knee and ankle lie almost on one vertical line.** Draw the line into the side view before clothes are built, and again at the end. Drawn turnarounds often bend like a bow: belly forward, shoulders and feet back. In 3D that looks as if the figure leans.
- Measure it: `kit.body_line` gives the middle of a part at a height. Differences over a tenth of the head height between shoulder, hip and ankle can be seen.
- `kit.stand_straight` moves body and all clothes together by height, so no layer goes through another.
- **The arm starts in the middle of the shoulder**, not at its back edge: from the side a strip of the back shows behind the upper arm. When it sits wrong, build sleeve and body again as one cloth. Pushing a finished arm makes a ridge in front and tears the back.
- **Compare with a straight body, not with the eye.** Measure front, back and middle at many heights on a plain standing body and on the dressed figure, both divided by their height. On a straight body the middles of chest, waist, hip and knee differ by about a hundredth of the height, the ankle lies up to three hundredths further back.
- **The body stands under the head.** When the trunk lies behind the head, the figure pushes its head forward, even if the trunk itself is straight. Move the body, with a soft change in the neck.
- **The arm at rest is slightly bent and hangs at the side:** upper arm down from the shoulder, forearm a little forward, hand at the side seam. A hand behind the hip makes the figure lean back, a hand in front of the thigh makes it look tired.
- **A long coat swings out about the same in front and behind.** Much more behind looks like leaning.

## Looking confident

- **Straight is not yet confident.** A back like a wall, a flat chest and arms in front of the body look tired or shy, even when all joints lie on one line.
- **From the side:** chest lifted and forward, belly in, a light hollow in the lower back, shoulder blades back. Front and back of the trunk get their own curve. A few hundredths of the trunk's depth are enough.
- **From the front:** shoulders nearly level instead of hanging. Raise shoulder, arm, coat, collar and lapels together. What lies on the coat sinks into it when it is forgotten, so look at the lapels in grey afterwards.
- Change the stance before the face: a strict look does not help on a tired body.

## Standing like a person, not like a doll

- **Two equal legs set wide apart look like a stand.** One leg carries: its ankle comes nearly under the middle of the body, the knee straight. The other is relaxed: a little further out and in front, the knee slightly bent, the foot turned outwards.
- **The hips answer:** they move a little towards the carrying leg and drop on the relaxed side. Sash, coat and trousers tilt together, the shoulders stay level. A hundredth of the height at the hem is enough. More tilt shows too much lining from the side.
- **Arms hang from the shoulder close to the body.** If they do not fit there, the skirt of the coat is too wide at hand height: keep it slim at the hips and let it widen below the hands.
- `kit.Leg.to` finds the angles for a place of the ankle, `Leg.move` bends trousers, boot, shoe and seams together, the sole stays flat. Solve the carrying leg with `carries=True`.
- When an arm moves, everything that belongs to it moves by the same amount and only once: sleeve, cuff, hand, seams, and the cut between sleeve and skirt. Cut through the wrist and compare sleeve and cuff.
- Get a drawing of the wanted stance from four sides first and lay it beside the model at the same height. Guessing from words ("more confident") changes the wrong things.

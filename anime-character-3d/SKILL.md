---
name: anime-character-3d
description: Builds an own 3D anime character in Blender from drawings by understanding how a person is made (skull, eyeballs in sockets with lids, nose, lips round a real opening, teeth, tongue, hair in strands, clothes in layers), with feelings, cloth that moves like its fabric and collides with the body, and a check of every side against the drawings. Heals itself - measures the finished model, repairs torn, flat, stretched, sunken or crossing parts, and learns new faults as tested rules. Use when the user wants a 3D anime character, "model this character", "make her 3D", a 3D figure from a character sheet, expressions, blink, teeth or mouth shapes for a 3D face, a skeleton or walk, a coat, scarf, skirt or hair that moves, clothes that go through the body, or a 3D character closer to the drawings. For flat drawn characters use illustrator-design. The third-party skill anime-character-modeling fits a ready-made licensed face, this one models the person itself.
---

# Anime character in 3D

**You rebuild a person, you do not copy a picture.** A drawing shows how she looks from one side. The model must know why she looks like that: there is a ball behind the lid, a jaw under the lip, a shoulder under the sleeve. Build the real form first, then lay the drawing over it as a check. When something looks wrong, ask which form is missing before moving points.

Work in clay order, big before small: **skull and body -> sockets and eyeballs -> lids -> nose -> lips and mouth inside -> ears -> hair -> clothes in layers -> cloth movement -> light and lines.** Never start with light or detail to hide a weak form.

## The way

1. **Read the drawings.** Front, true side, three-quarter, back, body. Give all of them one unit (chin = 0, one number of pixels per unit for each picture). Measure the profile line, widths, eye corners, mouth, lid curves, colours of light and dark. Colours are measured, never guessed. Note where the drawings contradict each other.
   What clothes, hair or a beard hide needs its own picture before you build it: the bald head, the plain body (a grown mannequin in shorts), the bare forearm.
   **Or start from a ready base mesh** with a licence for paid work (`references/ready-base.md`): neutral head and body, our own face, mouth, lids, hair and clothes.
2. **Build by script** with `scripts/kit.py` (one command builds everything again in under a minute), a new folder for each character. Start with the bare head and its form lines (`references/form-lines.md`). For the exact head of a drawing: `references/exact-head.md`. For the body: `references/exact-body.md`. Read `references/proportions.md` first (heads, shoulders, hips, legs in numbers), `references/head.md` for the face, `references/mouth-and-feelings.md` for mouth, teeth, tongue and muscles, `references/hair.md`, `references/clothes.md`, and `references/hands-feet-ears.md` before any hand, foot or ear.
3. **One shape for every angle.** The figure is one solid thing: nothing on face, eye or hair changes with the camera. When a view looks wrong, the form is wrong - build it again until front, three-quarter and side are right together (`references/views-and-light.md`). Only a drawn contour line may appear for one view.
4. **Nothing goes through anything.** `scripts/collide.py` lists all pairs that cross, in every view. Zero visible crossings before the user sees her (`references/clothes.md`, "Layers").
5. **She moves on a skeleton** when she has to walk or pose: `references/walking.md`, `scripts/gait.py`. For acting, a face that opens its mouth, cloth over moving legs, falls and whole film shots: `references/acting.md`, `scripts/motion.py`. **A feeling that changes is played part by part, never faded: `references/face-acting.md`, `scripts/facetime.py`.**
   Two people who carry, hold or lean on each other: `references/two-people.md`.
   A whole scene with several shots, place and weather: `references/scenes.md`, `scripts/forest.py`.
   Trees, plants, snow, animals, lines of the place, and how far he moves with each step: `references/environment.md`, `scripts/steps.py`, `scripts/plants.py`, `scripts/envpass.py`, `scripts/envlines.py`.
6. **Cloth gets its own material** as soon as she moves: `scripts/cloth.py`, one fabric for each piece (`references/cloth-movement.md`).
7. **Check the bare form in grey first** (`scripts/clay.py`): one smooth skin, no step, no fold, no rings. **Then check side by side.** Drawing above, model below, same size and same angle, all four sides, plus the face with at least six feelings, plus the moments of fastest movement. Look at large pictures. Fix, build, look again.
8. **Let it heal.** `scripts/heal.py` stands at the end of every build: it measures the model against the rules in `faults.json`, repairs what it can, measures again and takes back every repair that does not help. What it leaves, you correct in the build script.
9. **Learn.** A correction by the user or a fault that came back becomes a rule, proved with a broken and a right model before it counts (`references/healing.md`).
10. **Show finished pictures only**: no clay, no test dolls, no placeholders. Say plainly what still differs from the drawings.

## Rules that decide the quality

- The eye is a ball in a socket, the lid slides over the ball. A printed eye on closed skin cannot blink, look around or turn to the side.
- Mouth, eyes and lids are openings with rings of edges round them. Cut the holes first, then the forms.
- Teeth are two solid walls of the same size with real thickness, never flat strips. The upper wall never moves. The lower teeth and the tongue hang on the jaw. The chin drops when the mouth opens.
- Every part has one place and one shape in every view. Only muscles (blink, mouth) and movement (wind, steps) change it.
- An arm grows out of the shoulder: sleeve and coat are one cloth over the joint, with a clear shoulder point.
- A shape that must stay clean gets few large strands or folds. Many small ones look torn.
- One change to one part, then compare all views again: a better side view often breaks the front.
- Use only the user's own drawings and freely licensed base parts. Do not reuse one character's design for another.

## Scripts

| Script | What it does |
|---|---|
| `scripts/kit.py` | **start here for a new figure**: two-tone colours, ink, body sections, tubes, one cloth over joints, neck and shoulders, clothes as layers, collars, drawn folds, hair in big groups, another face form. `kittest.py` tests it in seconds |
| `scripts/load.py` | a basket or bag with real weight: solid load, straps pulled tight and pressed flat, cloth that gives way, how far the body leans, a measure for shaking; `python load.py test` |
| `scripts/grip.py` | a hand that holds something: does it go through the skin, is the fist really closed, the free way for a strap, the numbers of finger parts for the lines; `python grip.py test` |
| `scripts/depthlines.py` | **the ink of a finished figure**: measures the depth in the render and draws outlines, folds, jaw and ear lines by itself (`references/depth-lines.md`). `python depthlines.py test` checks its rules (needs opencv-python, scikit-image) |
| `scripts/collide.py` | `blender -b her.blend -P collide.py -- [--skip=Eye,Teeth] [--ok=A+B,...]` lists parts that go through each other and where |
| `scripts/cloth.py` | cloth that keeps its designed shape at rest: fabrics, wind, body collision, sewn seams, hair chains. Import it in the character's own script |
| `scripts/anchor.py` | spots, grain and weave stay on the cloth when it moves, finds patterns that would slide; `-P anchor.py -- test` |
| `scripts/clay.py` | the bare head or body in grey from 7 sides, without colours, lines and hair |
| `scripts/heal.py` | `check`, `heal`, `learn`, `list`, `forget`: the model checks and repairs itself, new faults become tested rules |
| `scripts/healtest.py` | breaks a small right model in fifteen ways and tests finding, healing and learning (about 10 s) |
| `scripts/joints.py` | helper bones share bends and turns, so elbow, knee and wrist are not crushed; a limit for wrists; finds movement files whose left and right are swapped; `-P joints.py -- test` |
| `scripts/gait.py` | a natural walk without motion files from the joints of the figure, with a check for sliding feet and jumping joints |
| `scripts/livinghead.py` | a ready base mesh comes to life: neck loops to sew, jaw, teeth close behind the lips, a hollow that never breaks the skin, lids that slide over the eyeball, a sculpt written as lines, the shade of the hair on the skin, clothes grown from the skin; run it in Blender to test it |
| `scripts/facetime.py` | the face plays a feeling: own keys for every brow, lid, lip and jaw, gaze jumps, blinks, small life; ready movements `turn`, `sigh`, `tired_blink`, `talk`; `check` finds faces that change all at once or stand still; `python facetime.py test` |
| `scripts/motion.py` | movement for a whole figure with numpy only: soft curves, feet that stand still, legs, cloak and skirt, hair on springs, blink and breath; `python motion.py` tests it |
| `scripts/steps.py` | distance, phase and footprints from the step of the figure, so no foot slides; `python steps.py` tests it |
| `scripts/envpass.py`, `scripts/envlines.py` | **the ink of a place**: Blender measures depth, direction, thing and part; lines are drawn only where there is a reason (`references/environment.md`). `-P envpass.py -- test`, `python envlines.py test` |
| `scripts/plants.py` | long-leaved low plants with snow, bare shoots, snow round trunks, footprints; `-P plants.py -- test` |
| `scripts/woodpile.py` | split firewood that really rests on each other, caps of snow, thick layers of snow; `-P woodpile.py -- test` |
| `scripts/selftest.py` | `blender -b --python-exit-code 1 -P selftest.py` checks cloth, crossings and walk on simple shapes (about 15 s) |

# anime_3D

A skill for Claude Code: build an own 3D anime character in Blender from drawings, by understanding how a person is made instead of copying a picture.

**What it covers**

- the head as a real form: sockets, round eyeballs, lids that slide over them, nose, lips
- the inside of the mouth: two solid walls of teeth on a real arch, gums, tongue, a jaw that opens
- feelings mixed from single muscles
- a face that plays a feeling part by part: lids, brows, mouth and head each in their own time, with a check that finds faces which change all at once; ready timings for a turn of the head, a sigh, a tired blink and talking
- hair in large clean strands that keeps its place from every side
- clothes in layers, with a check that finds parts going through each other
- cloth that moves like its fabric: wool coat, knit scarf, light sash, leather, hair
- a skeleton and a natural walk without motion files: feet that do not slide, a coat that the legs push open
- joints that keep their thickness with helper bones, and a check for movement files whose left and right are swapped
- hands, feet and ears built from their real forms, a smooth face checked in grey (`clay.py`), hair with real strands
- **a building kit** (`kit.py`) for new figures: neck and shoulders as one skin, clothes as layers, collars, drawn folds, hair in big groups, another face from the same head
- wavy hair with a parting, a cloak with a hood, a tunic with slits, laced leather, pouch and belt
- grown men too: beard, combed-back hair, bare forearms, vest over shirt, rolled sleeves, turned boot tops
- an exact bare head from a front and side drawing: named points, outlines, a round skull
- form lines on the bare head that show and correct the depth of a face
- one shape for every angle, drawn light and lines
- **it heals itself:** every finished model is measured against the rules in `faults.json`, repaired and measured again; a repair that does not help is taken back; new faults become rules only after they are proved with a broken and a right model

## Install

Copy the folder `anime-character-3d` into `~/.claude/skills/` and start Claude Code again. Then ask, for example: *"Make a 3D character from these drawings."*

## Needs

Blender 5.2 or newer (tested with 5.3.1). Python and numpy come with Blender.

## Tools

```
blender -b --python-exit-code 1 -P anime-character-3d/scripts/kittest.py        test of the building kit, a few seconds
python anime-character-3d/scripts/depthlines.py test                          test of the automatic lines (needs numpy, opencv-python, scikit-image)
blender -b --factory-startup --python-exit-code 1 -P anime-character-3d/scripts/livinghead.py   test of jaw, teeth, lids and mouth hollow
python anime-character-3d/scripts/motion.py                                    test of the movement tools (needs only numpy)
python anime-character-3d/scripts/load.py test                                test: a load has weight, its straps are tight and never wave (needs numpy, scipy)
python anime-character-3d/scripts/grip.py test                                test: a strap goes through the fist, not through the skin; every finger has its number
python anime-character-3d/scripts/facetime.py test                            test: a face never changes all at once, never stands still
python anime-character-3d/scripts/steps.py                                     test: a standing foot never slides
python anime-character-3d/scripts/envlines.py test                             test of the lines of a place (needs numpy, opencv-python, scipy)
blender -b --factory-startup --python-exit-code 1 -P anime-character-3d/scripts/envpass.py -- test   test of the measured pictures
blender -b --factory-startup --python-exit-code 1 -P anime-character-3d/scripts/plants.py -- test    test of leaves, shoots and snow
blender -b --factory-startup --python-exit-code 1 -P anime-character-3d/scripts/joints.py -- test     test: bent and turned joints keep their thickness, left stays left
blender -b --factory-startup --python-exit-code 1 -P anime-character-3d/scripts/anchor.py -- test     test: patterns stay on the cloth when it moves
blender -b --factory-startup --python-exit-code 1 -P anime-character-3d/scripts/woodpile.py -- test  test of stacked firewood
blender -b --python-exit-code 1 -P anime-character-3d/scripts/selftest.py        test of the tools, about 15 seconds
blender -b --python-exit-code 1 -P anime-character-3d/scripts/healtest.py       breaks a small model in twelve ways and heals it, about 10 seconds
blender -b character.blend -P anime-character-3d/scripts/heal.py -- check --character=character.json     what is wrong
blender -b character.blend -P anime-character-3d/scripts/heal.py -- heal --character=character.json      repairs a copy, never the source
blender -b character.blend -P anime-character-3d/scripts/collide.py -- --ok=Lapel+Coat     which parts go through each other
```

`scripts/cloth.py` and `scripts/gait.py` are modules for the character's own script; their first lines show how to use them.

No character, picture or model is included. Use your own drawings.

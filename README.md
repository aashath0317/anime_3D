# anime_3D

A skill for Claude Code: build an own 3D anime character in Blender from drawings, by understanding how a person is made instead of copying a picture.

**What it covers**

- the head as a real form: sockets, round eyeballs, lids that slide over them, nose, lips
- the inside of the mouth: two solid walls of teeth on a real arch, gums, tongue, a jaw that opens
- feelings mixed from single muscles
- hair in large clean strands that keeps its place from every side
- clothes in layers, with a check that finds parts going through each other
- cloth that moves like its fabric: wool coat, knit scarf, light sash, leather, hair
- shapes for each view, drawn light and lines

## Install

Copy the folder `anime-character-3d` into `~/.claude/skills/` and start Claude Code again. Then ask, for example: *"Make a 3D character from these drawings."*

## Needs

Blender 5.2 or newer (tested with 5.3.1). Python and numpy come with Blender.

## Tools

```
blender -b --python-exit-code 1 -P anime-character-3d/scripts/selftest.py        test of the tools, about 15 seconds
blender -b character.blend -P anime-character-3d/scripts/collide.py -- --ok=Lapel+Coat     which parts go through each other
```

`scripts/cloth.py` is a module for the character's own script; its first lines show how to use it.

No character, picture or model is included. Use your own drawings.

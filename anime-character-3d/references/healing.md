# The skill heals itself and learns

## What happens in every build
1. `heal.heal("character.json")` stands at the end of the build script, before saving.
2. It measures the model against the rules in `faults.json`, repairs what it can and measures again, up to 8 rounds.
3. A repair stays only if its own fault gets smaller and no other fault gets bigger. Otherwise it is taken back.
4. What is left is printed as `LEFT` with part, value and limit. Those are yours: correct the build script and build again.
5. **Then look at the pictures.** Numbers find torn, crossing, stretched and flat parts. Only looking finds an ugly face.

If the same rule heals something in every build, correct the cause in the build script as well. Healing is the net below, not the way of working.

## character.json (beside the build script)
```json
{"parts":  {"face": ["Face"], "teeth": ["Teeth"], "lash": ["Lash"], "bun": ["Bun"], "coat": ["Coat"], "scarf": ["Scarf"]},
 "layers": ["face", "coat", "scarf"],
 "ok":     ["face+coat"],
 "hidden": ["Lash point"],
 "ignore": ["line", "light"],
 "view_keys": ["front", "side", "back"],
 "states": [{"name": "at rest", "keys": {}}, {"name": "asleep, side", "keys": {"blinkL": 1, "blinkR": 1, "side": 1}}]}
```
`parts` = how the names of the objects begin. `layers` = from inside to outside. `ok` = built into each other on purpose. `hidden` = exact names of parts that sink in on purpose. `states` = the mixtures of shape keys that must be right: at rest, every view, asleep, laughing, open mouth, each of them from the side too.

## A new fault: teach it
When the user corrects something, or a fault came back or cost more than one try:
1. Repair it in the build script and see that it is right.
2. Can one of the measures see it? `broken, switched_on, inside_out, lines_turned, rough, slide, height_change, flat, height, width, folded, stretched, crossing, sunk, away`. All sizes are in widths of the face.
3. Write the rule and prove it with two files, the broken model and the right one:
```json
{"id": "bun-not-wide", "measure": "width", "part": "bun", "limit": 0.6, "say": "A knot is narrower than the face."}
```
```
blender -b -P heal.py -- learn --rule=rule.json --bad=before.blend --good=after.blend --character=character.json
```
   `"side": "min"` when the value must not be smaller. `"repair"` only if it really repairs: `clean, switch_off, turn_out, stay, keep_height, thicken, lower, smooth_pose, push_out, bring_near`. The tool takes the rule only if it finds the broken model, leaves the right one alone and its repair works. Otherwise it says why not.
4. `healtest.py` must still end with 0 faults. `forget --id=...` removes a rule.
5. No measure can see it? Copy the skill folder first, add a function `m_<name>` (and `f_<name>` for a repair) to `heal.py`, and a case to `healtest.py` that fails before and passes after.
6. Write the reason as one sentence into the reference file it belongs to, in the place of the old sentence.

What was healed and learned on this computer is kept in `~/.claude/anime3d-lessons`, outside the skill.

## What is never learned
A repair is only as safe as the states it is measured in: list an open mouth from the front **and** from the side. A rule can hold for one view only (`"when": "front"`, `"side"` or `"side, open mouth"`).

A character, a face, colours, a story. Taste ("teeth lower") only when the user said it and means it in general. Tell the user in one sentence what the skill does differently from now on.

A repair may not flatten a form that was built on purpose: smoothing "folded skin" closes a mouth that opens far back. Leave such a rule out for that build and look at the pictures instead.

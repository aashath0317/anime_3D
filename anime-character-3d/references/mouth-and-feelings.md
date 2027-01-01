# Mouth inside, teeth, tongue, feelings

## Parts
- **Cavity:** a bag that starts at the edge of the lips, goes .1 back, widens behind the lips and is **closed at the back**. An open end shows the neck. Darkest colour of the face.
- **Teeth:** two solid walls, one above and one below. No single teeth and no lines between them. Each wall is a closed body with real thickness (about .16 units, 40 % of its height), a rounded biting edge and rounded ends, bent along a real arch (`y = .62 x^2`, points spaced by the length of the arch). **Both walls have the same height, width and thickness.** A thin strip looks like paper. The upper wall is fixed to the skull, the lower one hangs on the jaw. They meet in the middle of the clenched mouth. **Keep them low:** seen height about 10 px in a smile, 18 px for each wall when clenched, 20 to 24 px for the upper wall in a shout, 12 px for the lower one (the face is 390 px wide). High teeth look like a denture. Make the clenched mouth itself low as well.
- **The teeth stand close behind the lips**, about 1 % of the width of the face, from corner to corner. Further back, you look past their end into the dark mouth as soon as she turns. Take the depth of the lip's edge in every mouth shape and put the front of the wall right behind it. Only the hidden half leans back where the skin needs room. Parts of the wall beside the opening go back as a whole, or their ends come through the skin. Check the clenched mouth at 40 degrees.
- **Not too close either:** in an open mouth they stand 3 to 4 % of the width of the face behind the lip, from every angle. Closer, they stick out of the profile like a white block. Gums go together with the teeth.
- Colour of the teeth: warm white, soft grey where the wall turns away from the light and along the lower biting edge (that shows the thickness), darker at the back. A wall is hard: when it has to go back behind the lip, move whole sections, smoothed along the arch, never single points.
- **Gums:** only a narrow strip.
- **Tongue:** broad body with a groove, tip behind the lower teeth, root in the throat. It is wide (fills most of the lower half of an open mouth), a little lighter than the dark inside, and moves about half as much as the jaw, so that it shows above the lower teeth. For "tongue out" the tip goes forward over the lower lip and then droops.
- **Lip line:** a thin ribbon along the edge. Closed: thin, with a small gap in the middle. Open: even line all round.

## Mouth shapes
Give every shape two curves (upper edge, lower edge, corner to corner), how far the chin goes down, how far the lower teeth go down, and how far the lips come forward. Skin follows the nearest edge and fades out over 40 px; the chin follows the jaw. Useful set: happy, laugh, ah, shout, ee, oh, oo, clenched, smile, frown, grin and smirk (one corner higher, so the curves run from corner to corner instead of half and mirrored), wavy for embarrassed. Tongue at the upper lip: an own half round form that rises out of the mouth line at one side and otherwise waits deep in the head.

Traps:
- Depth of skin that hangs on the jaw must be read at its **old** place on the jaw. Read at the new, lower place it falls back and gums and cavity show through the chin.
- No step beside the corners of the mouth: jaw movement of upper and lower points must become equal there.
- After every mouth shape, shoot rays from the front at the skin **of that shape** and push cavity, teeth and gums behind it (.10). This removed the last spots under the lip.

- Points of gums and cavity that lie below the chin find no skin in front of them: draw them inwards. But never do this at the height of the open mouth, there a ray also finds nothing (the lower teeth were pulled into the throat that way).
- The upper lip rises towards a nose that stands still. Let its movement fade evenly (a straight line over 42 px); a soft curve folds the skin and shows black crumbs.
- From the side the line of nose base, lips and chin needs its own thin tube in the middle of the face. It lies .10 inside the skin and comes out only in the side view, and it follows the mouth shapes.
- Her brows at rest are stern. Friendly feelings need `browFlat` 1.2 to 1.5, otherwise she smiles angrily.

## Muscles, not finished faces
Make single muscles as shape keys and mix feelings from them: `blinkL/R (asleep), smileEyeL/R (laughing), eyesWide, squint, lookLeft/Right/Up/Down, irisSmall, browAngry, browUp, browSad, browFlat, smile, frown`, the mouth shapes, `tongueUp, tongueOut`, and `blush` as a colour.

| Feeling | Mixture |
|---|---|
| soft smile | smile 1, browFlat .9, blush .5, lids .08 |
| happy | mouthHappy 1, browUp .75, eyesWide .35, blush .5 |
| laughing | mouthLaugh 1, smileEye 1, browFlat 1.5, browUp .4 |
| furious | browAngry 1.5, clenched 1, squint .5 |
| shout | browAngry 1.1, shout 1 |
| surprised | browUp 1, eyesWide .7, oh .9 |
| shocked | eyesWide 1, irisSmall 1, ah 1, browUp 1.1 |
| sad | browSad 1, frown 1, lids .2, lookDown .3 |
| grin | grin 1, browAngry .35, lids .15 |
| smirk | smirk 1, browAngry .3, lids .25 |
| embarrassed | wavy 1, browSad .8, look away .8, blush .9 |
| thinking | smirk 1, tongue at the lip 1, browFlat 1.2, eyes up and aside |
| peaceful | blink 1, smile .7 |

Change feelings in about .28 s, blink in .2 s, and let the eyes move before the head.

Knowledge used in our own words from the drawing guides on animeoutline.com (mouth expressions, teeth, face structure, clothes, light on the face). Read there when a new expression or garment is needed; never copy their pictures or text.

## The open mouth from the side

- **Open the skin as an oval.** From the front only width and height are seen, so the corner can lie far back in depth (about 8 to 12 % of the width of the face behind the lips) without changing the front. The edge runs as one smooth oval from the upper lip round the corner to the lower lip; the middle of both lips stays where it is. With a corner just behind the lips the mouth looks like a small cut.
- **The cheek goes back with it.** Skin that already lies deeper stays (take the larger of both depths, with the true depth of each point), skin next to the lip follows the lip. A guessed depth folds the cheek.
- **Everything behind follows:** lining, gums, teeth and tongue get the same extra depth; the lining ends in front of the neck.
- **The far lip closes the mouth:** a sheet in the middle of the head (x = 0) between both lips: dark inside, at its front edge a thin strip of skin between two lines. This edge curves inwards too, like the near one (about a quarter of the opening); a straight edge looks cut off. Drawn only from the side, like a contour.
- **Lip shade:** a soft darker band above the upper lip and a lighter one on the lower lip, thin at both ends, laid on the skin of each mouth shape.
- An outline across the cheek beside an open mouth is right for front and three-quarter, and wrong from the side: leave it out there.
- Pictures made by AI are right from one angle only. Take single ideas from them (shade, line), never the whole mouth; judge the form from front, three-quarter and side.

## The look at rest: brows and upper lash

The character of a face sits in about ten pixels round the eyes. Lay a grid over the front picture and over the model at the same scale before changing anything.

- **Brow**: nearly one straight slope. Strict = the inner end is low and close to the lid fold, the outer half stays calm. An inner end that bends down like a hook looks worried.
- **Upper lash covers the top of the iris.** Skin between lash and iris makes a wide, surprised eye.
- **The light spot in the iris stays whole** below the lash. A lash that cuts it, or a flat brow over a half covered iris, looks sleepy.
- Small second points at the outer and inner end of the lash give it life.
- Check front, 35 degrees and side together: the slope of a brow looks steeper on the far side.

## A full set of feelings on a ready head

- **Stronger than real life.** A drawn face shows less than a photo, so shapes at 50 to 80 % look sleepy. Brows, lids and mouth corners go to 110 to 150 % (raise the limit of the shape keys to 2). Check after that that lids and eyeballs do not touch.
- **Both halves of the face and the head speak.** Wink, doubt, pride and thinking live from one side only. Add a gaze and 3 to 8 degrees of head: down for anger and sadness, back for surprise, to the side for doubt.
- **Brows first:** inner ends up = sad, afraid; down and together = angry; all up = surprised; one up = doubtful. Anger and fear both have open eyes, only the brows tell them apart.
- **A smile lifts the corners, not the whole upper lip.** An extra lip raiser opens a dark gap above the teeth.
- **Rows of teeth:** the biting edge runs up towards the gum at the back (from 40 % of the half width, down to a fifth of the height), and every face of the row that looks inwards has the dark colour of the mouth. Otherwise a head that tilts back shows the white inside and a cut-off end like a block.
- Brows and mouth lines lie on the skin: strong feelings bury them. Put them 1 to 2 % of the head further out.
- Check all feelings at half and at full strength: 0 crossings of teeth, tongue, eyes and skin. Look at all of them in one sheet, front and turned by about 40 degrees.
- **No outline inside the mouth.** Teeth and tongue are only colour (the line tool leaves every part named Teeth or Tongue out). An outline there cuts the white row in two, because the gum edge shows below the lip when the head tilts back.
- A line that exists as an object (jaw line) must not be drawn a second time from the depth: set a calm place on each jaw corner.
- **Teeth grow out of the gum.** The upper row reaches up behind the lip along its whole length, and further up towards the corners, because a smile lifts them. A row that ends just at the lip hangs in the air as soon as the head turns. Measure how far it can go: raise the gum edge step by step against the skin of all feelings at half and full strength and take the highest place without a crossing. Look from 0, 20, 40, 60 and 90 degrees.
- **The line of the lips has two lives.** Open mouth: it sticks to the surface of the lips (nearest place on the skin), a fixed distance makes it float in front of the profile. Closed mouth: one line only, which comes a little forward when the lips press together.
- **A calm place quiets only the skin itself.** The outline where skin meets hair, collar or background must run through it without a gap. After every change to calm places follow the outline of the face once all round, in the front view and turned.

## The complete set (60)

- **Good:** calm, soft smile, happy, laughing, wink, smirk, excited, in love, relieved, peaceful, proud. **Shy:** embarrassed, shy, pleading. **Fear:** surprised, shocked, afraid, worried, nervous, panicked. **Sad:** sad, close to tears, crying, disappointed, pain. **Anger:** annoyed, angry, furious, shouting, disgusted, determined, cold glare, suspicious. **Quiet:** doubtful, confused, thinking, bored, exhausted, sleepy, eyes closed. **Mouth:** yawning, pouting, whistling, puffed cheeks, biting the lip, tongue out. **Talking:** AH, EE, OH, OO, EH, M, F, L. **Eyes:** left, right, up, down, wide, half closed.
- **Marks on the skin** belong to some of them: blush (one or two steps), tears, drops of sweat, tired rings. Flat shapes laid on the skin and bound to it, each its own object that is only switched on and off. How water looks: see "Tears and sweat" below.
- **Clenched teeth** (pain, nervous): lips open and the jaw closed a little further than at rest (about 1 degree, found by measuring) until both rows just meet. At 0 a strip of tongue can still show between them, too far and the rows cross. Closed lips in a feeling (disgust) must really touch, or the gap becomes a thick black line.
- **Tongue out:** measure the lower lip in the open pose, lead the middle line of the tongue over the lower teeth and over the lip, and let it hang in front. Halfway it must wait inside (out to the power of 3.5), or it cuts through the teeth.
- **Whistling and puffed cheeks:** jaw at 0. Cheeks more than 1.4 push the inside of the mouth through the skin.
- In F and in biting the lip the teeth touch the lip on purpose. Everywhere else the crossing check stays at 0.
- Look at references for the feelings (brows, lids, which corner moves), never for the face.
- **The tongue is wide.** It fills the mouth nearly to the corners: half width about 0.9 of the upper row, flat, round in front, a shallow groove along the middle, its edges lying over the lower teeth. A tongue made narrow so that it fits between the lower teeth looks like a stick. Build it from even rings (40 along, 18 round), not from a coarse ready mesh: its edge stays clean in every shape. Coming out takes two steps: first it rises over the teeth, then it slides over the lip, where it is about half as wide and has a round tip. Check at a quarter, half, three quarters and full.
- **The tongue has an outline, the teeth have none.** A thin line (about three quarters of the normal width) only where the tongue's own edge lies in front: against the dark room, the lip or the air. Where lip or teeth cover it there is no second line. `depthlines.py` does this by itself for a part whose name starts with "Tongue".

## Tears and sweat

Milky white with a brown edge looks like a ribbon or plastic. Water is known by what it does with light:

- **The skin shows through.** The body is only 15 to 20 % pale blue, a little darker in the upper part of a drop, bright at its lower end (the light gathers there). Use clean blending, not dithered transparency: that gives grain.
- **The edge is light**, nearly white on the side of the light, pale blue on the other side. No dark blue, no brown, no black.
- **Two lights in every drop:** an upright oval at the upper left, a thin curve at the lower right. Short broken streaks along a stream.
- **A small shade on the skin** beside and below it, on the side away from the light. It lifts the water off the skin and makes the light edge visible on light skin.
- **Shape:** a round end with a soft shoulder into a thin neck, never a ball on a stick. The wet way above a drop of sweat fades out upwards and has no edge there.
- **Tears** first stand along the whole lower lid, leave it at the outer part as a wide funnel, run thin and a little uneven, and end in a hanging drop. Left and right differ in length. With closed eyes they come out from under the lash. Eyes close to tears get the standing water and one short tear.
- **Sweat** sits at the temple, beside the eye and on the forehead, not under the eye: there it reads as a tear. Raised brows press the forehead together, so drops there are built up to twice as long.

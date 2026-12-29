# Version 3 task board
States: to do / fixing / check / sent back / passed. The user's comments on versions 1-2: neck in pillow, crowd stops on stairs, body floating on lap, key hand not real, Selvam hair (all fixed in v2: keep them fixed), and "so many issues, make it even more realistic".

## A. s01 door (0-7 s), s03 graves (11-16 s): s01 passed, rendering; s03 passed, rendering
- s01: wood grain runs across the planks; must run along each plank, each plank slightly different, worn edges, real hinges, a bolt that is mounted, scuffed plaster. Keep the feet shadow under the door.
- s03: slabs look like cardboard lids swinging open, soil lumps are plastic pebbles, ground is flat. Make it an Indian village burial ground at dawn: soil mounds burst open from below with rough crumbly earth and a dark hole, broken and tilted old stones of different shapes, dry grass, a few withered marigold garlands and a white cloth scrap. Soil slides and falls slightly during the shot. No bodies.

## B. s02 street (7-11 s), s04 school (16-20 s): passed, in the render queue
- s02: grey and flat, houses are blank boxes, auto has broken-looking dark faces. Needs depth and contrast at dawn, warm low light on one side, real house fronts (doors, windows with grilles, steps, painted lower band, wires, water stains, posters without readable names, tiled or tin edges), ground with tyre marks and litter; fix or turn the auto so it looks right.
- s04: wall stains look like army camouflage; school is a box; the lit window is a blank square; glass on the wall is barely seen. Make a Tamil Nadu government school: wall with fine stains and a painted band, a name board with blurred lettering, windows with bars and a warm light with depth inside, a tree or palms, lamp light on the gate. Someone's shape passes the lit window once.

## C. s05 sleepers (20-26 s), s12 lap (62-68 s), s13 tank room door (68-75 s): s13 passed, rendering; s12 passed, in the queue; s05 fixed, checked by the lead, in the queue
- s05: sleepers are coloured lumps. Real people must be seen asleep (villager lying, heads on bundles or arms, sheets over bodies), woven mats, cotton sheets with folds; Meena's pillow looks like plastic: cotton pillow with creases; softer torch edge with a brighter centre.
- s12: keep the body resting. Father's torso is stiff: lean him over her, head bowed towards her; more depth behind (far town, a few stars or faint clouds); lantern flicker.
- s13: black shadow hides the father's chin and mouth; his palm hovers off the door. Palm must rest on the door, ear close to it, face readable, breathing and a small reaction to each of the three knocks (frames 50, 66, 82).

## D. knock.py gate scene (26-41 s), s08 crowd (41-46 s), s09 bolt (46-49 s): s08 and s09 rendered; knock.py fixed, queued for render
- knock: wife is almost only a black shape: a little cold rim light so the saree, wet hair and one side of her face can just be made out, still frightening; she sways very slightly. Clock scene is fine. Selvam's hair stays as it is.
- s08: three lamp dots at the top edge; people are evenly spaced copies; pack them at the gate, vary heights, some in sarees; a slow common sway.
- s09: the hand is a stiff claw and does not grip. Fingers must wrap over the bolt with the thumb under it, lift it with weight and a small slip, knuckles and wrist natural, skin not waxy, arm smooth (it shows flat faces now).

## E. s10 stairs (49-57 s), s11 terrace door (57-62 s): s10 passed, in the queue; s11 fixed, checked by the lead, in the queue
- s10: father's lower legs sink into the steps; feet must land on steps. Replace the crowd with `villager()` (first 6-8 people), different speeds, some look back or hold the wall, one stumbles. Father is a walker among runners: he must hurry and look at Meena or behind him. Walls are blown out at the edges: stained school stairwell with a painted lower band and a handrail. Keep everyone moving to the last frame.
- s11: hands wave in the air: they must grip the bars or press on them, and pull on the hits. Use `villager()` for the faces, afraid, close to the bars. Father blocks the view in the middle: keep him at the side, back turning from the door, hands over his ears or against the wall.

## s14 key (75-80 s): wall and door frame matched to s13, queued for render

## User, 23:17: "the final cut will be a so realistic Tamil cinematic film, like shot on a Blackmagic camera"
Done in the join (`v3/grade.py`, `shots/join_v3.py`): 2.39:1 wide picture, film contrast, warm light and cool shadow, glow around lights, slight lens mist, live grain, subtitles in the lower black bar. For video-final-verify: the picture is now 1920x1080 with black bars above and below.

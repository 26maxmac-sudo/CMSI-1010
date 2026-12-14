# Agent Log

AI use after the initial build of the game.

| Timestamp (PST) | Student | Model | Effort |
| --- | --- | --- | --- |
| 2026-12-09 ~16:24 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 ~16:25 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 ~16:26 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 16:27 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 16:29 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 16:31 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 16:33 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 16:38 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 16:39 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 16:42 | Max MacDonald | Claude Opus 5.5 | TODO |
| 2026-12-09 16:43 | Max MacDonald | Claude Opus 5.5 | TODO |

## 1. Individual project

**Prompt:** "there is no team anymore its indivdual"

**Response:** Confirmed that the team steps (inviting collaborators, several commits per member) no longer apply. No code changes were needed.

## 2. Hold off on git

**Prompt:** "don't push to git yet"

**Response:** Agreed not to commit or push anything until asked.

## 3. Rename the game file

**Prompt:** "rename flappy_bird.py to fly_like_an_eagle.py"

**Response:** Renamed the file to `fly_like_an_eagle.py`. No code inside referred to the old name, so nothing else changed.

## 4. Write this log

**Prompt:** "write agent.md but dont include the first build out instruction, only the stuff we do now to update it after"

**Response:** Created this file, `agent_log.md`, covering only the prompts after the initial build.

## 5. Make the bird an eagle

**Prompt:** "change the bird to be an eagle"

**Response:** Replaced the yellow circle with a simple bald eagle drawn from basic shapes: brown body, dark brown wing, white head and tail, yellow beak, and an eye. The collision circle stayed the same size, so gameplay is unchanged.

## 6. Bigger, higher-definition eagle

**Prompt:** "make the eagle slightly larger and also make it higher definition"

**Response:** Made the eagle about 25% larger (collision radius 18 to 22). Redrew it with more detail (layered wings with feather lines, fanned tail, lighter chest, hooked beak, golden eye, legs with talons). It is drawn once at 4x size and smoothly scaled down, which gives it smooth, anti-aliased edges.

## 7. Speed-up and flapping wings

**Prompt:** "make the speed increase by 1.5% every time it passes through a pipe gap, also make the eagles wings physically flap up and down"

**Response:** The pipe speed now starts at 4 and is multiplied by 1.015 each time a pipe is passed. The eagle's wings now pivot at the shoulder through a full wingbeat, from raised above the back down to below the belly. The game prerenders 24 eagle frames at startup and cycles through them, about 2.5 wingbeats per second.

## 8. Christmas theme

**Prompt:** "make i christmas themed with it being snowing and the pipes being candy canes"

**Response:** Replaced the blue sky with a winter night gradient and added 160 snowflakes. They fall at different speeds by size, drift side to side, and keep falling on the game over screen. The green pipes are now red-and-white diagonally striped candy canes, shaded to look round, with rounded ends at the gap. Text is now white so it shows on the dark sky. Collisions still use the same rectangles.

## 9. Santa hat

**Prompt:** "put a santa hat on the eagles head"

**Response:** Added a red Santa hat with a darker shaded side, a white fur brim, and a white pom-pom on a tip that flops back behind the head. It is drawn into the high-definition eagle sprite, so it is smooth-edged and appears in every wingbeat frame.

## 10. Snow on the ground

**Prompt:** "put snow on the bottom of the theme"

**Response:** Added rolling snowdrifts along the bottom of the screen, shaded white to pale blue with a few icy sparkles. They scroll with the candy canes, so the canes look planted in the snow, and they also show on the game over screen. The eagle now stops at the top of the snow, and the gaps between canes were moved up so they never end up buried.

## 11. Restart with space

**Prompt:** "add a restart game feature by hitting space while on quote screen"

**Response:** Pressing space on the game over screen now starts a new game, with the eagle centered, new canes, score 0, and the speed back to the start. The game over screen shows "Press space to play again". Every game still appends its own line to `scores.txt`. Keys pressed while the quote is loading are ignored, so a held space can't skip the screen by accident. The falling snow carries over between games.

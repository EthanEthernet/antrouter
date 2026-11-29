# AntRouter rulebook

You bring the prompt. Mandu finds the trail.

AntRouter is a companion game about choosing an AI model. You type the prompt you would give an AI, Mandu the anteater picks the best of seven models across Claude, ChatGPT and Gemini, says why and how sure he is, and learns from what you decide. There is no way to lose: the goal is to route prompts, steer Mandu until his picks match yours, and grow his level, crumbs and wardrobe along the way.

## The loop

Every prompt goes around the same loop, shown in the Core loop strip on the Route tab.

1. **Ask.** Type a prompt (or tap a sample) and press Route prompt, or Ctrl+Enter (Cmd+Enter on a Mac).
2. **Route.** Mandu reads the prompt and follows the trail to a model.
3. **Reveal.** The result card shows the pick, the reason and how sure Mandu is.
4. **Steer.** Agree with **Good route**, or tap another model to reroute.
5. **Learn.** Mandu updates his trail for that kind of prompt.
6. **Reward.** XP and crumbs arrive. A loop counts as complete once you have routed, seen the pick and decided (Good route or a reroute).
7. **Customize.** Spend crumbs in the Shop, then ask again.

While Mandu is still on the trail, the Route button reads "Mandu is eating…" and waits for him.

## How Mandu picks

- **Task.** Keywords in your request decide the kind of prompt: code, reasoning & analysis, creative writing, quick fact, summarizing or everyday chat. Pasted material (a code block, or a long paragraph separated from your question by a blank line) is what the prompt is about, so it doesn't decide the task.
- **Difficulty.** Length and words such as "step by step", "edge cases" or "in depth" make a prompt harder: easy, medium or hard.
- **Score.** Each model has ratings for quality on each task, speed and cost. Hard prompts weigh quality more; easy ones favour fast, cheap models. Scores are out of 100.
- **App.** If you choose Claude, ChatGPT or Gemini under "Mandu is working in", only that app's models can be picked.
- **Confidence.** The gap between the top two scores: under 4 points is a **Close call** (under 8 when the keywords point two ways), under 10 is a **Likely pick**, otherwise a **Clear pick**.
- **Reason.** The card explains the pick. If one of your trails changed it, the reason says so.

The model ratings are estimates, not live benchmarks.

## How Mandu learns

Trails are kept separately for each kind of prompt at each difficulty, so steering easy code prompts leaves hard code prompts alone.

| Your decision | Effect on the trail |
| --- | --- |
| Reroute to another model | +8 points to the model you chose, −4 to Mandu's original pick (once per result) |
| Good route | +3 points to the pick |

A trail's effect is limited to between −30 and +40 points per model. You can see every trail on the Trails tab and forget one for 5 crumbs, or reset all trails and the belly for free.

## XP, levels and unlocks

| Action | XP | Crumbs |
| --- | --- | --- |
| Route a prompt | 4 | 3 |
| Good route | 10 | 4 |
| Reroute (first time per result) | 10 | 3 |
| Open the pick in its app (once per result) | 5 | 2 |
| Complete a loop | 5 | 3 |
| Finish a quest | 5 | the quest's reward |
| Earn a badge | 15 | 10 |

| Level | XP | Unlocks |
| --- | --- | --- |
| Lv1 Pup | 0 | |
| Lv2 Forager | 120 | Score bars: every model's score on each pick |
| Lv3 Tracker | 320 | Close-call alerts: on close calls the runner-up and why, for free |
| Lv4 Trailblazer | 600 | Priority dials: how much you care about quality, speed and cost |

## Crumbs

Crumbs are points. Spend them on:

- **Second opinion** (6 crumbs): why the runner-up lost and what it does better. Free on close calls from Lv3.
- **Forget a trail** (5 crumbs, Trails tab).
- **Gear and scenes** in the Shop.

## Quests

Three quests are active at a time. Finishing one pays its crumbs and rotates in the next.

| Quest | Reward |
| --- | --- |
| Route 3 prompts | 8 |
| Reroute a pick you disagree with | 6 |
| Route inside one app (pick Claude, ChatGPT or Gemini first) | 6 |
| Mark a Good route | 5 |
| Open a pick in its app | 5 |
| Feed Mandu ants from all 3 families | 10 |
| Pet Mandu 3 times | 4 |
| Buy or put on gear in the shop | 5 |
| Spend crumbs on a second opinion or on forgetting a trail | 4 |
| Route a hard prompt | 6 |
| Route a coding prompt | 5 |
| Let Mandu nap | 3 |
| Make Mandu cheer: type zot | 3 |
| Send a suggestion: pick Use suggested prompt, then Open in | 5 |
| Route 5 more prompts | 12 |

## Badges

| Badge | How to earn it |
| --- | --- |
| First trail | Route your first prompt |
| Changed my mind | Reroute a pick |
| Good nose | Mark a Good route |
| Tri-colony | Feed Mandu ants from Claude, GPT and Gemini |
| Zot! | Make Mandu cheer |
| Full belly | Route 9 prompts |
| Dressed up | Buy something in the Shop |
| Took the tip | Send the prompt adapter's suggestion |
| Regular | Complete 10 loops |
| Top of the hill | Reach Lv4 Trailblazer |

## Shop

Items unlock by level. One scene and one thing on the head at a time; putting on another replaces it.

| Item | Level | Crumbs |
| --- | --- | --- |
| Tail bow | 1 | 10 |
| Party hat (head) | 1 | 20 |
| UCI bandana | 2 | 30 |
| Night sky (scene) | 2 | 80 |
| Cool shades | 3 | 40 |
| Desert ant hill (scene) | 3 | 110 |
| Golden trail | 4 | 60 |
| UCI campus (scene) | 4 | 140 |
| Graduation cap (head) | 4 | 150 |

## Prompt suggestions

When your prompt could be clearer for the model Mandu picked, a "Mandu suggests" panel shows each change, why, and its source, as a diff. Your original is sent unless you choose **Use suggested prompt** (you can also edit it). Creative writing, edit or translate requests and sensitive topics are left alone. Turn suggestions off in Settings.

## Care and play

Pet Mandu, let him nap, wake him up, or type **zot** (or press Zot!) for a victory dance. The window lights on his terminal hide him (red), minimize him (yellow) or expand him (green).

## Screens and settings

- **Title screen** (website): Start or Continue, the 1-minute tour, New game (asks twice), music and effects.
- **Main screen**: the prompt box, Mandu, and the Route, Trails, Progress, Shop and About tabs.
- **Exit screen**: End session shows a recap of this session. A session survives reloads and a closed popup, and ends after 30 idle minutes or when you go back to the title.
- **Settings**: Calm mode (Mandu holds still between routes, fewer pop-ups, only key sounds, no zot shortcut), prompt suggestions, the zot shortcut, music and effects volume, and save codes.
- **Chrome extension**: the same game in a toolbar popup, without the title screen and tour.

## Saving

Progress saves in your browser; there is no account. The website and the extension keep separate saves: in Settings, copy your save code on one and load it on the other. Routing happens on your computer; your prompt leaves it only when you press Open in.

## Glossary

| Word | Meaning |
| --- | --- |
| Trail | What Mandu has learned about which model you prefer for one kind of prompt at one difficulty |
| Crumbs | Points you earn by playing and spend in the Shop, on second opinions or on forgetting a trail |
| Snatch | Mandu's tongue grabbing an ant in the chosen model's color: the moment the pick is made |
| Belly | Mandu's see-through stomach; each ant is one routed prompt, showing your Claude / GPT / Gemini split |
| Close call | The top two models scored within a few points, or the prompt's keywords pointed two ways |
| Loop | One trip around Ask, Route, Reveal, Steer, Learn, Reward and Customize |
| Zot | UC Irvine's anteater cheer; typing it makes Mandu dance |

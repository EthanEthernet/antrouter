# Model ratings: Beta check (November 2026)

AntRouter scores seven models on a 0 to 10 quality scale per task (`src/models.js`), plus speed and cost. The ratings are estimates for a game, not live benchmarks. For Beta we checked the two task ratings that public human-preference data covers most directly, creative writing and everyday chat, against the Arena leaderboard (formerly LMArena).

## Sources

Read on November 28, 2026; both boards were last updated November 22, 2026.

- **Creative Writing**: [arena.ai/leaderboard/chat/text/creative-writing](https://arena.ai/leaderboard/chat/text/creative-writing) (1,508,322 votes, 425 models)
- **Text, overall ("best at everyday chat")**: [arena.ai/leaderboard/chat/text](https://arena.ai/leaderboard/chat/text) (9,241,799 votes, 427 models)

## What the boards show

| Board | Best Claude | Best Gemini | Best OpenAI |
| --- | --- | --- | --- |
| Creative Writing | Claude Fable 5.2 (Max), 1525 | Gemini 4 Argon (High), 1521 | not in the top 15 (15th place is 1482) |
| Text, overall | Claude Opus 5.5 (High), 1507 | Gemini 4 Carbon (High), 1527 | not in the top 15 (15th place is 1493) |

The top four on Creative Writing are within 7 points (1525, 1521, 1518, 1518), which the board's confidence intervals treat as a tie. On the overall Text board, Gemini's best model leads Claude's by 20 points.

## How we turned that into ratings

Our families stand for each vendor's strongest tier (Claude Opus, GPT flagship, Gemini Pro), so we compared the best model from each lab. A gap under 10 Arena points counts as a tie (the same rating within 0.1); a clear lead of about 20 points is worth about 0.2 on our scale.

| Rating | Was | Now | Why |
| --- | --- | --- | --- |
| Gemini Pro, creative writing | 8.7 | 9.4 | Gemini's best is 4 points behind Claude's best (a tie), so it sits 0.1 under Claude Opus (9.5) instead of 0.8 under |
| Gemini Pro, everyday chat | 8.6 | 9.2 | Gemini's best leads Claude's best by 20 points, so it sits 0.2 above Claude Opus (9.0) |

No other rating changed. The boards also suggest our GPT ratings for these two tasks may be high (no OpenAI model in either top 15), and that Gemini Flash is strong at creative writing (Gemini 3.8 Flash is 10th, at 1490). We left those for the next check, because the board doesn't list the specific OpenAI models we would need to place.

## Effect on picks

Gemini Pro's scores rise by about 16 points on creative prompts and about 12 on chat prompts. None of the sample prompts changes its pick; the finals-week poem becomes a close call between Claude Sonnet and Gemini Pro, and in Gemini mode chat prompts become close calls between Gemini Flash and Gemini Pro.

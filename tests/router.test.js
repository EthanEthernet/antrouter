const test = require('node:test');
const assert = require('node:assert/strict');
require('../src/models.js');
require('../src/router.js');
const { router } = globalThis.AntRouter;

// Captured from the single-file prototype at commit b893370: platform, prompt, task, complexity, ranking, reason
// Gemini Pro's creative and chat ratings were raised for Beta (docs/model-ratings.md); the two poem rows carry its new score.
const BASELINE = [
 ['any','Fix this off-by-one bug in my Python loop','code','0.432','sonnet:84 opus:77 gpt:76 gpro:70 haiku:64 gflash:64 gptmini:58','Claude Sonnet is the strongest fit for code at this difficulty.'],
 ['any',"What's the capital of Australia?",'fact','0.214','gflash:68 haiku:64 gptmini:58 gpro:57 sonnet:56 gpt:52 opus:44','A simple quick fact prompt, so a fast, inexpensive model does the job.'],
 ['any','Write a short poem about finals week at UCI','creative','0.336','sonnet:70 gpro:70 opus:67 gpt:57 haiku:53 gflash:49 gptmini:41','Claude Sonnet is the strongest fit for creative writing at this difficulty.'],
 ['any','Compare fixed vs floating exchange rates for an emerging market, step by step','reason','0.684','gpt:100 opus:97 sonnet:96 gpro:93 gflash:67 gptmini:60 haiku:49','GPT flagship is the strongest fit for reasoning & analysis at this difficulty.'],
 ['any','Summarize this 20-page article into key points','summarize','0.342','gflash:83 gpro:73 sonnet:68 haiku:65 opus:60 gptmini:58 gpt:57','A simple summarizing prompt, so a fast, inexpensive model does the job.'],
 ['any','Design the database schema for a ride-share app, handle edge cases','code','0.842','opus:100 sonnet:100 gpt:100 gpro:96 haiku:79 gflash:75 gptmini:68','Claude Opus is the strongest fit for code at this difficulty.'],
 ['claude','Fix this off-by-one bug in my Python loop','code','0.432','sonnet:84 opus:77 haiku:64',"You're in Claude; its middle tier handles this code prompt well without paying for the top model."],
 ['claude',"What's the capital of Australia?",'fact','0.214','haiku:64 sonnet:56 opus:44',"You're in Claude and this simple quick fact prompt doesn't need more than its fastest, cheapest tier."],
 ['claude','Write a short poem about finals week at UCI','creative','0.336','sonnet:70 opus:67 haiku:53',"You're in Claude; its middle tier handles this creative writing prompt well without paying for the top model."],
 ['claude','Compare fixed vs floating exchange rates for an emerging market, step by step','reason','0.684','opus:97 sonnet:96 haiku:49',"You're in Claude and this is a demanding reasoning & analysis prompt, so it's worth Claude's strongest tier."],
 ['claude','Summarize this 20-page article into key points','summarize','0.342','sonnet:68 haiku:65 opus:60',"You're in Claude; its middle tier handles this summarizing prompt well without paying for the top model."],
 ['claude','Design the database schema for a ride-share app, handle edge cases','code','0.842','opus:100 sonnet:100 haiku:79',"You're in Claude and this is a hard code prompt, so it's worth Claude's strongest tier."],
 ['chatgpt','Fix this off-by-one bug in my Python loop','code','0.432','gpt:76 gptmini:58',"You're in ChatGPT and this is a demanding code prompt, so it's worth ChatGPT's strongest tier."],
 ['chatgpt',"What's the capital of Australia?",'fact','0.214','gptmini:58 gpt:52',"You're in ChatGPT and this simple quick fact prompt doesn't need more than its fastest, cheapest tier."],
 ['chatgpt','Write a short poem about finals week at UCI','creative','0.336','gpt:57 gptmini:41',"You're in ChatGPT; this creative writing prompt is simple, but ChatGPT's strongest tier is clearly better at it."],
 ['chatgpt','Compare fixed vs floating exchange rates for an emerging market, step by step','reason','0.684','gpt:100 gptmini:60',"You're in ChatGPT and this is a demanding reasoning & analysis prompt, so it's worth ChatGPT's strongest tier."],
 ['chatgpt','Summarize this 20-page article into key points','summarize','0.342','gptmini:58 gpt:57',"You're in ChatGPT and this simple summarizing prompt doesn't need more than its fastest, cheapest tier."],
 ['chatgpt','Design the database schema for a ride-share app, handle edge cases','code','0.842','gpt:100 gptmini:68',"You're in ChatGPT and this is a hard code prompt, so it's worth ChatGPT's strongest tier."],
 ['gemini','Fix this off-by-one bug in my Python loop','code','0.432','gpro:70 gflash:64',"You're in Gemini and this is a demanding code prompt, so it's worth Gemini's strongest tier."],
 ['gemini',"What's the capital of Australia?",'fact','0.214','gflash:68 gpro:57',"You're in Gemini and this simple quick fact prompt doesn't need more than its fastest, cheapest tier."],
 ['gemini','Write a short poem about finals week at UCI','creative','0.336','gpro:70 gflash:49',"You're in Gemini; this creative writing prompt is simple, but Gemini's strongest tier is clearly better at it."],
 ['gemini','Compare fixed vs floating exchange rates for an emerging market, step by step','reason','0.684','gpro:93 gflash:67',"You're in Gemini and this is a demanding reasoning & analysis prompt, so it's worth Gemini's strongest tier."],
 ['gemini','Summarize this 20-page article into key points','summarize','0.342','gflash:83 gpro:73',"You're in Gemini and this simple summarizing prompt doesn't need more than its fastest, cheapest tier."],
 ['gemini','Design the database schema for a ride-share app, handle edge cases','code','0.842','gpro:96 gflash:75',"You're in Gemini and this is a hard code prompt, so it's worth Gemini's strongest tier."],
];
const ranking = d => d.order.map(m => m.id + ':' + d.final[m.id]).join(' ');

for (const [platform, prompt, task, cx, rank, reason] of BASELINE) {
  test(`${platform}: ${prompt}`, () => {
    const d = router.decide(prompt, platform, {});
    assert.equal(d.task, task);
    assert.equal(d.complexity.toFixed(3), cx);
    assert.equal(ranking(d), rank);
    assert.equal(d.reason, reason);
  });
}

test('the six original sample prompts are unchanged, and four Beta samples follow them', () => {
  assert.deepEqual(router.SAMPLES.slice(0, 6), BASELINE.slice(0, 6).map(r => r[1]));
  assert.equal(router.SAMPLES.length, 10);
});

test('each Beta sample prompt routes to the task it was written for', () => {
  const want = ['code', 'fact', 'creative', 'chat'];
  router.SAMPLES.slice(6).forEach((p, i) => assert.equal(router.classify(p).task, want[i], p));
});

test('classify edge cases', () => {
  for (const [text, task, cx] of [['zot','fact','0.156'],['hello there','fact','0.172'],['why is the sky blue','reason','0.388'],['','fact','0.150']]) {
    const c = router.classify(text);
    assert.equal(c.task, task, text);
    assert.equal(c.complexity.toFixed(3), cx, text);
  }
});

test('short creative prompts read as creative writing, not quick facts', () => {
  for (const text of ['Write a haiku about the ocean', 'Tell me a joke', 'Two poems about rain', 'a limerick for my cat', 'Song lyrics for a breakup'])
    assert.equal(router.classify(text).task, 'creative', text);
});

const ARTICLE = 'The ant colony optimization algorithm was introduced by Marco Dorigo in 1992. '.repeat(8).trim();
const PY_ARTICLE = 'Python developers often debug a slow loop by profiling the function and fixing the bug in the API layer. '.repeat(4).trim();

test('"main points" of a pasted article reads as summarizing, not chat', () => {
  assert.equal(router.classify('What are the main points?\n\n' + ARTICLE).task, 'summarize');
  for (const q of ['Give me the gist', 'Any key takeaways?', 'Quick overview please', 'What is this about?', 'Recap this for me'])
    assert.equal(router.classify(q).task, 'summarize', q);
});

test('keywords inside pasted text do not decide the task', () => {
  assert.equal(router.classify('What are the main points?\n\n' + PY_ARTICLE).task, 'summarize');
  assert.equal(router.classify('Who is the author of this?\n\n' + PY_ARTICLE).task, 'fact');
});

test('a pasted text with no clear instruction: prose is summarizing, a code block is code', () => {
  assert.equal(router.classify('Thoughts?\n\n' + ARTICLE).task, 'summarize');
  assert.equal(router.classify('Thoughts?\n\n```js\nfor (let i = 0; i <= n; i++) total += a[i];\n```').task, 'code');
});

test('the instruction still wins when it names a task', () => {
  assert.equal(router.classify('Write a short poem inspired by this:\n\n' + ARTICLE).task, 'creative');
  assert.equal(router.classify('Find the bug in this code\n\n```py\nfor i in range(10):\n    print(i)\n```').task, 'code');
});

test('platform filter only returns that vendor', () => {
  assert.deepEqual(router.allowedModels('gemini').map(m => m.id), ['gpro', 'gflash']);
  assert.deepEqual(router.allowedModels('claude').map(m => m.id), ['opus', 'sonnet', 'haiku']);
  assert.equal(router.allowedModels('any').length, 7);
});

// Playtest 3: once a trail changed the pick, the card named one model and explained another.
test('when a learned trail changes the pick, the reason names the final pick and says a trail did it', () => {
  const d = router.decide('Fix this off-by-one bug in my Python loop', 'any', { 'code:medium': { gpt: 0.08, sonnet: -0.04 } });
  assert.equal(ranking(d), 'gpt:84 sonnet:80 opus:77 gpro:70 haiku:64 gflash:64 gptmini:58');
  assert.equal(d.reason, "You've steered medium code prompts like this to GPT flagship, so Mandu follows that trail.");
});

test('the reason always names the model on the card, however the trails point', () => {
  const prompts = ['Fix this off-by-one bug in my Python loop', "What's the capital of Australia?", 'Write a short poem about finals week at UCI', 'Summarize this 20-page article into key points'];
  for (const platform of ['any', 'claude', 'chatgpt', 'gemini']) for (const text of prompts) for (const m of router.allowedModels(platform)) {
    const key = router.decide(text, platform, {}).key;
    const d = router.decide(text, platform, { [key]: { [m.id]: 0.4 } });
    const named = router.allowedModels('any').filter(x => d.reason.includes(x.name)).map(x => x.id);
    assert.ok(named.every(id => id === d.order[0].id), `${platform} / ${text} / ${m.id}: card ${d.order[0].name}, reason "${d.reason}"`);
    if (d.order[0].id !== router.decide(text, platform, {}).order[0].id) assert.match(d.reason, /trail/, d.reason);
  }
});

test('a trail that does not change the pick keeps the usual reason', () => {
  const d = router.decide('Fix this off-by-one bug in my Python loop', 'any', { 'code:medium': { sonnet: 0.03 } });
  assert.equal(d.reason, 'Claude Sonnet is the strongest fit for code at this difficulty.');
});

test('learning is per task and difficulty: an easy-code trail leaves hard code alone', () => {
  const easy = router.decide('Fix this off-by-one bug in my Python loop', 'any', {});
  assert.equal(easy.key, 'code:medium');
  const hard = router.decide('Design the database schema for a ride-share app, handle edge cases', 'any', { 'code:medium': { haiku: 0.4 } });
  assert.equal(hard.key, 'code:hard');
  assert.equal(hard.order[0].id, 'opus');
  assert.equal(router.trailKey('fact', 0.2), 'fact:easy');
  assert.equal(router.trailLabel('code:hard'), 'hard code');
  assert.deepEqual(router.migrateBias({ code: { gpt: 0.1 }, 'fact:easy': { haiku: 0.08 }, 'nope:easy': {} }), { 'fact:easy': { haiku: 0.08 } });
});

test('mixed keyword signals are flagged and lower confidence', () => {
  const d = router.decide('why is my Python loop slow', 'any', {});
  assert.equal(d.task, 'code');
  assert.equal(d.alt, 'reason');
  assert.equal(d.confidence.level, 'close');
  const clear = router.decide('Design the database schema for a ride-share app, handle edge cases', 'claude', {});
  assert.equal(clear.alt, null);
});

test('confidence comes from the gap between the top two picks', () => {
  assert.equal(router.decide("What's the capital of Australia?", 'any', {}).confidence.level, 'likely');
  assert.equal(router.decide('Compare fixed vs floating exchange rates for an emerging market, step by step', 'any', {}).confidence.level, 'close');
  assert.equal(router.decide("What's the capital of Australia?", 'chatgpt', {}).confidence.level, 'likely');
  const c = router.decide('Fix this off-by-one bug in my Python loop', 'any', {}).confidence;
  assert.equal(c.margin, 7);
});

// Playtest 3: the old wording led with the runner-up ("It's better at code"), so the loser sounded like the winner.
test('second opinion leads with why the pick won, then what the runner-up does better', () => {
  const d = router.decide('Fix this off-by-one bug in my Python loop', 'any', {});
  const s = router.secondOpinion(d, d.order[0], d.order[1]);
  assert.equal(s, "Claude Sonnet scored 84 to Claude Opus's 77. Claude Sonnet is faster and cheaper, which outweighs Claude Opus being better at code.");
});

test('priority weights change the pick: caring only about cost picks the cheapest model', () => {
  const d = router.decide('Design the database schema for a ride-share app, handle edge cases', 'any', {}, { Q: 0, S: 0, C: 1 });
  assert.equal(d.order[0].id, 'gflash');
});

test('nudge accumulates and clamps to -0.3..0.4', () => {
  const b = {};
  assert.equal(router.nudge(b, 'code', 'gpt', 0.08), b);
  assert.equal(b.code.gpt, 0.08);
  router.nudge(b, 'code', 'gpt', 0.5);
  assert.equal(b.code.gpt, 0.4);
  router.nudge(b, 'code', 'gpt', -1);
  assert.equal(b.code.gpt, -0.3);
});

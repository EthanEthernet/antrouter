const test = require('node:test');
const assert = require('node:assert/strict');
require('../src/game.js');
const { game: G } = globalThis.AntRouter;

function memStore(init = {}) {
  const d = JSON.parse(JSON.stringify(init));
  return { get: (k, f) => k in d ? JSON.parse(JSON.stringify(d[k])) : f, set: (k, v) => { d[k] = JSON.parse(JSON.stringify(v)) }, data: d };
}

test('a fresh game starts as a level 1 Pup with nothing', () => {
  const g = G.createGame(memStore());
  assert.equal(g.levelInfo().name, 'Pup');
  assert.equal(g.levelInfo().index, 0);
  assert.equal(g.state().crumbs, 0);
  assert.deepEqual(g.state().quests.map(q => q.id), ['r3', 'rr1', 'p1']);
});

test('saved progress loads on top of the defaults', () => {
  const g = G.createGame(memStore({ prog: { xp: 85 } }));
  assert.equal(g.levelInfo().name, 'Forager');
  assert.equal(g.state().crumbs, 0);
  assert.ok(Math.abs(g.levelInfo().progress - 0.25) < 1e-9);
});

test('first route pays a little XP plus the First trail badge and saves', () => {
  const s = memStore(), g = G.createGame(s), toasts = [];
  g.on('toast', m => toasts.push(m));
  g.routed('Claude', { platform: 'any', task: 'fact' });
  assert.equal(g.state().xp, 19);
  assert.equal(g.state().crumbs, 13);
  assert.equal(s.data.prog.xp, 19);
  assert.deepEqual(toasts, ['Badge: First trail  +10 crumbs']);
});

test('third route finishes a quest and rotates in the next quest', () => {
  const g = G.createGame(memStore()), quests = [];
  g.on('quest', e => quests.push(e));
  g.routed('Claude', { platform: 'any', task: 'fact' });
  g.routed('GPT', { platform: 'any', task: 'fact' });
  g.routed('Gemini', { platform: 'any', task: 'fact' });
  assert.equal(g.state().xp, 47);
  assert.equal(g.state().crumbs, 37);
  assert.equal(g.state().qdone, 1);
  assert.deepEqual(quests, [{ done: 'r3', next: 'g1' }]);
  assert.deepEqual(g.state().quests.map(q => q.id), ['g1', 'rr1', 'p1']);
  assert.ok(g.state().badges.includes('tri'));
});

test('routing inside an app counts toward the platform quest', () => {
  const g = G.createGame(memStore());
  g.routed('Claude', { platform: 'claude', task: 'fact' });
  assert.equal(g.state().quests.find(q => q.id === 'p1'), undefined);
  assert.equal(g.state().qdone, 1);
});

test('badges are only awarded once', () => {
  const g = G.createGame(memStore());
  g.zotted(); g.zotted();
  assert.equal(g.state().crumbs, 10);
  assert.equal(g.state().xp, 15);
});

test('buying gear spends crumbs, wears it and earns Dressed up', () => {
  const g = G.createGame(memStore({ prog: { crumbs: 25 } }));
  assert.equal(g.buy('hat'), true);
  assert.equal(g.state().crumbs, 15);
  assert.ok(g.wearing('hat'));
  assert.equal(g.buy('hat'), false);
  assert.equal(g.toggleWear('hat'), false);
  assert.equal(g.wearing('hat'), false);
  assert.equal(g.toggleWear('hat'), true);
});

test('locked or unaffordable gear cannot be bought', () => {
  const g = G.createGame(memStore({ prog: { crumbs: 100 } }));
  assert.equal(g.canBuy('bandana'), false);
  assert.equal(g.canBuy('bow'), true);
  assert.equal(g.buy('bandana'), false);
  assert.equal(g.state().crumbs, 100);
  const poor = G.createGame(memStore({ prog: { crumbs: 5 } }));
  assert.equal(poor.canBuy('bow'), false);
  assert.equal(poor.buy('bow'), false);
});

test('XP rewards decisions: deciding loops level up far faster than routing alone', () => {
  const routeOnly = G.createGame(memStore());
  let a = 0;
  while (routeOnly.levelInfo().next && a < 200) { routeOnly.routed('Claude', { platform: 'any', task: 'fact' }); a++; }
  const decider = G.createGame(memStore());
  let b = 0;
  while (decider.levelInfo().next && b < 200) { decider.routed('Claude', { platform: 'any', task: 'fact' }); decider.ratedGood(); decider.opened(); decider.addLap(); b++; }
  assert.ok(a >= 60, 'route-only reached max after ' + a);
  assert.ok(b <= a / 3, `deciding took ${b} loops vs ${a} plain routes`);
});

test('levels unlock routing features and announce them', () => {
  const g = G.createGame(memStore({ prog: { xp: 55 } })), ups = [];
  g.on('levelup', e => ups.push(e));
  assert.equal(g.has('scores'), false);
  g.ratedGood();
  assert.equal(g.has('scores'), true);
  assert.equal(g.has('closecall'), false);
  assert.equal(ups[0].name, 'Forager');
  assert.match(ups[0].feature, /Score bars/);
  assert.deepEqual(ups[0].unlocked, ['UCI bandana', 'Night sky']);
  const top = G.createGame(memStore({ prog: { xp: 300 } }));
  assert.ok(top.has('closecall') && top.has('dials'));
});

test('crumbs can be spent on routing help, not just gear', () => {
  const g = G.createGame(memStore({ prog: { crumbs: 10 } }));
  assert.equal(g.spend(6), true);
  assert.equal(g.state().crumbs, 4);
  assert.equal(g.spend(6), false);
  assert.equal(g.state().crumbs, 4);
  assert.equal(g.sessionSummary().spent, 6);
});

test('opening a pick in its app pays once and counts for its quest', () => {
  const g = G.createGame(memStore({ prog: { quests: [{ id: 'o1', n: 0 }, { id: 'rr1', n: 0 }, { id: 'p1', n: 0 }] } }));
  g.opened();
  assert.equal(g.state().xp, 10);
  assert.equal(g.state().qdone, 1);
});

test('reload picks up a save written by someone else (tour, save code)', () => {
  const s = memStore({ prog: { xp: 5 } }), g = G.createGame(s);
  s.set('prog', { xp: 170, crumbs: 9 });
  g.reload();
  assert.equal(g.levelInfo().name, 'Tracker');
  assert.equal(g.state().crumbs, 9);
});

test('only the first reroute of a result pays XP', () => {
  const g = G.createGame(memStore());
  g.routed('Claude', { platform: 'any', task: 'code' });
  const xp = g.state().xp;
  g.rerouted('GPT', { first: true, from: 'Claude' });
  const afterFirst = g.state().xp;
  assert.ok(afterFirst > xp);
  for (let i = 0; i < 10; i++) g.rerouted(i % 2 ? 'GPT' : 'Claude', { first: false, from: i % 2 ? 'Claude' : 'GPT' });
  assert.equal(g.state().xp, afterFirst);
});

test('a completed loop pays a small bonus', () => {
  const g = G.createGame(memStore());
  g.addLap();
  assert.equal(g.state().laps, 1);
  assert.equal(g.state().xp, 5);
  assert.equal(g.state().crumbs, 3);
});

test('the session recap counts only this session', () => {
  const g = G.createGame(memStore({ prog: { econ: 2, xp: 50, crumbs: 30, badges: ['zot'], laps: 2 } }));
  g.startSession(1000);
  g.routed('Claude', { platform: 'any', task: 'code' });
  g.rerouted('GPT', { first: true, from: 'Claude' });
  g.routed('Gemini', { platform: 'any', task: 'fact' });
  g.ratedGood();
  g.addLap();
  g.buy('bow');
  const s = g.sessionSummary(1000 + 95000);
  assert.equal(s.ms, 95000);
  assert.equal(s.routes, 2);
  assert.equal(s.reroutes, 1);
  assert.equal(s.goods, 1);
  assert.equal(s.laps, 1);
  assert.deepEqual(s.belly, { Claude: 0, GPT: 1, Gemini: 1 });
  assert.equal(s.levelFrom, 'Pup');
  assert.equal(s.levelTo, g.levelInfo().name);
  assert.equal(s.xp, g.state().xp - 50);
  assert.equal(s.spent, 10);
  assert.equal(s.earned, g.state().crumbs - 30 + 10);
  assert.ok(!s.badges.includes('Zot!'));
  assert.ok(s.badges.includes('First trail'));
});

// Playtest 3: the recap reset on every reload and every time the popup closed.
test('the session survives a reload or a closed popup', () => {
  const store = memStore(), t = Date.now();
  const g1 = G.createGame(store);
  g1.startSession(t);
  g1.routed('Claude', { platform: 'any', task: 'code' });
  g1.routed('GPT', { platform: 'any', task: 'fact' });
  const g2 = G.createGame(store);
  assert.equal(g2.resumeSession(t + 60000), true);
  const s = g2.sessionSummary(t + 60000);
  assert.equal(s.routes, 2);
  assert.equal(s.ms, 60000);
});

test('a session left alone for 30 minutes ends, and so does going back to the title', () => {
  const store = memStore(), t = Date.now();
  const g1 = G.createGame(store);
  g1.startSession(t);
  g1.routed('Claude', { platform: 'any', task: 'code' });
  const late = G.createGame(store);
  assert.equal(late.resumeSession(Date.now() + 31 * 60000), false);
  assert.equal(late.sessionSummary().routes, 0);
  const g3 = G.createGame(store);
  g3.startSession(t);
  g3.routed('Claude', { platform: 'any', task: 'code' });
  g3.endSession();
  const g4 = G.createGame(store);
  assert.equal(g4.resumeSession(Date.now()), false);
  assert.equal(g4.sessionSummary().routes, 0);
});

test('the reroute badge has its own name, not the paid Second opinion button\'s', () => {
  assert.equal(G.BADGES.find(b => b.id === 'reroute').n, 'Changed my mind');
});

// Playtest 3: Lv4 by route 9 and enough crumbs for the whole shop by route 8, so crumbs stopped mattering.
// The thresholds doubled, so saves from before the change double their XP once and keep their level.
test('saves from before the new thresholds keep their level, and are migrated only once', () => {
  const s = memStore({ prog: { xp: 300, crumbs: 40 } });
  const g = G.createGame(s);
  assert.equal(g.levelInfo().name, 'Trailblazer');
  assert.equal(g.state().xp, 600);
  assert.equal(g.state().crumbs, 40);
  g.opened();
  assert.equal(G.createGame(s).state().xp, g.state().xp, 'an already migrated save is not doubled again');
  assert.equal(G.createGame(memStore()).state().xp, 0);
});

test('levels are at 120 / 320 / 600 XP', () => {
  assert.deepEqual(G.LEVELS.map(l => l.xp), [0, 120, 320, 600]);
});

test('the economy lasts: a player who decides every loop reaches Lv4 around route 17 and the full shop around route 28', () => {
  const g = G.createGame(memStore()), fams = ['Claude', 'GPT', 'Gemini'], total = G.SHOP.reduce((a, s) => a + s.cost, 0);
  let lv4 = 0, all = 0;
  for (let i = 1; i <= 60 && !(lv4 && all); i++) {
    g.routed(fams[i % 3], { platform: i % 4 ? 'any' : 'claude', task: i % 5 ? 'chat' : 'code' }); g.ratedGood(); g.opened(); g.addLap();
    if (!lv4 && g.levelInfo().index === 3) lv4 = i;
    if (!all && g.state().crumbs >= total) all = i;
  }
  assert.ok(lv4 >= 14 && lv4 <= 22, 'Lv4 at route ' + lv4);
  assert.ok(all >= 24 && all <= 32, 'whole shop affordable at route ' + all + ' (total ' + total + ')');
});

test('the shop sells scenes and a top-tier outfit, unlocked by level', () => {
  const ids = G.SHOP.map(s => s.id);
  for (const id of ['night', 'desert', 'campus', 'grad']) assert.ok(ids.includes(id), id);
  assert.equal(G.SHOP.find(s => s.id === 'grad').lvl, 4);
  const lowLevel = G.createGame(memStore({ prog: { crumbs: 500 } }));
  assert.equal(lowLevel.canBuy('campus'), false);
});

test('one scene at a time, and the party hat and graduation cap share the head', () => {
  const g = G.createGame(memStore({ prog: { xp: 600, crumbs: 1000 } }));
  g.buy('night'); g.buy('desert');
  assert.equal(g.wearing('desert'), true);
  assert.equal(g.wearing('night'), false);
  assert.equal(g.toggleWear('night'), true);
  assert.equal(g.wearing('desert'), false);
  g.buy('hat'); g.buy('grad');
  assert.equal(g.wearing('grad'), true);
  assert.equal(g.wearing('hat'), false);
  g.buy('bow');
  assert.equal(g.wearing('bow') && g.wearing('grad') && g.wearing('night'), true, 'other slots are untouched');
});

// Beta content: 15 quests (4 new) and 10 badges (3 new).
test('the quest pool has 15 quests, including the four Beta quests, and every one is in the rotation', () => {
  assert.equal(Object.keys(G.QUESTS).length, 15);
  for (const id of ['pt3', 'np1', 'hd1', 'sg1']) assert.ok(G.QUESTS[id], id);
  assert.deepEqual(Object.keys(G.QUESTS).sort(), Object.keys(G.QUESTS).sort().filter(id => id === 'r3' || G.QORDER.includes(id)));
});

const withQuests = (...ids) => G.createGame(memStore({ prog: { econ: 2, quests: ids.map(id => ({ id, n: 0 })) } }));

test('petting Mandu three times finishes "Pet Mandu 3 times"', () => {
  const g = withQuests('pt3', 'rr1', 'p1');
  g.petted(); g.petted();
  assert.equal(g.state().qdone, 0);
  g.petted();
  assert.equal(g.state().qdone, 1);
});

test('letting Mandu nap finishes "Let Mandu nap"', () => {
  const g = withQuests('np1', 'rr1', 'p1');
  g.napped();
  assert.equal(g.state().qdone, 1);
});

test('only a hard prompt counts for "Route a hard prompt"', () => {
  const g = withQuests('hd1', 'rr1', 'p1');
  g.routed('Claude', { platform: 'any', task: 'code', hard: false });
  assert.equal(g.state().quests.find(q => q.id === 'hd1').n, 0);
  g.routed('Claude', { platform: 'any', task: 'code', hard: true });
  assert.equal(g.state().quests.some(q => q.id === 'hd1'), false);
});

test('sending a suggested prompt finishes "Send a suggestion" and earns Took the tip', () => {
  const g = withQuests('sg1', 'rr1', 'p1');
  g.sentSuggestion();
  assert.equal(g.state().qdone, 1);
  assert.ok(g.state().badges.includes('tip'));
});

test('ten completed loops earn the Regular badge', () => {
  const g = G.createGame(memStore());
  for (let i = 0; i < 9; i++) g.addLap();
  assert.ok(!g.state().badges.includes('regular'));
  g.addLap();
  assert.ok(g.state().badges.includes('regular'));
});

test('reaching Lv4 earns Top of the hill', () => {
  const g = G.createGame(memStore({ prog: { econ: 2, xp: 595 } }));
  assert.ok(!g.state().badges.includes('top'));
  g.ratedGood();
  assert.equal(g.levelInfo().name, 'Trailblazer');
  assert.ok(g.state().badges.includes('top'));
});

test('there are 10 badges, each with a name', () => {
  assert.equal(G.BADGES.length, 10);
  for (const id of ['tip', 'regular', 'top']) assert.ok(G.BADGES.find(b => b.id === id).n, id);
});

test('reset wipes progress and emits change', () => {
  const g = G.createGame(memStore({ prog: { xp: 200, crumbs: 99 } }));
  let changes = 0; g.on('change', () => changes++);
  g.reset();
  assert.equal(g.state().xp, 0);
  assert.equal(changes, 1);
});

// Tests for site/smart.js (status, rungs, session planning).   Run:  node --test tests/
// smart.js is a plain browser script (no exports), so it is loaded into a vm context here.
import test from "node:test";
import assert from "node:assert/strict";
import vm from "node:vm";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const src = readFileSync(fileURLToPath(new URL("../site/smart.js", import.meta.url)), "utf8");
const { skillStates, planSkills, setRungs, rungOf, studiedProgress, easySkills, START_RUNG, DAY } = vm.runInNewContext(
    src + "\n({ skillStates, planSkills, setRungs, rungOf, studiedProgress, easySkills, START_RUNG, DAY })", { console });

const T0 = Date.parse("2026-11-01T10:00:00Z");
// one answer; defaults: a right Part A answer in 20 seconds
const ans = (o = {}) => ({ gen: "g1", variant: "v", difficulty: 1, harder: false, correct: true, second_try: null,
    seconds: 20, at: new Date(T0).toISOString(), ...o });
const at = (days, minutes = 0) => new Date(T0 + days * DAY + minutes * 60e3).toISOString();
const state = (attempts, now) => skillStates(attempts, now).get("g1");

const miss = (o) => ans({ correct: false, ...o });
const right = (d, o) => ans({ at: at(d), ...o });         // difficulty 1 = aligned (default rungs 1, 1, 2, 2)
setRungs([{ key: "e", rungs: [0, 1, 1, 1] }]);              // a skill with an easier step

test("a new skill starts at easier; right -> one rung above the question, wrong -> one down", () => {
    assert.equal(START_RUNG, 0);
    const level = (list) => skillStates(list, T0).get("e").level;
    const e = (d, o) => right(d, { gen: "e", ...o });
    assert.equal(level([e(0)]), 1);
    assert.equal(level([e(0), e(1, { difficulty: 2 })]), 2);
    assert.equal(level([e(0), e(1, { difficulty: 2 }), e(2)]), 2);           // an easy one never lowers it
    assert.equal(level([e(0), e(1, { difficulty: 2 }), e(2, { difficulty: 2, correct: false })]), 0);
    assert.equal(level([e(0, { correct: false })]), 0);
});

test("solid: 2 clean right answers in a row at aligned or harder, and time changes nothing", () => {
    assert.equal(state([right(0)], T0).status, "getting there");
    assert.equal(state([right(0), right(1)], T0 + DAY).status, "solid");
    assert.equal(state([right(0), right(1)], T0 + 300 * DAY).status, "solid");
    assert.equal(state([right(0), miss({ at: at(1) }), right(2)], T0 + 2 * DAY).status, "getting there");
});

test("easier questions, hints and quick guesses neither count for solid nor break the row", () => {
    for (const o of [{ hinted: true }, { seconds: 2 }]) {
        assert.equal(state([right(0), right(1, o)], T0).status, "getting there");
        assert.equal(state([right(0), right(1, o), right(2)], T0).status, "solid");
    }
    const e = (d, difficulty) => right(d, { gen: "e", difficulty });
    const status = (list) => skillStates(list, T0).get("e").status;
    assert.equal(status([e(0, 1), e(1, 1), e(2, 1)]), "getting there");
    assert.equal(status([e(0, 2), e(1, 1), e(2, 2)]), "solid");
});

test("a miss on a solid skill: needs work, then one clean right answer makes it solid again", () => {
    const list = [right(0), right(1), miss({ at: at(2) })];
    assert.equal(state(list, T0).status, "needs work");
    assert.equal(state([...list, right(3)], T0).status, "solid");
    assert.equal(state([...list, miss({ at: at(3) }), right(4)], T0).status, "getting there");
});

test("a skip or a right second try is a miss; a hint does not settle a missed skill", () => {
    assert.equal(state([miss({ chosen: -1 })], T0).status, "needs work");
    assert.equal(state([miss({ second_try: true })], T0).status, "needs work");
    assert.equal(state([miss(), right(1, { hinted: true })], T0).status, "needs work");
    assert.equal(state([miss(), right(1)], T0).status, "getting there");
});

test("rest: getting there 7 days, solid 30, then 60 after a check", () => {
    const due = (list, d) => state(list, T0 + d * DAY).due;
    assert.deepEqual([due([right(0)], 6), due([right(0)], 7)], [false, true]);
    assert.deepEqual([due([right(-1), right(0)], 29), due([right(-1), right(0)], 30)], [false, true]);
    const checked = [right(-31), right(-30), right(0)];
    assert.deepEqual([due(checked, 59), due(checked, 60)], [false, true]);
});

test("stickers: everSolid stays after a miss, turned needs a miss first", () => {
    const s = state([right(0), right(1), miss({ at: at(2) })], T0);
    assert.equal(s.everSolid, true);
    assert.equal(state([right(0), right(1)], T0).turned, undefined);
    assert.equal(state([miss(), right(1), right(2)], T0).turned, true);
});

test("warm-up answers never change the state", () => {
    const states = skillStates([ans({ variant: "warmup:x", correct: false })], T0);
    assert.equal(states.size, 0);
});

test("answers are replayed in time order, whatever the row order", () => {
    const early = miss({ at: at(0) }), late = ans({ difficulty: 2, at: at(0, 5) });
    const a = state([early, late], T0 + 10 * 60e3), b = state([late, early], T0 + 10 * 60e3);
    assert.deepEqual(a, b);
});

test("rungOf: per-variant rating wins over the per-step rating over the default", () => {
    setRungs([{ key: "a", rungs: [0, 1, 2, 2], vr: { odd: [2, 2] } }, { key: "b" }]);
    assert.equal(rungOf("a", 1, false, "plain"), 0);
    assert.equal(rungOf("a", 3, true, "plain"), 2);
    assert.equal(rungOf("a", 1, false, "odd"), 2);
    assert.equal(rungOf("b", 2, false, "x"), 1);             // default rungs [1, 1, 2, 2]
});

// ---------------------------------------------------------------- planSkills
const gens = Array.from({ length: 40 }, (_, i) => ({ key: `s${i}`, topics: [`t${i % 4}`] }));
const missedOnce = (g, d = 0) => miss({ gen: g.key, at: at(d) });
const solidSince = (g, d = 0) => [ans({ gen: g.key, at: at(d - 1) }), ans({ gen: g.key, at: at(d) })];
const times = (f) => { for (let i = 0; i < 200; i++) f(); };
const unique = (plan) => assert.equal(new Set(plan).size, plan.length, "a skill twice");

test("planSkills: never tried skills fill the batch, with at most 2 missed ones, never two together", () => {
    const states = skillStates([...gens.slice(0, 8).map((g) => missedOnce(g)), ...gens.slice(8, 20).flatMap((g) => solidSince(g))], T0 + 90 * DAY);
    times(() => {
        const plan = planSkills(gens, states, 10, [], new Set(), T0 + 90 * DAY);
        assert.equal(plan.length, 10);
        unique(plan);
        assert.equal(plan.filter((g) => !states.has(g.key)).length, 8);
        const m = plan.map((g) => !!states.get(g.key)?.missed);
        assert.equal(m.filter(Boolean).length, 2);
        assert.equal(m[0], false);
        for (let k = 1; k < m.length; k++) assert.ok(!(m[k] && m[k - 1]), "two missed skills in a row");
    });
});

test("planSkills: when never tried ones run out: missed, getting there, rested solid, in this order", () => {
    const now = T0 + 40 * DAY, few = gens.slice(0, 12);
    const states = skillStates([
        ...few.slice(1, 5).map((g) => missedOnce(g)),                                    // 4 missed
        ...few.slice(5, 7).map((g) => ans({ gen: g.key, at: at(20) })),                  // 2 getting there, rested
        ans({ gen: "s7", at: at(38) }),                                                  // getting there, too soon
        ...few.slice(8, 10).flatMap((g) => solidSince(g, 0)),                            // 2 solid, rested
        ...few.slice(10, 12).flatMap((g) => solidSince(g, 30)),                          // 2 solid, resting
    ], now);
    const keys = (n) => [...planSkills(few, states, n, [], new Set(), now)].map((g) => +g.key.slice(1)).sort((a, b) => a - b);
    times(() => {
        assert.deepEqual(keys(5), [0, 1, 2, 3, 4]);
        assert.deepEqual(keys(7), [0, 1, 2, 3, 4, 5, 6]);
        assert.deepEqual(keys(9), [0, 1, 2, 3, 4, 5, 6, 8, 9]);
    });
});

test("planSkills: right on an easier question -> an aligned one in the next session, 3 places in 10", () => {
    const easy = gens.slice(0, 6);
    setRungs(easy.map((g) => ({ key: g.key, rungs: [0, 1, 1, 1] })));
    const states = skillStates(easy.map((g) => ans({ gen: g.key, at: at(0) })), T0 + DAY);
    assert.ok(easy.every((g) => states.get(g.key).stepUp && states.get(g.key).level === 1));
    const ups = (minutes) => planSkills(gens, states, 10, [], new Set(), T0 + minutes * 60e3).filter((g) => states.has(g.key)).length;
    times(() => { assert.equal(ups(24 * 60), 3); assert.equal(ups(5), 0); });
    // after the aligned one it is an ordinary getting there skill again
    const s = skillStates([ans({ gen: "s0", at: at(0) }), ans({ gen: "s0", difficulty: 2, at: at(1) })], T0 + DAY).get("s0");
    assert.equal(s.stepUp, false);
    setRungs(easy.map((g) => ({ key: g.key })));
});

test("planSkills: a skill of this session never comes again; one missed minutes ago waits", () => {
    const states = skillStates([missedOnce(gens[0])], T0 + 60e3);
    const avoid = new Set(gens.slice(1, 20).map((g) => g.key));
    times(() => {
        const plan = planSkills(gens, states, 10, [], avoid, T0 + 60e3);
        assert.ok(plan.every((g) => !avoid.has(g.key) && g !== gens[0]));
    });
});

test("planSkills: more questions than skills still gives n, never the same twice in a row", () => {
    const plan = planSkills(gens.slice(0, 3), new Map(), 10);
    assert.equal(plan.length, 10);
    for (let k = 1; k < plan.length; k++) assert.notEqual(plan[k], plan[k - 1]);
});

test("planSkills: studied skills come first, at most 3; the others wait", () => {
    for (const count of [1, 2, 3, 5]) times(() => {
        const owed = gens.slice(20, 20 + count), plan = planSkills(gens, new Map(), 10, owed);
        assert.equal(plan.length, 10);
        assert.deepEqual([...plan.slice(0, Math.min(3, count))], owed.slice(0, 3));
        assert.ok(owed.slice(3).every((g) => !plan.includes(g)));
    });
});

test("studied skills: settled after clean right answers on two different days", () => {
    const since = at(0), day = (d, o) => ans({ at: at(d), ...o });
    const done = (list) => studiedProgress(list, "g1", since, T0 + 9 * DAY).done;
    assert.equal(done([day(1), ans({ at: at(1, 5) })]), false);            // twice on one day
    assert.equal(done([day(1), day(2, { hinted: true })]), false);         // a hint does not count
    assert.equal(done([day(-2), day(1)]), false);                          // before it was studied
    assert.equal(done([day(1), day(2, { correct: false }), day(3)]), true);
    assert.equal(studiedProgress([day(1)], "g1", since, T0 + DAY).today, true);
});

test("easySkills: only skills answered right and not missed since; the opener is a rested solid one", () => {
    const now = T0 + 40 * DAY;
    const states = skillStates([
        missedOnce(gens[0]), ...solidSince(gens[1], 0), ...solidSince(gens[2], 30),
        ans({ gen: "s3", at: at(20) }), ans({ gen: "s4", at: at(38) }),
    ], now);
    const keys = (avoid, opener) => [...easySkills(gens, states, new Set(avoid), opener)].map((g) => g.key);
    assert.deepEqual(keys([], true), ["s1"]);
    assert.deepEqual(keys(["s1"], true), ["s3"]);
    assert.deepEqual(keys(["s1", "s3"], true), []);              // no opener rather than a repeat
    assert.deepEqual(keys([], false), ["s3"]);                    // after a miss: getting there first
    assert.deepEqual(keys(["s3"], false), ["s1"]);
    assert.deepEqual(keys(["s1", "s3"], false), ["s2", "s4"]);    // always one, if there is any
});

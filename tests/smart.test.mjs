// Tests for site/smart.js (status, rungs, picking the next question).   Run:  node --test tests/
// smart.js is a plain browser script (no exports), so it is loaded into a vm context here.
import test from "node:test";
import assert from "node:assert/strict";
import vm from "node:vm";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const src = readFileSync(fileURLToPath(new URL("../site/smart.js", import.meta.url)), "utf8");
const { skillStates, nextPick, planSession, setRungs, rungOf, studiedProgress, DAY } = vm.runInNewContext(
    src + "\n({ skillStates, nextPick, planSession, setRungs, rungOf, studiedProgress, DAY })", { console });

const T0 = Date.parse("2026-11-01T10:00:00Z");
// one answer; defaults: a right Part A answer in 20 seconds
const ans = (o = {}) => ({ gen: "g1", variant: "v", difficulty: 1, harder: false, correct: true, second_try: null,
    seconds: 20, at: new Date(T0).toISOString(), ...o });
const at = (days, minutes = 0) => new Date(T0 + days * DAY + minutes * 60e3).toISOString();
const state = (attempts, now) => skillStates(attempts, now).get("g1");

const miss = (o) => ans({ correct: false, ...o });
const right = (d, o) => ans({ at: at(d), ...o });         // difficulty 1 = aligned (default rungs 1, 1, 2, 2)
setRungs([{ key: "e", rungs: [0, 1, 1, 1] }]);              // a skill with an easier step

test("the rung of the next question: easier -> aligned until solid; harder only when solid; a miss -> one down", () => {
    setRungs([{ key: "h", rungs: [0, 1, 2, 2] }]);
    const level = (gen, ...list) => skillStates(list.map(([difficulty, correct], i) => ans({ gen, difficulty, correct, at: at(i) }))).get(gen).level;
    for (const g of ["h", "e"]) {                              // e: a Grade 5-6 skill, nothing harder
        assert.equal(level(g, [1, true]), 1);
        assert.equal(level(g, [1, false]), 0);
        assert.equal(level(g, [1, true], [2, true]), 1);
        assert.equal(level(g, [1, true], [2, false]), 0);      // back to easier
        assert.equal(level(g, [2, true], [2, true]), g === "h" ? 2 : 1);
    }
    assert.equal(level("h", [2, true], [3, false]), 1);
});

test("solid: 2 clean right answers in a row at aligned or harder, and time changes nothing", () => {
    assert.equal(state([right(0)], T0).status, "getting there");
    assert.equal(state([right(0), right(1)], T0 + DAY).status, "solid");
    assert.equal(state([right(0), right(1)], T0 + 300 * DAY).status, "solid");
    assert.equal(state([right(0), miss({ at: at(1) }), right(2)], T0 + 2 * DAY).status, "getting there");
});

test("solid: also 3 right at aligned in all; a miss on a harder question costs nothing", () => {
    const st = (...list) => skillStates(list.map(([difficulty, correct], i) => ans({ gen: "h", difficulty, correct, at: at(i) }))).get("h").status;
    const A = [2, true], a = [2, false], H = [3, false];
    assert.equal(st(A, a, A, a, A), "solid");
    assert.equal(st(A, a, A, a), "needs work");
    assert.equal(st(A, a, A, a, A, a, a), "needs work");       // still ends with a miss at aligned
    assert.equal(st(A, a, A, a, A, a, a, A), "solid");
    assert.equal(st(A, H, A), "solid");
    assert.equal(st(A, A, H), "solid");
    assert.equal(st(A, H), "needs work");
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
    assert.equal(state([...list, miss({ at: at(3) }), right(4)], T0).status, "solid");      // 3 in all
});

test("a skip or a right second try is a miss; a hint does not settle a missed skill", () => {
    assert.equal(state([miss({ chosen: -1 })], T0).status, "needs work");
    assert.equal(state([miss({ second_try: true })], T0).status, "needs work");
    assert.equal(state([miss(), right(1, { hinted: true })], T0).status, "needs work");
    assert.equal(state([miss(), right(1)], T0).status, "getting there");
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

// ---------------------------------------------------------------- nextPick
// s0-s29 have easier, aligned and harder questions; f0-f29 (Grade 5-6) no harder ones
const mk = (p, rungs) => Array.from({ length: 30 }, (_, i) => ({ key: `${p}${i}`, topics: [`t${i % 4}`], rungs }));
const G34 = mk("s", [0, 1, 2, 2]), G56 = mk("f", [0, 1, 1, 1]), gens = [...G34, ...G56];
setRungs(gens);
const NOW = T0 + 100 * DAY;
const a2 = (g, d, o) => ans({ gen: g.key, difficulty: 2, at: at(d), ...o });       // an aligned answer
const solid = (g, d = 0) => [a2(g, d - 1), a2(g, d)];
const easyRight = (g, d = 0) => ans({ gen: g.key, at: at(d) });
const times = (f, n = 100) => { for (let i = 0; i < n; i++) f(); };
/** Play n questions; right(pick, i) says whether the child gets it. */
function play(list, states, n, isRight = () => true, studied = [], once = false) {
    const log = [];
    for (let i = 0; i < n; i++) {
        const p = nextPick(list, states, log, studied, once, NOW);
        if (!p) break;
        const ok = isRight(p, i);
        log.push({ gen: p.g.key, rung: p.rung, from: p.from, opener: p.opener, clean: ok, missed: !ok, g: p.g });
    }
    return log;
}
const mix = (log) => [0, 1, 2].map((r) => log.filter((x) => x.rung === r).length);

test("nothing new left: 1 easier, 4 aligned, 1 harder in every 6", () => {
    const states = skillStates([...G34.slice(0, 15).flatMap((g) => solid(g)), ...G34.slice(15).map((g) => easyRight(g)), ...G56.map((g) => easyRight(g))]);
    times(() => {
        const log = play(gens, states, 18);
        for (let k = 0; k < 18; k += 6) assert.deepEqual(mix(log.slice(k, k + 6)), [1, 4, 1]);
        assert.equal(new Set(log.map((x) => x.gen)).size, 18);
        assert.ok(log.filter((x) => x.rung === 1).every((x) => !states.get(x.gen).solid), "aligned places are for skills being built");
    });
});

test("new skills: 2 easier, 3 aligned, 1 harder; easier first, the aligned one a few questions later; mostly new", () => {
    const states = skillStates([...G34.slice(0, 15).flatMap((g) => solid(g)), ...G34.slice(15).map((g) => easyRight(g))]);
    times(() => {
        const log = play(gens, states, 18);
        assert.deepEqual([...mix(log)], [6, 9, 3]);
        assert.ok(log.filter((x) => !states.has(x.gen)).length >= 11);
        assert.equal(log[0].from, "new");
        log.forEach((x, i) => {
            if (x.rung === 0 && i) assert.notEqual(log[i - 1].rung, 0, "two easier ones together");
            if (x.from !== "follow") return;
            const j = log.findIndex((y) => y.gen === x.gen);
            assert.ok(log[j].rung === 0 && i - j >= 3);
        });
    });
});

test("Grade 5-6 skills are never asked at harder, and neither is a skill that is not solid", () => {
    const states = skillStates([...G56.flatMap((g) => solid(g)), ...G34.map((g) => easyRight(g))]);
    times(() => assert.equal(mix(play(gens, states, 24))[2], 0));
});

test("after a miss: an easier question of a known skill, again after another miss, and no harder one right after", () => {
    const states = skillStates([...G34.slice(0, 20).flatMap((g) => solid(g)), ...G34.slice(20).map((g) => a2(g, 0, { correct: false }))]);
    times(() => {
        const log = play(gens, states, 24, () => Math.random() < 0.6);
        log.forEach((x, i) => {
            if (i && log[i - 1].missed) assert.ok(x.rung === 0 && x.from === "known" && !states.get(x.gen).missed);
            if (x.rung === 2) assert.ok(!log.slice(Math.max(0, i - 2), i).some((y) => y.missed));
        });
        const missedNew = new Set(log.filter((x) => x.missed && x.from === "new").map((x) => x.gen));
        assert.ok(!log.some((x) => x.from === "follow" && missedNew.has(x.gen)));       // not the aligned one after a miss
    });
});

test("aligned places: missed first, then only easier ones right, then one right answer short of solid", () => {
    const [m, e, r] = [G34.slice(0, 1), G34.slice(1, 3), G34.slice(3, 9)];
    const states = skillStates([...m.flatMap((g) => [a2(g, 0), ans({ gen: g.key, difficulty: 3, correct: false, at: at(1) })]),
        ...e.map((g) => easyRight(g, 5)), ...r.map((g) => a2(g, 0))]);
    const log = play(G34.slice(0, 9), states, 9).filter((x) => x.from === "building").map((x) => x.gen);
    assert.equal(log[0], "s0");
    const at1 = log.findIndex((k) => +k.slice(1) >= 3);
    assert.ok(log.slice(0, at1).every((k) => +k.slice(1) < 3));
});

test("solid skills wait while there is anything new or being built; harder: often repeated ones last", () => {
    const states = skillStates([...G34.flatMap((g) => solid(g, 50)), a2(G34[0], 51), a2(G34[0], 52), a2(G34[0], 53)]);
    times(() => {
        const log = play([...G34.slice(0, 8), ...G56], states, 18);
        assert.ok(log.filter((x) => x.from === "solid").every((x) => x.rung === 2 && x.gen !== "s0"));
    });
});

test("studied skills come right after the first question, at aligned at most, 3 per session", () => {
    const states = skillStates(G34.slice(0, 5).flatMap((g) => solid(g)));
    times(() => {
        const log = play(gens, states, 10, () => true, G34.slice(0, 5));
        assert.deepEqual(log.map((x) => x.from === "studied").indexOf(true), 1);
        assert.equal(log.filter((x) => x.from === "studied").length, 3);
        assert.ok(log.filter((x) => x.from === "studied").every((x) => x.rung <= 1));
    });
});

test("a skill answered minutes ago waits; when every skill was asked there is nothing left", () => {
    const states = skillStates([ans({ gen: "s0", correct: false, at: new Date(NOW - 60e3).toISOString() })]);
    times(() => assert.ok(!play(gens, states, 20).some((x) => x.gen === "s0")));
    const few = G34.slice(0, 3);
    assert.equal(play(few, new Map(), 20).length, 6);          // each: easier, then aligned
});

test("planSession: n questions; for a paper exam no skill twice as long as there are skills", () => {
    assert.equal(planSession(gens, new Map(), 20).length, 20);
    const exam = planSession(gens, new Map(), 40, true);
    assert.equal(new Set(exam.map((p) => p.g.key)).size, 40);
    assert.equal(planSession(gens.slice(0, 3), new Map(), 10, true).length, 10);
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


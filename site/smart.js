// Personal practice logic, shared by the practice page, the exam page ("For Deniz") and the parent page.
"use strict";

// Every child has their own state per skill (generator), replayed from their answers in time order (parent, 2026-12-25).
//
// STATUS of a skill (the last answers decide; there is no score and nothing fades with time):
//   not tried yet
//   needs work     the last answer was wrong or skipped, and no clean right answer since
//   getting there  answered right, but not yet SOLID_RUN times in a row
//   solid          SOLID_RUN clean right answers in a row at aligned or harder, or SOLID_TOTAL in all. A miss ends
//                  it, but one clean right answer (aligned or harder) brings it back. A miss on a HARDER question
//                  never ends it and never breaks the row: harder is extra, aligned is what counts.
// CLEAN = right on the first try, no hint, not a quick guess. A clean right answer on an easier question, a hint or
// a guess neither counts for the row nor breaks it.
// RUNG (which questions): how hard a question is compared with the ORIGINAL contest question it comes from:
// easier / aligned / harder (generator META["rungs"] rates our four steps, see kangaroo/registry.py).
// `s.level` is the rung of the skill's next question: a skill starts at EASIER; clean right there -> ALIGNED until it
// is solid; a miss at aligned -> back to easier. Only solid skills are asked at HARDER, and Grade 5-6 ones never are
// (they have no harder questions).
// THE NEXT QUESTION (nextPick) is chosen after every answer (parent, 2026-12-25). Mostly aligned:
//   1 easier, 4 aligned, 1 harder. While there are never tried skills: 2 easier, 3 aligned, 1 harder, because each
//   new skill starts with an easier question, and its aligned one follows a few questions later.
//   Easier: a never tried skill; when there are none, one that fell back to easier, else a known one.
//   Aligned: the new skills of this session, then skills being built: missed, only easier ones right, one right
//   answer short of solid; the longest unseen first.
//   Harder: a solid skill, the longest unseen first; each right answer since it became solid makes it rarer.
//   After every miss: an easier question of a skill the child knows, so they never struggle twice in a row.
//   Skills studied with the parent come right after the first question (studiedProgress).
const DAY = 864e5;
const SOLID_RUN = 2, SOLID_TOTAL = 3;                   // clean right answers at aligned or harder: in a row, or in all
const RUNG_NAMES = ["Easier", "Aligned", "Harder"], START_RUNG = 0, ALIGNED = 1, TOP_RUNG = 2;
const DEFAULT_RUNGS = [1, 1, 2, 2];
// the rungs of each skill's four steps (from bank/index.json); set once the index is loaded
const RUNGS = new Map();
const VRUNGS = new Map();                     // skill -> { variant: [rung with normal numbers, rung with harder numbers] }
const setRungs = (gens) => gens.forEach((g) => { RUNGS.set(g.key, g.rungs || DEFAULT_RUNGS); VRUNGS.set(g.key, g.vr || {}); });
/** Step of a question: 0 = Part A style (difficulty 1) ... 2 = difficulty 3, 3 = difficulty 3 with harder numbers. */
const stepOf = (difficulty, harder) => (difficulty >= 3 ? (harder ? 3 : 2) : Math.max(0, difficulty - 1));
const rungOf = (gen, difficulty, harder, variant) =>
    VRUNGS.get(gen)?.[variant]?.[harder ? 1 : 0] ?? (RUNGS.get(gen) || DEFAULT_RUNGS)[stepOf(difficulty, harder)];

const hasRung = (gen, rung) => (RUNGS.get(gen) || DEFAULT_RUNGS).includes(rung)
    || Object.values(VRUNGS.get(gen) || {}).some((r) => r.includes(rung));

// A right answer faster than this (seconds, by Part A/B/C) is probably a guess.
const MIN_SECONDS = { 1: 4, 2: 6, 3: 8 };
const isGuess = (difficulty, seconds) => seconds != null && seconds < (MIN_SECONDS[difficulty] ?? 4);
/** A right first try that shows the child knows it: no hint, not a quick guess. */
const isClean = (a) => a.correct && !a.hinted && !isGuess(a.difficulty, a.seconds);

function skillStates(attempts) {
    const states = new Map();
    // Replay in time order. Row order is not enough: answers saved while offline are uploaded later.
    const inTime = [...attempts].sort((a, b) => new Date(a.at) - new Date(b.at));
    for (const a of inTime) {
        if (a.variant?.startsWith("warmup:")) continue;   // warm-ups never change the plan
        const s = states.get(a.gen) || { level: START_RUNG, last: 0, tries: 0, rights: 0, wrongs: 0,
            missed: false, run: 0, aligned: 0, solid: false, checks: 0 };
        const rung = rungOf(a.gen, a.difficulty, a.harder, a.variant);
        s.tries++;
        s.last = new Date(a.at).getTime();
        if (a.correct) {
            if (isClean(a)) {                                 // a hint or a guess does not settle a missed skill
                s.rights++;
                s.missed = false;
                s.level = ALIGNED;
                if (s.solid) s.checks++;
                if (rung >= ALIGNED) { s.run++; s.aligned++; if (s.run >= SOLID_RUN || s.aligned >= SOLID_TOTAL) s.solid = true; }
            }
        } else if (rung === TOP_RUNG) {
            s.wrongs++;
            if (!s.solid) { s.missed = true; s.level = ALIGNED; }
        } else {
            s.run = s.solid ? SOLID_RUN - 1 : 0;              // a slip on a solid skill: one right answer mends it
            s.solid = false; s.checks = 0;
            s.wrongs++;
            s.missed = true;
            s.level = Math.max(0, rung - 1);
        }
        // history for the stickers, never taken back: everSolid = was solid once (or 3 clean right answers, so nothing
        // earned under the rules before 2026-12-25 is lost); turned = that, after a miss
        if (s.solid || s.rights >= 3) { s.everSolid = true; if (s.wrongs) s.turned = true; }
        states.set(a.gen, s);
    }
    for (const [key, s] of states) {
        if (s.solid) s.level = hasRung(key, TOP_RUNG) ? TOP_RUNG : ALIGNED;
        s.status = s.missed ? "needs work" : s.solid ? "solid" : "getting there";
    }
    return states;
}

const shuffle = (xs) => { for (let i = xs.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [xs[i], xs[j]] = [xs[j], xs[i]]; } return xs; };
// Never tried skills added to the pool recently come up to twice as often as older ones, fading to normal over
// NEW_IN_POOL_DAYS days (g.added = when the generator was added, from bank/index.json).
const NEW_IN_POOL_DAYS = 21, NEW_BOOST = 2;
const poolBoost = (g, now = Date.now()) => g.added ? 1 + (NEW_BOOST - 1) * Math.max(0, 1 - (now - g.added) / (NEW_IN_POOL_DAYS * DAY)) : 1;

// "Studied together" (parent page): the skill comes first in the child's sessions until it was answered right
// (clean: first try, no hint, no guess) on STUDIED_DAYS different days. days: how many so far; today: one is today.
const STUDIED_DAYS = 2;
function studiedProgress(attempts, gen, since, now = Date.now()) {
    const dayOf = (t) => new Date(t).toDateString();
    const days = new Set(attempts.filter((a) => a.gen === gen && !a.variant?.startsWith("warmup:") && isClean(a)
        && new Date(a.at) > new Date(since)).map((a) => dayOf(a.at)));
    return { days: days.size, today: days.has(dayOf(now)), done: days.size >= STUDIED_DAYS };
}

/** One item, with chance proportional to its weight. */
function weightedPick(items, weight) {
    let r = Math.random() * items.reduce((sum, x) => sum + weight(x), 0);
    return items.find((x) => (r -= weight(x)) <= 0) ?? items.at(-1);
}

const ROUND = 6;                   // 1 easier, 4 aligned, 1 harder
const FOLLOW_GAP = 2;              // questions between a new skill's easier question and its aligned one
const RECENT_MINUTES = 30;         // a skill answered in the session just before waits
const EASY_REST_DAYS = 7, HARD_REST_DAYS = 14, LOW_WAITING = 3, MAX_STUDIED = 3;
/**
 * The next question's skill and rung: {g, rung, from}, or null when every skill was asked (rules: see the top).
 * states: skillStates when the session started. log: this session so far, [{gen, rung, from, clean, missed}].
 * studied: skills the parent has just studied with the child. once: never a skill twice (a paper exam).
 */
function nextPick(gens, states, log, studied = [], once = false, now = Date.now()) {
    const st = (g) => states.get(g.key), asked = new Set(log.map((x) => x.gen)), last = log.at(-1);
    const free = gens.filter((g) => !asked.has(g.key));
    const age = (g) => now - st(g).last;
    const oldest = (list, key = (g) => st(g).last) => [...list].sort((a, b) => key(a) - key(b));
    const tried = free.filter((g) => st(g) && age(g) > RECENT_MINUTES * 60e3);
    const untried = free.filter((g) => !st(g));
    // the first few of a list, one with another topic than the last question if possible
    const lastTopic = gens.find((g) => g.key === last?.gen)?.topics?.[0];
    const varied = (list) => list.slice(0, 4).find((g) => !lastTopic || g.topics?.[0] !== lastTopic) || list[0];
    const pickNew = () => ({ g: weightedPick(untried, (g) => poolBoost(g, now)), rung: 0, from: "new" });
    const easyKnown = () => {
        const known = oldest(tried.filter((g) => st(g).rights && !st(g).missed && hasRung(g.key, 0)));
        const rested = known.filter((g) => age(g) >= EASY_REST_DAYS * DAY);
        const list = (rested.length ? rested : known).slice(0, 6);
        return list.length ? { g: list[Math.floor(Math.random() * list.length)], rung: 0, from: "known" } : null;
    };
    const low = oldest(tried.filter((g) => !st(g).solid && st(g).level === 0));          // fell back to easier

    // 1. after a miss: something they can do
    if (last?.missed) { const e = easyKnown(); if (e) return e; }
    // 2. studied with the parent: right after the first question
    if (last && log.filter((x) => x.from === "studied").length < MAX_STUDIED) {
        const g = studied.find((x) => free.includes(x));
        if (g) return { g, rung: Math.min(st(g)?.level ?? START_RUNG, ALIGNED), from: "studied" };
    }
    // 3. every sixth question: a harder one, not while the child is just getting over a miss
    if (log.length - log.findLastIndex((x) => x.rung === TOP_RUNG) >= ROUND && !log.slice(-2).some((x) => x.missed)) {
        const hard = oldest(tried.filter((g) => st(g).solid && hasRung(g.key, TOP_RUNG) && age(g) >= HARD_REST_DAYS * DAY),
            (g) => st(g).last + st(g).checks * HARD_REST_DAYS * DAY);
        if (hard.length) return { g: varied(hard), rung: TOP_RUNG, from: "solid" };
    }
    // 4. the easier questions of this round (those after a miss are extra), never two together
    const easy = log.slice(-(ROUND - 1)).filter((x) => x.rung === 0 && x.from !== "known").length
        + (untried.length ? 0 : log.slice(-(ROUND - 1)).filter((x) => x.opener).length);
    if (last?.rung !== 0 && easy < (untried.length || low.length > LOW_WAITING ? 2 : 1)) {
        if (untried.length) return pickNew();
        if (low.length) return { g: varied(low), rung: 0, from: "low" };
        const e = easyKnown();
        if (e) return { ...e, opener: true };
    }
    // 5. aligned: a skill that started with an easier question a few questions ago
    const follow = once ? [] : log.filter((x, i) => x.rung === 0 && x.clean && x.from !== "known"
        && log.filter((y) => y.gen === x.gen).length === 1).map((x) => ({ x, gap: log.length - 1 - log.indexOf(x) }));
    const ready = follow.find((f) => f.gap >= FOLLOW_GAP);
    const followed = (f) => ({ g: gens.find((g) => g.key === f.x.gen), rung: ALIGNED, from: "follow" });
    if (ready) return followed(ready);
    // ... or one being built: missed, then only easier ones right, then one right answer short of solid
    const built = tried.filter((g) => !st(g).solid && st(g).level === ALIGNED);
    const groups = [built.filter((g) => st(g).missed), built.filter((g) => !st(g).missed && !st(g).run),
        built.filter((g) => !st(g).missed && st(g).run)];
    for (const group of groups) if (group.length) return { g: varied(oldest(group)), rung: ALIGNED, from: "building" };
    // 6. nothing being built: whatever is most useful
    if (untried.length) return pickNew();
    if (low.length) return { g: varied(low), rung: 0, from: "low" };
    if (follow.length) return followed(follow[0]);
    const rest = oldest(free);
    return rest.length ? { g: varied(rest), rung: Math.min(st(rest[0]).level, ALIGNED), from: "solid" } : null;
}

// ------------------------------------------------------------------ a practice run made by the parent
// The parent ticks skills on the parent page and shares a link (practice.html?profile=...&skills=...): RUN_LENGTH
// questions of only those skills, in random order, at the child's own level (parent, 2026-12-26).
const RUN_LENGTH = 20;
/** Short name of a skill in a link: set-03/by_level/Grade_03-04/y2002_q06 -> 03-34-2002-06. */
const linkCode = (key) => key.replace(/^set-(\d+)\/by_level\/[A-Za-z]+_0?(\d+)-0?(\d+)(?:_[A-Za-z]+)?\/y(\d+)_q(\d+)$/, "$1-$2$3-$4-$5");
const runQuery = (profileId, gens) => `?profile=${encodeURIComponent(profileId)}&skills=${gens.map((g) => encodeURIComponent(linkCode(g.key))).join(".")}`;
/** The skills of a link's skills=... part; ones that no longer exist are left out. */
const runSkills = (gens, text) => { const codes = new Set((text || "").split(".")); return gens.filter((g) => codes.has(linkCode(g.key))); };
/** The rungs a child may get in a run: solid -> aligned or harder, everything else -> easier or aligned. */
const runRungs = (s) => (s?.solid ? [ALIGNED, TOP_RUNG] : [0, ALIGNED]);
/**
 * The next question of a run: {g, rung, from}, or null when it is over. Random, but every skill comes once before one
 * comes again, and never the same one twice in a row (unless it is the only one). states: with this run's answers.
 */
function runPick(gens, states, log) {
    if (!gens.length || log.length >= RUN_LENGTH) return null;
    const times = (g) => log.filter((x) => x.gen === g.key).length;
    const others = gens.length > 1 ? gens.filter((g) => g.key !== log.at(-1)?.gen) : gens;
    const fewest = Math.min(...others.map(times));
    const list = others.filter((g) => times(g) === fewest), g = list[Math.floor(Math.random() * list.length)];
    const s = states.get(g.key);
    const rung = !s?.solid ? Math.min(s?.level ?? START_RUNG, ALIGNED)
        : hasRung(g.key, TOP_RUNG) && Math.random() < 0.5 ? TOP_RUNG : ALIGNED;
    return { g, rung, from: "run" };
}

/** n picks in a row, as if every answer were right: a paper exam, and the parent page's look ahead. */
function planSession(gens, states, n, once = false) {
    const log = [], out = [];
    while (out.length < n && gens.length) {
        const p = nextPick(gens, states, log, [], once);
        if (!p) { log.length = 0; if (!out.length) break; }           // more questions than skills: start over
        else { out.push(p); log.push({ gen: p.g.key, rung: p.rung, from: p.from, opener: p.opener, clean: true, missed: false }); }
    }
    return out;
}

/** A child's answers from the database, oldest first (exam and parent pages; practice has DbStore). */
/** When the child last ended a session with Stop (practice.js saves an 'ended' study note), in ms; 0 if never. */
async function fetchLastEnd(dbUrl, profileId) {
    const m = await import("https://cdn.jsdelivr.net/npm/@neondatabase/serverless@1.2.0/+esm");
    const sql = m.neon(dbUrl, { disableWarningInBrowsers: true });
    const rows = await sql`select max(created_at) as at from study_notes where profile_id = ${profileId} and kind = 'ended'`;
    return rows[0]?.at ? new Date(rows[0].at).getTime() : 0;
}

async function fetchAttempts(dbUrl, profileId) {
    const m = await import("https://cdn.jsdelivr.net/npm/@neondatabase/serverless@1.2.0/+esm");
    return selectAttempts(m.neon(dbUrl, { disableWarningInBrowsers: true }), profileId);
}
/** hinted: the child used a hint; practice.js saves it as a 'hint' study note with the answer's question and time. */
const selectAttempts = (sql, profileId) =>
    sql`select a.question_id as id, a.gen, a.variant, a.difficulty, a.harder, a.chosen, a.correct, a.second_try,
               a.seconds, a.created_at as at,
               exists (select 1 from study_notes n where n.profile_id = a.profile_id and n.kind = 'hint'
                       and n.ref = a.question_id and n.created_at = a.created_at) as hinted
        from attempts a where a.profile_id = ${profileId} order by a.created_at, a.id`;

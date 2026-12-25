// Personal practice logic, shared by the practice page, the exam page ("For Deniz") and the parent page.
"use strict";

// Every child has their own state per skill (generator), replayed from their answers in time order (parent, 2026-12-25).
//
// STATUS of a skill (the last answers decide; there is no score and nothing fades with time):
//   not tried yet
//   needs work     the last answer was wrong or skipped, and no clean right answer since
//   getting there  answered right, but not yet SOLID_RUN times in a row
//   solid          SOLID_RUN clean right answers in a row at aligned or harder. A miss ends it, but one clean
//                  right answer (aligned or harder) brings it back.
// CLEAN = right on the first try, no hint, not a quick guess. A clean right answer on an easier question, a hint or
// a guess neither counts for the row nor breaks it.
// WHICH SKILLS come up (planSkills): never tried ones fill the session, as long as there are any, with at most
//   MISSED_SHARE missed ones and STEP_UP_SHARE "step up" ones between them (last answer: an easier question, clean
//   right; the aligned one comes in the next session, without a wait). When the never tried ones run out: missed,
//   step up, then getting there (not seen for GETTING_REST days), then solid ones that have rested. Never a skill twice in one session.
//   Skills studied with the parent come first (studiedProgress).
// EASY QUESTIONS (easySkills), always from skills the child has answered right before: a solid one opens the
//   session, and one follows every miss, so the child never struggles twice in a row.
// RUNG (which questions): how hard a question is compared with the ORIGINAL contest question it comes from:
// easier / aligned / harder (generator META["rungs"] rates our four steps, see kangaroo/registry.py).
// Every skill starts at EASIER; clean right -> one rung above that question next time, wrong -> one rung down.
// `s.level` is the rung (0, 1, 2).
const DAY = 864e5;
const SOLID_RUN = 2;                                    // clean right answers in a row, aligned or harder
const GETTING_REST = 7, SOLID_REST = [30, 60];          // days before a skill comes back; solid: 60 after a first check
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

// A right answer faster than this (seconds, by Part A/B/C) is probably a guess.
const MIN_SECONDS = { 1: 4, 2: 6, 3: 8 };
const isGuess = (difficulty, seconds) => seconds != null && seconds < (MIN_SECONDS[difficulty] ?? 4);
/** A right first try that shows the child knows it: no hint, not a quick guess. */
const isClean = (a) => a.correct && !a.hinted && !isGuess(a.difficulty, a.seconds);

function skillStates(attempts, now = Date.now()) {
    const states = new Map();
    // Replay in time order. Row order is not enough: answers saved while offline are uploaded later.
    const inTime = [...attempts].sort((a, b) => new Date(a.at) - new Date(b.at));
    for (const a of inTime) {
        if (a.variant?.startsWith("warmup:")) continue;   // warm-ups never change the plan
        const s = states.get(a.gen) || { level: START_RUNG, last: 0, tries: 0, rights: 0, wrongs: 0, stuck: 0,
            missed: false, run: 0, solid: false, checks: 0, stepUp: false };
        const rung = rungOf(a.gen, a.difficulty, a.harder, a.variant);
        s.tries++;
        s.last = new Date(a.at).getTime();
        s.stepUp = isClean(a) && rung < ALIGNED;              // the next question is an aligned one: soon
        if (a.correct) {
            s.stuck = 0;
            if (isClean(a)) {                                 // a hint or a guess does not settle a missed skill
                s.rights++;
                s.missed = false;
                s.level = Math.max(s.level, Math.min(TOP_RUNG, rung + 1));
                if (s.solid) s.checks++;
                if (rung >= ALIGNED) s.run++;
                if (s.run >= SOLID_RUN) s.solid = true;
            }
        } else {
            s.run = s.solid ? SOLID_RUN - 1 : 0;              // a slip on a solid skill: one right answer mends it
            s.solid = false; s.checks = 0;
            s.wrongs++; s.stuck++;                            // wrong in a row: 2+ means warm-ups first
            s.missed = true;
            s.level = Math.max(0, Math.min(s.level, rung) - 1);
        }
        // history for the stickers, never taken back: everSolid = was solid once (or 3 clean right answers, so nothing
        // earned under the rules before 2026-12-25 is lost); turned = that, after a miss
        if (s.solid || s.rights >= 3) { s.everSolid = true; if (s.wrongs) s.turned = true; }
        states.set(a.gen, s);
    }
    for (const s of states.values()) {
        s.stepUp &&= !s.missed && !s.solid;
        s.status = s.missed ? "needs work" : s.solid ? "solid" : "getting there";
        s.rest = s.solid ? SOLID_REST[Math.min(s.checks, SOLID_REST.length - 1)] : s.missed ? 0 : GETTING_REST;
        s.due = now - s.last >= s.rest * DAY;
    }
    return states;
}

const shuffle = (xs) => { for (let i = xs.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [xs[i], xs[j]] = [xs[j], xs[i]]; } return xs; };
// Never tried skills added to the pool recently come up to twice as often as older ones, fading to normal over
// NEW_IN_POOL_DAYS days (g.added = when the generator was added, from bank/index.json).
const NEW_IN_POOL_DAYS = 21, NEW_BOOST = 2, MISSED_SHARE = 0.2, STEP_UP_SHARE = 0.3;
const poolBoost = (g, now = Date.now()) => g.added ? 1 + (NEW_BOOST - 1) * Math.max(0, 1 - (now - g.added) / (NEW_IN_POOL_DAYS * DAY)) : 1;
// A skill missed (or answered right on an easier question) in the last RECENT_MINUTES waits for the next session, also when that starts right away.
const RECENT_MINUTES = 30;

// "Studied together" (parent page): the skill comes first in the child's sessions until it was answered right
// (clean: first try, no hint, no guess) on STUDIED_DAYS different days. days: how many so far; today: one is today.
const STUDIED_DAYS = 2;
function studiedProgress(attempts, gen, since, now = Date.now()) {
    const dayOf = (t) => new Date(t).toDateString();
    const days = new Set(attempts.filter((a) => a.gen === gen && !a.variant?.startsWith("warmup:") && isClean(a)
        && new Date(a.at) > new Date(since)).map((a) => dayOf(a.at)));
    return { days: days.size, today: days.has(dayOf(now)), done: days.size >= STUDIED_DAYS };
}

// Skills for one easy question, asked at the easier rung: only skills answered right before and not missed since,
// never one of `avoid` (the skills of this session). The EASY_CHOICE longest unseen of the best group that has any.
//   opener (the first question): solid skills that have rested, else getting there ones that have; else none.
//   after a miss: getting there first (it is useful practice too), then solid; there is always one if possible.
const EASY_CHOICE = 6;
const hasEasier = (g) => (RUNGS.get(g.key) || DEFAULT_RUNGS).includes(0)
    || Object.values(VRUNGS.get(g.key) || {}).some((r) => r.includes(0));
function easySkills(gens, states, avoid = new Set(), opener = false) {
    const st = (g) => states.get(g.key);
    const known = gens.filter((g) => !avoid.has(g.key) && st(g) && !st(g).missed && st(g).rights > 0);
    const getting = known.filter((g) => st(g).due && !st(g).solid), solid = known.filter((g) => st(g).due && st(g).solid);
    const groups = opener ? [solid, getting] : [getting, solid, known];
    const best = [...groups.map((list) => list.filter(hasEasier)), ...groups].find((list) => list.length) || [];
    return [...best].sort((a, b) => st(a).last - st(b).last).slice(0, EASY_CHOICE);
}

/** Pick n items without putting one back, each with chance proportional to its weight. */
function weightedSample(items, weight, n) {
    const pool = items.map((x) => ({ x, w: Math.max(0.01, weight(x)) })), out = [];
    while (out.length < n && pool.length) {
        let r = Math.random() * pool.reduce((sum, p) => sum + p.w, 0);
        let i = pool.findIndex((p) => (r -= p.w) <= 0);
        if (i < 0) i = pool.length - 1;
        out.push(pool.splice(i, 1)[0].x);
    }
    return out;
}

/**
 * The skills for one batch of n questions, in the order to ask them (rules: see the top). studied: skills the parent
 * has just studied with the child, asked first (at most 3, more wait). avoid: keys of the skills already in this session.
 */
function planSkills(gens, states, n, studied = [], avoid = new Set(), now = Date.now()) {
    const st = (g) => states.get(g.key);
    const oldest = (list) => [...list].sort((a, b) => st(a).last - st(b).last);
    const first = studied.filter((g) => gens.includes(g) && !avoid.has(g.key)).slice(0, 3);
    const free = gens.filter((g) => !avoid.has(g.key) && !studied.includes(g));
    const tried = free.filter((g) => st(g));
    const earlier = tried.filter((g) => now - st(g).last > RECENT_MINUTES * 60e3);
    const missed = oldest(earlier.filter((g) => st(g).missed)), stepUp = oldest(earlier.filter((g) => st(g).stepUp));
    const some = [...missed.slice(0, Math.round(n * MISSED_SHARE)), ...stepUp.slice(0, Math.round(n * STEP_UP_SHARE))];
    const untried = weightedSample(free.filter((g) => !st(g)), (g) => poolBoost(g, now), n);
    const room = Math.max(0, n - first.length);
    const picked = [...some, ...untried].slice(0, room);
    // not enough never tried skills: the other missed and step up ones, getting there (one right answer from solid first),
    // rested solid ones, and only then whatever was seen longest ago
    const getting = oldest(tried.filter((g) => st(g).status === "getting there" && st(g).due)).sort((a, b) => st(b).run - st(a).run);
    const solid = oldest(tried.filter((g) => st(g).solid && st(g).due));
    for (const g of [...missed, ...stepUp, ...getting, ...solid, ...oldest(tried)])
        if (picked.length < room && !picked.includes(g)) picked.push(g);

    // Order: never two missed skills together, and neighbours from different topics when possible.
    const left = shuffle(picked), order = [...first];
    while (left.length) {
        const prev = order.at(-1);
        const missedLeft = left.filter((g) => st(g)?.missed).length;
        const cost = (g) => (st(g)?.missed && (!prev || st(prev)?.missed) ? 4 : 0)
            + (!st(g)?.missed && missedLeft * 2 > left.length ? 2 : 0)      // many missed: do not leave them all for the end
            + (prev && g.topics?.[0] && g.topics[0] === prev.topics?.[0] ? 1 : 0);
        const best = left.reduce((x, g) => (cost(g) < cost(x) ? g : x));
        order.push(...left.splice(left.indexOf(best), 1));
    }
    // more questions than skills (a long exam, or every skill was in this session): start over
    while (order.length < n && gens.length) {
        const others = gens.filter((g) => g !== order.at(-1));
        order.push((others.length ? others : gens)[Math.floor(Math.random() * (others.length || gens.length))]);
    }
    return order;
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

// Personal practice logic, shared by the practice page, the exam page ("For Deniz") and the parent page.
"use strict";

// Every child has their own state per skill (generator), replayed from their answers in time order.
//
// SCORE (0..100): how well the child knows the skill. Points per answer (first try counts):
//   right Part A +15, Part B +20, Part C +25, Part C harder +30;
//   right but too fast (probably a guess) +5; wrong first, right on the second try +5; wrong -20.
// After a week without practice the score fades about 10% per week, so forgotten skills come back.
// STATUS: needs work (< 15 and at least one real mistake) / getting there / solid (>= 60 and 3+ right
// answers, so one lucky easy answer never makes a skill solid). Only the parent page shows these words.
// WEIGHT (how often a skill shows up): MIN_WEIGHT + (100 - score) / 9, a little more when it has not been
// seen for a while; untried skills 6. Every right answer lowers it, every wrong one raises it. A skill the
// child has mastered gets ~30 times less often than a weak one, but never zero (and a few "review" places in
// every session go to solid skills, see planSkills).
// RUNG (which questions): how hard a question is compared with the ORIGINAL contest question it comes from:
// easier / aligned / harder (generator META["rungs"] rates our four steps, see kangaroo/registry.py).
// Every skill starts at ALIGNED; right -> one rung up next time, wrong -> one rung down. A quick guess does
// not raise it. `s.level` is the rung (0, 1, 2).
const DAY = 864e5;
const LEVELS = [[1, false], [2, false], [3, false], [3, true]];     // [difficulty, harder]
const RIGHT_POINTS = [15, 20, 25, 30];                               // by level of the question answered
const WRONG_POINTS = -20, SMALL_POINTS = 5, FADE_PER_WEEK = 0.9;
const NEEDS_WORK = 15, SOLID = 60, SOLID_RIGHTS = 3, NEW_WEIGHT = 6, MIN_WEIGHT = 0.4;
const RUNG_NAMES = ["Easier", "Aligned", "Harder"], START_RUNG = 1, TOP_RUNG = 2;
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
const levelOf = (difficulty, harder) => Math.max(0, LEVELS.findIndex(([d, h]) => d === difficulty && h === !!harder));
const fade = (score, fromMs, toMs) => score * Math.pow(FADE_PER_WEEK, Math.max(0, toMs - fromMs - 7 * DAY) / (7 * DAY));

function skillStates(attempts, now = Date.now()) {
    const states = new Map();
    // Replay in time order. Row order is not enough: answers saved while offline are uploaded later.
    const inTime = [...attempts].sort((a, b) => new Date(a.at) - new Date(b.at));
    for (const a of inTime) {
        if (a.variant?.startsWith("warmup:")) continue;   // warm-ups never change the plan
        const t = new Date(a.at).getTime();
        const s = states.get(a.gen) || { score: 0, level: START_RUNG, last: t, tries: 0, rights: 0, wrongs: 0, stuck: 0 };
        s.score = fade(s.score, s.last, t);
        s.tries++;
        s.last = t;
        if (a.correct) {
            const guess = isGuess(a.difficulty, a.seconds);
            s.score += guess ? SMALL_POINTS : RIGHT_POINTS[levelOf(a.difficulty, a.harder)];
            if (!guess) { s.level = Math.min(TOP_RUNG, s.level + 1); s.rights++; }
            s.stuck = 0;
        } else {
            s.score += a.second_try ? SMALL_POINTS : WRONG_POINTS;
            s.wrongs++;
            s.level = Math.max(0, s.level - 1);               // one rung easier
            s.stuck++;                                       // wrong in a row: 2+ means warm-ups first
        }
        s.score = Math.max(0, Math.min(100, s.score));
        // history for the stickers (they stay earned even when the score fades later):
        // everSolid = was solid once; turned = was "needs work" once and became solid later
        if (s.score < NEEDS_WORK && s.wrongs > 0) s.wasWeak = true;
        if (s.score >= SOLID && s.rights >= SOLID_RIGHTS) { s.everSolid = true; if (s.wasWeak) s.turned = true; }
        states.set(a.gen, s);
    }
    for (const s of states.values()) {
        s.score = Math.round(fade(s.score, s.last, now));
        // "needs work" only after real mistakes (a lucky or quick answer alone is just "getting there")
        s.status = s.score < NEEDS_WORK && s.wrongs > 0 ? "needs work"
            : s.score >= SOLID && s.rights >= SOLID_RIGHTS ? "solid" : "getting there";
        const weeksAway = (now - s.last) / (7 * DAY);
        s.weight = MIN_WEIGHT + (100 - s.score) / 9 + Math.min(2, weeksAway);   // long unseen: a little more often
    }
    return states;
}

const shuffle = (xs) => { for (let i = xs.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [xs[i], xs[j]] = [xs[j], xs[i]]; } return xs; };
// Questions added to the pool recently are the ones the kids struggled with lately: up to 3 times as often,
// fading to normal over NEW_IN_POOL_DAYS days (g.added = when the generator was added, from bank/index.json).
// Never below normal: an old skill is still asked now and then. A new skill the child has never tried also
// gets a place in the next session (NEW_SLOTS), so it is not left to chance.
const NEW_IN_POOL_DAYS = 21, NEW_BOOST = 3, NEW_SLOTS = 2, REVIEW_EVERY = 8;
const isNewInPool = (g, now = Date.now()) => g.added && now - g.added < NEW_IN_POOL_DAYS * DAY;
const poolBoost = (g, now = Date.now()) => g.added ? 1 + (NEW_BOOST - 1) * Math.max(0, 1 - (now - g.added) / (NEW_IN_POOL_DAYS * DAY)) : 1;
// A skill answered in the last RECENT_MINUTES (the session just before) is left out, so a second session
// started right after the first one practises other skills; such skills come back only to fill up.
const RECENT_MINUTES = 30, RECENT_FACTOR = 0.05;
const justPractised = (states, g, now = Date.now()) => (states.get(g.key)?.last ?? 0) > now - RECENT_MINUTES * 60e3;
const weightOf = (states, g) => (states.get(g.key)?.weight ?? NEW_WEIGHT) * poolBoost(g)
    * (justPractised(states, g) ? RECENT_FACTOR : 1);
const isWeak = (states, g) => states.get(g.key)?.status === "needs work";
const isStrong = (states, g) => (states.get(g.key)?.score ?? 0) >= 30;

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
 * The skills for one session, in the order to ask them. Weak skills come up most often, but the session
 * stays encouraging: at most 3 "needs work" skills, never two of them in a row, it starts and ends with a
 * skill the child is good at (when there is one), and a weak skill may come back once in the same session.
 */
const MAX_WEAK = 3;
function planSkills(gens, states, n, retries = []) {
    // Reserved places: new skills the child has never tried (so a new question is not left to chance) and a
    // few "review" places for skills the child already knows (so nothing is ever forgotten about).
    const untriedNew = gens.filter((g) => isNewInPool(g) && !states.has(g.key));
    const newPicks = weightedSample(untriedNew, (g) => poolBoost(g), Math.min(NEW_SLOTS, Math.floor(n / 4)));
    const solids = gens.filter((g) => states.get(g.key)?.status === "solid" && !justPractised(states, g));
    const reviewPicks = shuffle([...solids]).slice(0, Math.floor(n / REVIEW_EVERY));
    const reserved = [...newPicks, ...reviewPicks];
    const open = gens.filter((g) => !reserved.includes(g));
    const room = n - reserved.length;
    // weak skills just practised wait for a later session (they stay in `rest` with a tiny weight)
    const weak = open.filter((g) => isWeak(states, g) && !justPractised(states, g));
    const rest = open.filter((g) => !weak.includes(g));
    const pickedWeak = weightedSample(weak, (g) => weightOf(states, g), Math.min(MAX_WEAK, room));
    // skills from the session just before only when there are not enough others
    const restFresh = rest.filter((g) => !justPractised(states, g)), restRecent = rest.filter((g) => justPractised(states, g));
    const pickedRest = weightedSample(restFresh, (g) => weightOf(states, g), room - pickedWeak.length);
    pickedRest.push(...weightedSample(restRecent, (g) => weightOf(states, g), room - pickedWeak.length - pickedRest.length));
    // A weak skill may come twice (a second, different question), if there is room.
    const plan = [...pickedWeak, ...reserved, ...pickedRest];
    for (const g of pickedWeak) if (plan.length < n && !justPractised(states, g)) plan.push(g);
    while (plan.length < n && gens.length) plan.push(gens[Math.floor(Math.random() * gens.length)]);

    // Order (by position in the plan): a confident start and finish, weak ones spread out in the middle.
    const idx = plan.map((_, i) => i);
    const strongIdx = shuffle(idx.filter((i) => !isWeak(states, plan[i]) && isStrong(states, plan[i])));
    const firstI = strongIdx[0];
    const lastI = strongIdx.find((i) => i !== firstI && plan[i] !== plan[firstI]);
    const rest2 = shuffle(idx.filter((i) => i !== firstI && i !== lastI));
    const weakI = rest2.filter((i) => isWeak(states, plan[i])), calmI = rest2.filter((i) => !isWeak(states, plan[i]));
    const middle = [];
    while (weakI.length || calmI.length) {             // calm, weak, calm, weak, ...
        if (calmI.length) middle.push(calmI.shift());
        if (weakI.length) middle.push(weakI.shift());
    }
    const order = [firstI, ...middle, lastI].filter((i) => i !== undefined).map((i) => plan[i]);
    for (let k = 1; k < order.length; k++) {           // the same skill twice: keep them apart
        if (order[k] === order[k - 1]) {
            const m = order.findIndex((g, j) => j > k + 1 && g !== order[k] && order[j - 1] !== order[k]);
            if (m > 0) [order[k], order[m]] = [order[m], order[k]];
        }
    }
    // Skills the parent has just studied with the child come back early, always inside the first 3 questions:
    // places 2 and 3 (the first place stays a skill the child is good at); with 3 or more owed, from place 1.
    const forced = retries.filter((g) => gens.includes(g)).slice(0, 3);   // more wait for the next session
    if (forced.length) {
        const others = order.filter((g) => !forced.includes(g));
        others.splice(forced.length >= 3 ? 0 : Math.min(1, others.length), 0, ...forced);
        return others.slice(0, n);
    }
    return order.slice(0, n);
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
    const sql = m.neon(dbUrl, { disableWarningInBrowsers: true });
    return sql`select question_id as id, gen, variant, difficulty, harder, chosen, correct, second_try, seconds,
                      created_at as at
               from attempts where profile_id = ${profileId} order by created_at, id`;
}

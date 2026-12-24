// Practice page: the site password unlocks the database (secrets.js), a child picks their profile and
// solves 10 questions from the bank (bank/*.json, made by site/bank.py). Answers go to Postgres on Neon
// (DbStore). Answers that could not be saved, and Phase 1 answers kept in the browser (LocalStore), are
// uploaded the next time (see PLAN.md).
"use strict";

const $ = (id) => document.getElementById(id);
const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
};

const PROFILES = [
    { id: "deniz", name: "Deniz" },
    { id: "toprak", name: "Toprak" },
    { id: "koray", name: "Koray", parent: true },   // the parent's test profile
];
const TEST_PROFILE = "koray";    // the parent's test profile opens each question with the right answer picked
const BATCH = 10;                // sessions are endless: the next BATCH questions are picked as they run out
const MAX_SECONDS = 300;         // a question left open longer (idle tab, a snack) is saved as 5 minutes, not 404 seconds
const secondsSince = (t) => Math.min(MAX_SECONDS, Math.round((Date.now() - t) / 1000));

// ------------------------------------------------------------------ store
class LocalStore {
    key(p) { return `mk.practice.${p}`; }
    read(p) {
        try { return JSON.parse(localStorage.getItem(this.key(p))) || { attempts: [] }; }
        catch { return { attempts: [] }; }
    }
    async attempts(p) { return this.read(p).attempts; }
    async retries() { return []; }
    async finishRetry() { /* nothing is saved in this browser */ }
    async endSession() { /* nothing is saved in this browser */ }
    async recordAttempt(p, a) {
        const d = this.read(p);
        d.attempts.push(a);
        try { localStorage.setItem(this.key(p), JSON.stringify(d)); } catch { /* full or blocked */ }
    }
}
const local = new LocalStore();

const NEON = "https://cdn.jsdelivr.net/npm/@neondatabase/serverless@1.2.0/+esm";
class DbStore {
    constructor(url) {
        this.ready = import(NEON).then((m) => { this.sql = m.neon(url, { disableWarningInBrowsers: true }); });
    }
    async attempts(p) {
        await this.ready;
        await this.flush(p);
        return selectAttempts(this.sql, p);
    }
    /** Skills the parent studied with this child, [{ref, since}]: they come back in the first questions until
     *  answered right on two different days (study_notes, parent.js; smart.js studiedProgress). */
    async retries(p) {
        await this.ready;
        return this.sql`select ref, max(created_at) as since from study_notes
                        where profile_id = ${p} and kind = 'retry' and done_at is null group by ref`;
    }
    async finishRetry(p, gen) {
        await this.ready;
        await this.sql`update study_notes set done_at = now()
                       where profile_id = ${p} and kind = 'retry' and ref = ${gen} and done_at is null`;
    }
    /** Stop / Stop for now: the parent view stops showing this session as "now" (study_notes kind 'ended'). */
    async endSession(p) {
        await this.ready;
        // the child's clock, like the answers' times (created_at of attempts), so the two compare fairly
        await this.sql`insert into study_notes (profile_id, kind, ref, created_at)
                       values (${p}, 'ended', '', ${new Date().toISOString()})`;
    }
    async insert(p, a) {
        // one statement, so an answer and its 'hint' note (smart.js selectAttempts) are saved together or not at all
        await this.sql`with hint as (
                           insert into study_notes (profile_id, kind, ref, created_at)
                           select ${p}::text, 'hint', ${a.id}::text, ${a.at}::timestamptz where ${!!a.hinted}::boolean)
                       insert into attempts (profile_id, question_id, gen, variant, difficulty, harder, chosen,
                                             correct, second_try, seconds, created_at)
                       values (${p}, ${a.id}, ${a.gen}, ${a.variant}, ${a.difficulty}, ${a.harder}, ${a.chosen},
                               ${a.correct}, ${a.second_try ?? null}, ${a.seconds}, ${a.at})`;
    }
    async recordAttempt(p, a) {
        await this.ready;
        try { await this.insert(p, a); } catch (e) { await local.recordAttempt(p, a); throw e; }
    }
    /** Upload answers that only exist in this browser (offline moments, Phase 1), then forget them. */
    async flush(p) {
        const waiting = await local.attempts(p);
        if (!waiting.length) return;
        for (const a of waiting) await this.insert(p, a);
        try { localStorage.removeItem(local.key(p)); } catch { /* blocked */ }
    }
}
let store = null;

// ------------------------------------------------------------------ bank
let index = null;
let owed = new Map();            // skills studied with a parent, not settled yet: skill -> when it was studied
const files = new Map();
async function bankFor(gen) {
    if (!files.has(gen.key)) {
        // a failed download is not kept, so "Try again" really fetches it again
        const got = fetch(gen.file).then((r) => { if (!r.ok) throw new Error(`${gen.file}: ${r.status}`); return r.json(); });
        got.catch(() => files.delete(gen.key));
        files.set(gen.key, got);
    }
    return files.get(gen.key);
}

// ------------------------------------------------------------------ choosing questions: see smart.js
// Which question of a skill: on the wanted rung (easier / aligned / harder compared with the contest original).
// If that rung has no fresh question, the nearest rung that has one. Once in a while (REVIEW_RUNG) a skill the
// child has already tried shows a question from another rung, so no rung is ever gone for good.
const REVIEW_RUNG = 0.15;
function withReview(rung) {
    if (Math.random() >= REVIEW_RUNG) return rung;
    const others = [0, 1, 2].filter((r) => r !== rung);
    return others[Math.floor(Math.random() * others.length)];
}
function chooseQuestion(bank, gen, rung, free, seen) {
    const rungOfQ = (q) => rungOf(gen, q.difficulty, q.harder, q.variant);
    const fresh = bank.filter((q) => free(q) && !seen.has(q.id));
    const byDistance = (list) => {
        const best = Math.min(...list.map((q) => Math.abs(rungOfQ(q) - rung)));
        return list.filter((q) => Math.abs(rungOfQ(q) - rung) === best);
    };
    const list = fresh.length ? byDistance(fresh) : bank.filter(free).length ? byDistance(bank.filter(free)) : bank;
    return list[Math.floor(Math.random() * list.length)];
}

// An easy question, for morale: the easier rung of a random skill the child knows and has not seen for a while
// (smart.js easySkills), never a question the child has seen. Two easy ones open every session (then the plan
// ramps up), and one comes right after a question answered wrong, right only on the second try, or skipped.
const EASY_START = 2;
async function easyQuestion(states, avoidGens, usedIds) {
    const pool = easySkills(index.generators, states, avoidGens);
    const g = pick(pool.length ? pool : index.generators.filter((x) => !avoidGens.has(x.key)));
    if (!g) return null;
    const seen = new Set([...myAttempts.map((a) => a.id), ...usedIds]);
    const q = chooseQuestion(await bankFor(g), g.key, 0, (x) => !usedIds.has(x.id), seen);
    return q ? { ...q, gen: g.key, teach: g.teach, easy: true } : null;
}

// exclude: ids already in this session. The first batch also keeps the states for the summary.
async function buildSession(profile, exclude = [], first = true) {
    const attempts = await store.attempts(profile.id);
    const states = skillStates(attempts);
    if (first) {
        sessionStates = states;
        myAttempts = [...attempts];
        myStickers = earnedStickers(numbers([myAttempts], index.generators), index.generators);
    }
    const seen = new Set([...attempts.map((a) => a.id), ...exclude]);

    // Skills studied together with a parent come back early (places 2 and 3) until the child has answered them
    // right on two different days; one already answered right today waits for another day. Shuffled, so with more
    // than three owed they take turns.
    if (first) {
        let rows = [];
        try { rows = await store.retries(profile.id); } catch { /* no database: nothing owed */ }
        owed = new Map(rows.filter((r) => index.generators.some((g) => g.key === r.ref)).map((r) => [r.ref, r.since]));
    }
    const owedGens = first ? shuffle(index.generators.filter((g) => owed.has(g.key)
        && !studiedProgress(attempts, g.key, owed.get(g.key)).today)) : [];
    const qs = [];
    for (const g of planSkills(index.generators, states, BATCH, owedGens)) {
        const bank = await bankFor(g);
        const tried = states.has(g.key);
        const owedNow = owedGens.includes(g);
        let rung = states.get(g.key)?.level ?? START_RUNG;
        if (owedNow) rung = Math.min(rung, START_RUNG);            // a check that it stuck, not a trap: aligned at most
        const q = chooseQuestion(bank, g.key, tried && !owedNow ? withReview(rung) : rung,
            (x) => !qs.some((y) => y.id === x.id), seen);
        qs.push({ ...q, gen: g.key, teach: g.teach, retry: owedNow });
    }
    // Keep the plan's encouraging order (smart.js): a confident start and finish, weak skills spread out.
    // A skill missed twice in a row starts with up to 2 warm-ups (small steps), right before its question.
    for (const g of index.generators) {
        if (!g.warmup || (states.get(g.key)?.stuck ?? 0) < 2) continue;
        if (!first && session.some((q) => q.isWarmup && q.gen === g.key)) continue;   // once per session
        const k = qs.findIndex((q) => q.gen === g.key);
        if (k < 0) continue;
        const warm = await fetch(g.warmup).then((r) => r.json());
        const picks = [];
        for (const v of shuffle([...new Set(warm.map((w) => w.variant))]).slice(0, 2)) {
            const list = warm.filter((w) => w.variant === v && !seen.has(w.id));
            const pool = list.length ? list : warm.filter((w) => w.variant === v);
            picks.push({ ...pool[Math.floor(Math.random() * pool.length)], gen: g.key, isWarmup: true });
        }
        qs.splice(k, 0, ...picks);
    }
    if (first) {                                  // start easy: two easy questions of two different skills
        const easy = [];
        for (let i = 0; i < EASY_START; i++) {
            const avoid = new Set([...easy, ...qs].map((q) => q.gen));
            const q = await easyQuestion(states, avoid, new Set([...easy, ...qs].map((x) => x.id)));
            if (q) easy.push(q);
        }
        qs.unshift(...easy);
    }
    return qs;
}

/** After a miss (wrong, right only on the second try, or skipped): an easy question next, not two boosts in a row. */
async function boostAfter(q) {
    if (q.easy && session[pos - 1]?.easy) return;  // missed two easy ones in a row: back to the plan
    const avoid = new Set(session.map((x) => x.gen));       // a skill that is not in this session yet
    const e = await easyQuestion(sessionStates, avoid, new Set(session.map((x) => x.id)));
    if (e) session.splice(pos + 1, 0, e);
}

// ------------------------------------------------------------------ screens
function show(id) { for (const s of ["who", "play", "done"]) $(s).hidden = s !== id; window.scrollTo(0, 0); }

async function renderProfiles() {
    const box = $("profiles");
    box.innerHTML = "";
    for (const p of PROFILES) {
        const b = el("button", "kt-card kt-card--selectable");
        b.type = "button";
        b.setAttribute("aria-pressed", "false");
        const body = el("div", "kt-card__body kt-stack");
        body.append(el("div", "kt-card__title", p.name),
            el("div", "kt-card__subtitle", "Start practising"));
        b.append(body);
        b.onclick = () => start(p);
        box.append(b);
    }
}

let profile = null, session = [], pos = 0, shownAt = 0, results = [], sessionStates = new Map();
let myAttempts = [], myStickers = new Set();      // this child's answers and stickers (stickers.js)

async function start(p) {
    profile = p;
    try { history.replaceState(null, "", `?profile=${encodeURIComponent(p.name)}`); } catch { /* file:// */ }
    show("play");
    $("q-text").textContent = "Getting your questions ready…";
    $("q-fig").innerHTML = ""; $("q-after").textContent = ""; $("q-options").innerHTML = "";
    $("feedback").hidden = true;
    $("retry").hidden = true;
    $("hint").hidden = true;
    $("hint-btn").hidden = true;
    $("skip-row").hidden = true;
    const mine = ++starting;                       // a later click on a profile wins
    try {
        const built = await withTimeout(buildSession(p), 20000);
        if (mine !== starting) return;
        session = built;
    } catch (e) {
        if (mine !== starting) return;
        console.error(e);
        $("q-text").innerHTML = "";
        const box = el("div", "kt-alert kt-alert--danger");
        box.append(el("div", "kt-alert__title", "Could not get the questions ready."),
            el("div", "kt-mb-2", "Check the internet connection and try again."));
        const again = el("button", "kt-btn kt-btn--primary", "Try again");
        again.type = "button";
        again.onclick = () => start(p);
        box.append(again);
        $("q-text").append(box);
        return;
    }
    $("skip-row").hidden = false;
    pos = 0; results = []; refill = null;
    renderQuestion();
}
let refill = null;
/** The next batch, picked in the background a few questions before the session runs out. */
function refillSoon() {
    if (refill || session.length - pos > 3) return;
    const who = profile;
    refill = buildSession(who, session.map((q) => q.id), false)
        .then((more) => { if (who === profile) session.push(...more); })
        .catch((e) => console.error(e))
        .finally(() => { refill = null; });
}
let starting = 0;
const withTimeout = (promise, ms) => Promise.race([promise,
    new Promise((_, reject) => setTimeout(() => reject(new Error("timed out")), ms))]);

function bigger(container, factor) {
    container.querySelectorAll("svg").forEach((s) => {
        const w = parseFloat(s.getAttribute("width")), h = parseFloat(s.getAttribute("height"));
        if (w && h) { s.setAttribute("width", w * factor); s.setAttribute("height", h * factor); }
    });
}

function renderQuestion() {
    const q = session[pos];
    stopAnimation();
    prepareExample(q);
    refillSoon();
    $("q-text").innerHTML = q.text;
    $("q-fig").innerHTML = q.figure || "";
    $("q-fig").hidden = !q.figure;
    bigger($("q-fig"), 2);
    $("q-after").innerHTML = q.after;
    $("feedback").hidden = true;
    $("retry").hidden = true;
    $("skip-row").hidden = false;
    $("hint").hidden = true;
    $("hint-btn").hidden = !hintOf(q);
    $("skip").textContent = SKIP_TEXT;
    hinted = false;
    firstChoice = null;
    selected = null;
    $("check").disabled = true;

    // kt-choices: pictures in a row (key on top), short answers in a row, long answers one per line.
    const opts = $("q-options");
    const plainLen = (c) => c.replace(/<[^>]*>/g, "").length;
    const row = q.choice_figures || Math.max(...q.choices.map(plainLen)) <= 14;
    opts.className = `kt-choices kt-mt-4${row ? " kt-choices--row" : ""}`;
    opts.innerHTML = "";
    q.choices.forEach((c, i) => {
        const b = el("button", `kt-choice${q.choice_figures ? " kt-choice--stacked" : ""}`);
        b.type = "button";
        b.append(el("span", "kt-choice__key", "ABCDE"[i]));
        const content = el("span", "kt-choice__label mk-opt-text");
        if (q.choice_figures) { content.innerHTML = q.choice_figures[i]; bigger(content, 1.6); } else content.innerHTML = c;
        b.append(content);
        b.onclick = () => select(i);
        opts.append(b);
    });
    shownAt = Date.now();
    if (profile.id === TEST_PROFILE) select(q.answer);   // the parent's test account: right answer picked
}

// ------------------------------------------------------------------ hint
// The variant's key idea: the method, never the answer. "Give me a hint" shows it under the options; so does the
// first click on Skip (and plays the example animation, if there is one), which then becomes "Skip anyway". An answer after a hint is saved with hinted = true.
const SKIP_TEXT = $("skip").textContent;
let hinted = false, hintedAt = 0;
const hintOf = (q) => q.key_idea || index.generators.find((g) => g.key === q.gen)?.skill || "";
function showHint() {
    hinted = true;
    hintedAt = Date.now();
    $("hint").innerHTML = hintOf(session[pos]);
    $("hint").hidden = false;
    $("hint-btn").hidden = true;
    $("skip").textContent = "Skip anyway - Study with Dad";
    $("hint").scrollIntoView({ block: "nearest", behavior: "smooth" });
}

/** Mark the sentence that asks the question (the last one with a "?"), after a first wrong pick. */
function markQuestion() {
    const parts = [...$("q-text").querySelectorAll("p, li"), ...$("q-after").querySelectorAll("p, li")];
    const line = parts.filter((p) => p.textContent.includes("?")).at(-1) || parts.at(-1);
    line?.classList.add("mk-look");
    return !!line;
}

let firstChoice = null;          // the wrong first answer of the current question, or null
let selected = null;             // the option picked but not checked yet, or null

// Two steps, so a click while scrolling never counts: a click only picks an option (it can be changed),
// "Check my answer" locks it in.
function select(i) {
    if (!$("feedback").hidden) return;
    const buttons = [...$("q-options").children];
    if (buttons[i].disabled) return;
    selected = i;
    buttons.forEach((b, j) => { if (!b.disabled) b.setAttribute("aria-pressed", String(j === i)); });
    $("check").disabled = false;
}

function check() {
    if (selected === null) return;
    const i = selected;
    selected = null;
    $("check").disabled = true;
    answer(i);
}

async function answer(i) {
    const q = session[pos];
    if (!$("feedback").hidden) return;                // already answered
    const buttons = [...$("q-options").children];
    if (buttons[i].disabled) return;
    const right = i === q.answer;

    // First wrong click: one more try.
    if (!right && firstChoice === null) {
        firstChoice = i;
        buttons[i].disabled = true;
        buttons[i].setAttribute("aria-pressed", "true");
        buttons[i].classList.add("kt-choice--danger");
        // Read the question again (the real contest marks nothing, so only now), and the mistake this option
        // stands for when the generator knows it. The method is one click away: "Give me a hint".
        const mistake = q.mistakes?.[i];
        const marked = markQuestion();
        $("retry").innerHTML = `<div class="kt-alert__title">Not quite. ${marked ? "Read the marked line once more, then try again!" : "Try once more!"}</div>` +
            (mistake ? `Did you ${mistake}?` : "");
        $("retry").hidden = false;
        return;
    }

    const correct = firstChoice === null && right;     // only the first try counts
    const secondTry = firstChoice === null ? null : right;
    await settle(q, firstChoice ?? i, correct, secondTry, i, right);
}

// "Skip question": counts as not knowing it - for the skill it is the same as a wrong answer.
// Saved as chosen = SKIPPED and correct = false, so the parent page can show it as "Skipped".
// It just moves on: no answer, no solution (also not in the summary at the end).
const SKIPPED = -1;
let skipping = false;
async function skip() {
    const q = session[pos];
    if (!$("feedback").hidden || skipping) return;
    if ($("hint").hidden && hintOf(q)) {
        showHint();
        if ($("animation").hidden) playExample();            // already watching it: do not start again
        return;
    }
    if (Date.now() - hintedAt < 800) return;                 // a double click is not "skip anyway"
    skipping = true;
    $("skip").disabled = true;
    $("check").disabled = true;
    selected = null;
    [...$("q-options").children].forEach((b) => { b.disabled = true; });
    const seconds = secondsSince(shownAt);
    results.push({ q, chosen: SKIPPED, correct: false });
    await adaptLater(q, false, seconds);
    if (!q.isWarmup) await boostAfter(q).catch((e) => console.error(e));                // an easy one next
    const attempt = {
        id: q.id, gen: q.gen, variant: q.variant, difficulty: q.difficulty, harder: q.harder,
        chosen: SKIPPED, correct: false, second_try: null, seconds, hinted, at: new Date().toISOString(),
    };
    try {
        await store.recordAttempt(profile.id, attempt);
    } catch { /* kept in this browser, saved next time */ }
    skipping = false;
    $("skip").disabled = false;
    next();
    stickerCheck(attempt);
}

/** Show the answer, save the attempt and the feedback. picked: the option clicked last. */
async function settle(q, chosen, correct, secondTry, picked, right) {
    const buttons = [...$("q-options").children];
    const seconds = secondsSince(shownAt);
    $("retry").hidden = true;
    $("hint").hidden = true;
    $("hint-btn").hidden = true;
    $("example-btn").hidden = true;
    stopAnimation();
    $("skip-row").hidden = true;          // the empty row's margin would double the gap above the feedback
    buttons.forEach((b, j) => {
        b.disabled = true;
        if (j === q.answer && right) b.classList.add("kt-choice--success");   // wrong: the answer stays hidden
        if (j === picked) { b.setAttribute("aria-pressed", "true"); if (!right) b.classList.add("kt-choice--danger"); }
    });
    results.push({ q, chosen, correct });
    // The same skill later in this session: one rung up after a right answer, one down after a wrong one.
    await adaptLater(q, correct, seconds);
    if (!correct && !q.isWarmup) await boostAfter(q).catch((e) => console.error(e));   // an easy one next
    let saveNote = "";
    const attempt = {
        id: q.id, gen: q.gen, variant: q.variant, difficulty: q.difficulty, harder: q.harder,
        chosen, correct, second_try: secondTry, seconds, hinted, at: new Date().toISOString(),
    };
    try {
        await store.recordAttempt(profile.id, attempt);
        if (owed.has(q.gen) && studiedProgress([...myAttempts, attempt], q.gen, owed.get(q.gen)).done) {
            owed.delete(q.gen);                              // studied, and right on two different days: settled
            store.finishRetry(profile.id, q.gen).catch(() => {});
        }
    } catch {
        saveNote = '<div class="kt-mt-2 kt-fs-xs">(Could not save this answer right now; it will be saved next time.)</div>';
    }
    const fb = $("feedback-text");
    fb.className = `kt-alert ${right ? "kt-alert--success" : "kt-alert--danger"}`;
    // Right: just the cheer (the solution was never read). Wrong twice: no answer and no solution (it would be
    // memorised): what the picked option stands for, the variant's key idea (the method), and that it comes
    // back. A line the question has no text for is left out, never replaced by a vague one.
    if (right) fb.innerHTML = `<div class="mk-cheer">${cheer(q, correct, right)}</div>${saveNote}`;
    else fb.innerHTML = [
        q.mistakes?.[picked] && `${"ABCDE"[picked]} is what you get if you ${q.mistakes[picked]}.`,
        q.key_idea && `Key idea: ${q.key_idea}`,
        "We'll look at this one together. This kind of question will come back soon.",
    ].filter(Boolean).map((t, k) => `<div${k ? ' class="kt-mt-2"' : ""}>${t}</div>`).join("") + saveNote;
    $("next").textContent = "Next question";
    $("teach-btn").hidden = correct || !q.teach;
    // Right: this question itself. Wrong twice: only the example, the answer stays hidden.
    $("animate-btn").hidden = !(right ? q.animation : example);
    $("animate-btn").textContent = right ? "🎬 Animate the solution for me" : "🎬 Animate one like this";
    $("animate-btn").onclick = () => (right ? playAnimation(q, "The solution") : playAnimation(example, "One like your question"));
    $("feedback").hidden = false;
    $("next").focus();
    stickerCheck(attempt);
}

// ------------------------------------------------------------------ stickers (stickers.js)
// A sticker this child just unlocked is celebrated here, even if the brother unlocked it before (the countdown
// page is the team's book). Nothing is saved: stickers are always worked out from the answers. The test profile
// also sees a random sticker after 25% of the answers, to see what it looks like.
function stickerCheck(attempt) {
    const who = profile;
    myAttempts.push(attempt);
    const now = earnedStickers(numbers([myAttempts], index.generators), index.generators);
    const fresh = allStickers(index.generators).filter(([, name]) => now.has(name) && !myStickers.has(name));
    myStickers = now;
    if (!fresh.length && who.id === TEST_PROFILE && Math.random() < 0.25) fresh.push(pick(allStickers(index.generators)));
    if (fresh.length) showStickers(fresh);
}
function showStickers(list) {
    $("sticker-title").textContent = list.length === 1 ? "You unlocked a sticker!!!" : `You unlocked ${list.length} stickers!!!`;
    const box = $("sticker-list");
    box.innerHTML = "";
    for (const [emoji, name, how] of list) {
        const card = el("div", "mk-new-sticker");
        card.append(el("div", "mk-new-sticker__emoji", emoji), el("div", "mk-new-sticker__name", name),
            el("div", "mk-new-sticker__how", how));
        box.append(card);
    }
    $("sticker").classList.add("is-open");
    $("sticker-ok").focus();
    confetti();
}
function closeStickers() {
    $("sticker").classList.remove("is-open");
    if (!$("play").hidden && !$("feedback").hidden) $("next").focus();
}
$("sticker").addEventListener("click", (e) => { if (e.target === $("sticker") || e.target.closest("#sticker-ok")) closeStickers(); });
// While it is open, Enter / Escape / Space only close it (they must not also go to the next question).
window.addEventListener("keydown", (e) => {
    if (!$("sticker").classList.contains("is-open")) return;
    if (["Enter", "Escape", " "].includes(e.key)) closeStickers();
    e.preventDefault();
    e.stopPropagation();
}, true);

async function adaptLater(q, correct, seconds) {
    if (q.isWarmup) return;
    const k = session.findIndex((x, j) => j > pos && x.gen === q.gen && !x.isWarmup);
    if (k < 0) return;
    const cur = rungOf(q.gen, q.difficulty, q.harder, q.variant);
    const step = correct ? (hinted || isGuess(q.difficulty, seconds) ? 0 : 1) : -1;
    const rung = Math.max(0, Math.min(TOP_RUNG, cur + step));
    const bank = await bankFor(index.generators.find((g) => g.key === q.gen));
    const used = new Set(session.map((x) => x.id));
    const pick = chooseQuestion(bank, q.gen, rung, (x) => !used.has(x.id), new Set());
    if (pick && !used.has(pick.id)) session[k] = { ...pick, gen: q.gen, teach: session[k].teach };
}

// Encouraging words, never numbers or points (parent, 2026-11-14): streaks of right answers, a hard part,
// a comeback after misses, a skill that was tricky before. Warm-ups only get a plain "Right!".
const pick = (xs) => xs[Math.floor(Math.random() * xs.length)];
function cheer(q, correct, right) {   // only after a right answer
    if (!correct) return pick(["Right, on the second try - good comeback!", "Right, on the second try! You didn't give up."]);
    if (q.isWarmup) return "Right!";
    if (hinted) return pick(["Right! You used the idea well.", "Right! That idea will help you next time too."]);
    const real = results.filter((r) => !r.q.isWarmup);
    let streak = 0;
    for (let k = real.length - 1; k >= 0 && real[k].correct; k--) streak++;   // includes this answer
    const before = real.slice(0, -1);
    if (streak === 3) return "Three in a row!";
    if (streak === 5) return "Five in a row - you're on fire!";
    if (streak >= 8 && streak % 4 === 0) return "Unstoppable! Keep it going!";
    if (before.length >= 2 && before.slice(-2).every((r) => !r.correct)) return "Back on track - well done!";
    if ((sessionStates.get(q.gen)?.wrongs ?? 0) > 0 && !before.some((r) => r.q.gen === q.gen))
        return pick(["This one was tricky before - now you've got it!", "You beat a tricky one!"]);
    if (rungOf(q.gen, q.difficulty, q.harder, q.variant) === TOP_RUNG) return pick(["A really hard one. Brilliant!", "A tough question - great thinking!"]);
    return pick(["Right!", "Well done!", "Nice!", "Correct - good thinking!"]);
}

// After a miss an easy question is already next (boostAfter).
function next() {
    pos++;
    if (pos < session.length) { renderQuestion(); return; }
    // ran out before the background batch arrived: wait for it (or pick one now)
    $("feedback").hidden = true;
    $("q-text").textContent = "Getting more questions ready…";
    $("q-fig").innerHTML = ""; $("q-after").textContent = ""; $("q-options").innerHTML = "";
    $("skip-row").hidden = true;
    refillSoon();
    Promise.resolve(refill).then(() => {
        $("skip-row").hidden = false;
        if (pos < session.length) renderQuestion(); else finish();
    });
}

function finish() {
    if (results.length) store.endSession(profile.id).catch((e) => console.error(e));
    $("done-title").textContent = `Nice work, ${profile.name}!`;
    const box = $("done-mistakes");
    box.innerHTML = "";
    // The good news first: skills that went up a rung today, and skills tried for the first time.
    const name = (gen) => index.generators.find((g) => g.key === gen)?.keywords?.[0] || "";
    const real = results.filter((r) => !r.q.isWarmup);
    const stronger = [...new Set(real.filter((r) => r.correct).map((r) => name(r.q.gen)))].filter(Boolean);
    const fresh = [...new Set(real.filter((r) => !sessionStates.has(r.q.gen)).map((r) => name(r.q.gen)))]
        .filter((n) => n && !stronger.includes(n));
    const good = [];
    if (stronger.length) good.push(`<div>You're getting stronger at: ${stronger.join(", ")}.</div>`);
    if (fresh.length) good.push(`<div>You tried something new: ${fresh.join(", ")}.</div>`);
    if (good.length) { const g = el("div", "kt-alert kt-alert--success"); g.innerHTML = good.join(""); box.append(g); }
    const wrong = results.filter((r) => !r.correct);
    if (wrong.length) box.append(el("h3", "kt-section-title", "Worth another look"));
    for (const r of wrong) {
        const c = el("div", "kt-card kt-card--padded");
        const t = el("div", "mk-rich"); t.innerHTML = r.q.text;
        if (r.q.figure) { const f = el("div", "mk-fig"); f.innerHTML = r.q.figure; c.append(t, f); }
        if (r.q.after) { const a = el("div", "mk-rich"); a.innerHTML = r.q.after; c.append(a); }
        const s = el("div", "kt-mt-2 kt-text-secondary");
        s.innerHTML = r.chosen === SKIPPED ? "You skipped this one. Let's study it with Dad!"
            : "A learning opportunity - one like it will come back, so you can try again!";
        if (!c.contains(t)) c.append(t);
        c.append(s);
        box.append(c);
    }
    show("done");
}

// ------------------------------------------------------------------ animated solution (animate.js, kangaroo/anim.py)
let animation = null;
const EXAMPLE_TITLE = "This is not your question, but one like it. Click Next to see how it works, then try yours!";
function stopAnimation() {
    animation?.stop();
    animation = null;
    $("animation").hidden = true;
    $("animation-box").replaceChildren();
}
/**
 * A question of the same skill to animate instead of this one, so the method is shown but never the answer:
 * the same variant if possible, always with another answer and another ending. null when there is none.
 */
async function exampleFor(q) {
    if (!q.animation) return null;
    const end = (x) => x.animation.end || x.animation.steps.at(-1).say;
    const other = (await bankFor(index.generators.find((g) => g.key === q.gen))).filter((x) => x.animation
        && x.id !== q.id && end(x) !== end(q) && (x.choice_figures || x.choices[x.answer] !== q.choices[q.answer]));
    const same = other.filter((x) => x.variant === q.variant);
    if (same.length) return pick(same);
    const far = (x) => Math.abs(x.animation.steps.length - q.animation.steps.length);   // the most similar story
    const least = Math.min(...other.map(far));
    return pick(other.filter((x) => far(x) === least)) || null;
}
let example = null;              // the example of the question on the screen
async function prepareExample(q) {
    example = null;
    $("example-btn").hidden = true;
    const e = await exampleFor(q).catch(() => null);
    if (session[pos] !== q) return;
    example = e;
    $("example-btn").hidden = !e || !$("feedback").hidden;
}
function playAnimation(q, title) {
    stopAnimation();
    $("animation-title").textContent = title;
    $("animation").hidden = false;
    animation = Animate.mount($("animation-box"), q.animation);
    $("animation").scrollIntoView({ block: "nearest", behavior: "smooth" });
}
/** Before answering ("Animate one like this", first click on Skip). It is a hint: saved with hinted = true. */
function playExample() {
    if (!$("feedback").hidden || !example) return;
    hinted = true;
    playAnimation(example, EXAMPLE_TITLE);
}

// ------------------------------------------------------------------ teaching page
const teachPages = new Map();
async function openTeach() {
    const q = session[pos];
    if (!teachPages.has(q.teach)) teachPages.set(q.teach, fetch(q.teach).then((r) => r.json()));
    const body = $("teach-body");
    body.innerHTML = "";
    let list = null;
    for (const it of await teachPages.get(q.teach)) {
        if (it.li != null) {
            if (!list) { list = el("ul", "kt-list"); body.append(list); }
            const li = el("li"); li.innerHTML = it.li; list.append(li);
            continue;
        }
        list = null;
        if (it.h != null) { if (body.children.length) { const h = el("h3", "kt-section-title"); h.innerHTML = it.h; body.append(h); } else $("teach-title").innerHTML = it.h; }
        else if (it.p != null) { const p = el("p"); p.innerHTML = it.p; body.append(p); }
        else if (it.tip != null) { const t = el("div", "kt-alert kt-alert--info"); t.innerHTML = it.tip; body.append(t); }
        else if (it.svg != null) { const f = el("div", "mk-fig"); f.innerHTML = it.svg; bigger(f, 1.3); body.append(f); }
        else if (it.table) {
            const wrap = el("div", "kt-table-wrap"), t = el("table", "kt-table");
            it.table.forEach((row, r) => {
                const tr = el("tr");
                row.forEach((c) => { const td = el(r ? "td" : "th"); td.innerHTML = c; tr.append(td); });
                t.append(tr);
            });
            wrap.append(t); body.append(wrap);
        }
    }
    $("teach").classList.add("is-open");
}
$("teach").addEventListener("click", (e) => {
    if (e.target === $("teach") || e.target.closest(".kt-modal__close")) $("teach").classList.remove("is-open");
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape") $("teach").classList.remove("is-open"); });

// ------------------------------------------------------------------ start
$("teach-btn").onclick = openTeach;
$("example-btn").onclick = playExample;
$("next").onclick = next;
$("skip").onclick = skip;
$("check").onclick = check;
$("hint-btn").onclick = () => { if ($("feedback").hidden && $("hint").hidden) showHint(); };
$("quit").onclick = () => (results.length ? finish() : (show("who"), renderProfiles(), clearProfileUrl()));
$("again").onclick = () => start(profile);
// Keep practising: back to the same session, at the next question if this one was answered.
$("keep").onclick = () => { show("play"); if (!$("feedback").hidden) next(); };
function clearProfileUrl() { try { history.replaceState(null, "", location.pathname); } catch { /* file:// */ } }
document.addEventListener("keydown", (e) => {
    if ($("play").hidden || $("teach").classList.contains("is-open")) return;
    const k = e.key.toUpperCase();
    const onButton = document.activeElement?.tagName === "BUTTON";   // Enter on a button clicks it already
    if ($("feedback").hidden && "ABCDE".includes(k) && k.length === 1) {
        const i = "ABCDE".indexOf(k);
        if (i < $("q-options").children.length) select(i);
    } else if ($("feedback").hidden && e.key === "Enter" && !onButton) check();
    else if (!$("feedback").hidden && e.key === "Enter" && document.activeElement !== $("next")) next();
});

// The password comes first; after that the device remembers it (unless "Remember" was unticked).
function connect(secrets) {
    store = new DbStore(secrets.db);
    $("lock").hidden = true;
    $("who").hidden = false;
    // ?profile=Deniz opens that child's practice straight away
    const wanted = new URLSearchParams(location.search).get("profile")?.toLowerCase();
    const p = PROFILES.find((x) => x.name.toLowerCase() === wanted || x.id === wanted);
    if (p && index) { start(p); return; }
    renderProfiles().catch((e) => {
        $("profiles").innerHTML = "";
        const a = el("div", "kt-alert kt-alert--danger", `Could not reach the database: ${e.message}`);
        $("profiles").append(a);
    });
}

$("lock-form").onsubmit = async (e) => {
    e.preventDefault();
    $("lock-error").hidden = true;
    $("lock-btn").disabled = true;
    try {
        const secrets = await Secrets.unlock($("lock-password").value);
        if (!secrets.db) throw new Error("The locked file has no database yet.");
        if ($("lock-remember").checked) Secrets.save(secrets);
        connect(secrets);
    } catch (x) {
        $("lock-error").textContent = x.message;
        $("lock-error").hidden = false;
        $("lock-password").select();
    } finally {
        $("lock-btn").disabled = false;
    }
};

fetch("bank/index.json", { cache: "no-store" })
    .then((r) => r.json())
    .then((j) => {
        index = j;
        setRungs(index.generators);
        const saved = Secrets.saved();
        if (saved?.db) connect(saved);
        else { $("lock").hidden = false; $("lock-password").focus(); }
    })
    .catch(() => { $("lock").hidden = false; $("lock-error").textContent = "Could not load the questions."; $("lock-error").hidden = false; });

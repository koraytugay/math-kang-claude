// Practice page: the site password unlocks the database (secrets.js), a child picks their profile and
// solves questions from the bank (bank/*.json, made by site/bank.py), picked one by one. Answers go to Postgres on Neon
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
let owedGens = [];                // those not answered right today yet: asked early in this session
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
// Which question of a skill: on the wanted rung (easier / aligned / harder compared with the contest original), or
// the nearest rung that has a fresh one. Then the variant the child has never had, or had longest ago, so the same
// kind of question with other numbers comes back as late as possible. lastSeen: "skill|variant" -> time.
function chooseQuestion(bank, gen, rung, free, seen, lastSeen) {
    const least = (list, f) => {
        const best = Math.min(...list.map(f));
        return list.filter((q) => f(q) === best);
    };
    const fresh = bank.filter((q) => free(q) && !seen.has(q.id));
    const list = fresh.length ? fresh : bank.filter(free).length ? bank.filter(free) : bank;
    const near = least(list, (q) => Math.abs(rungOf(gen, q.difficulty, q.harder, q.variant) - rung));
    const variants = least([...new Set(near.map((q) => q.variant))], (v) => lastSeen.get(`${gen}|${v}`) ?? 0);
    const variant = pick(variants);
    return pick(near.filter((q) => q.variant === variant));
}
const variantsSeen = (attempts) => {
    const last = new Map();
    for (const a of attempts) {
        const key = `${a.gen}|${a.variant}`;
        last.set(key, Math.max(last.get(key) ?? 0, new Date(a.at).getTime()));
    }
    return last;
};

/** Read the child's answers and what is owed; the session's questions are then picked one by one (planNext). */
async function openSession(who) {
    const attempts = await store.attempts(who.id);
    sessionStates = skillStates(attempts);
    openAttempts = attempts;
    myAttempts = [...attempts];
    myStickers = earnedStickers(numbers([myAttempts], index.generators), index.generators);
    // Skills studied together with a parent come back early (right after the first question) until the child has
    // answered them right on two different days; one already answered right today waits for another day. Shuffled,
    // so with more than three owed they take turns.
    let rows = [];
    try { rows = await store.retries(who.id); } catch { /* no database: nothing owed */ }
    owed = new Map(rows.filter((r) => index.generators.some((g) => g.key === r.ref)).map((r) => [r.ref, r.since]));
    owedGens = shuffle(index.generators.filter((g) => owed.has(g.key)
        && !studiedProgress(attempts, g.key, owed.get(g.key)).today));
}

/** Pick the next question (smart.js nextPick) from this session's answers so far (results), and add it to the session. */
async function planNext() {
    if (run) return planRun();
    const mine = session, log = results.map((r) => ({ ...r.q.pick, gen: r.q.gen, clean: r.clean, missed: !r.correct }));
    const p = nextPick(index.generators, sessionStates, log, owedGens);
    if (!p) return;
    const seen = new Set([...myAttempts.map((a) => a.id), ...mine.map((q) => q.id)]);
    const used = [...myAttempts, ...results.map((r) => ({ gen: r.q.gen, variant: r.q.variant, at: Date.now() }))];
    const q = chooseQuestion(await bankFor(p.g), p.g.key, p.rung, () => true, seen, variantsSeen(used));
    if (mine === session) mine.push({ ...q, gen: p.g.key, teach: p.g.teach, pick: { rung: p.rung, from: p.from, opener: p.opener } });
}

// A run made by the parent (the link's skills=..., smart.js runPick): only these skills, RUN_LENGTH questions.
let run = null, openAttempts = [];               // the run's skills; this child's answers before this session
const runOver = () => !!run && results.length >= RUN_LENGTH;
async function planRun() {
    const mine = session;
    // the skills' levels with this session's answers (a right answer that was not clean counts like one with a hint)
    const answered = results.map((r) => ({ gen: r.q.gen, variant: r.q.variant, difficulty: r.q.difficulty, harder: r.q.harder,
        correct: r.correct, hinted: r.correct && !r.clean, at: Date.now() }));
    const states = skillStates([...openAttempts, ...answered]);
    const p = runPick(run, states, answered);
    if (!p) return;
    const seen = new Set([...openAttempts.map((a) => a.id), ...mine.map((q) => q.id)]);
    const bank = await bankFor(p.g), rungs = runRungs(states.get(p.g.key));
    // no fresh question at the wanted rung: another one the child's level allows, and only then any other
    const allowed = (q) => rungs.includes(rungOf(p.g.key, q.difficulty, q.harder, q.variant));
    const free = bank.some((q) => allowed(q) && !seen.has(q.id)) ? allowed : () => true;
    const q = chooseQuestion(bank, p.g.key, p.rung, free, seen, variantsSeen([...openAttempts, ...answered]));
    if (mine === session) mine.push({ ...q, gen: p.g.key, teach: p.g.teach, pick: { rung: p.rung, from: p.from } });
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
    try { history.replaceState(null, "", run ? runQuery(p.id, run) : `?profile=${encodeURIComponent(p.name)}`); } catch { /* file:// */ }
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
        await withTimeout(openSession(p), 20000);
        if (mine !== starting) return;
        session = []; pos = 0; results = [];
        await withTimeout(planNext(), 20000);
        if (mine !== starting) return;
        if (!session.length) throw new Error("no question found");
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
    renderQuestion();
}
let coming = null;               // the next question being picked (it starts as soon as this one is answered)
const pickNextNow = () => { coming = planNext().catch((e) => console.error(e)); };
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
    results.push({ q, chosen: SKIPPED, correct: false, clean: false });
    pickNextNow();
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
    results.push({ q, chosen, correct, clean: isClean({ correct, hinted, difficulty: q.difficulty, seconds }) });
    pickNextNow();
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

// Encouraging words, never numbers or points (parent, 2026-11-14): streaks of right answers, a hard part,
// a comeback after misses, a skill that was tricky before.
const pick = (xs) => xs[Math.floor(Math.random() * xs.length)];
function cheer(q, correct, right) {   // only after a right answer
    if (!correct) return pick(["Right, on the second try - good comeback!", "Right, on the second try! You didn't give up."]);
    if (hinted) return pick(["Right! You used the idea well.", "Right! That idea will help you next time too."]);
    const real = results;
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

async function next() {
    if (pos >= results.length) return;             // a double click: already on its way
    if (runOver()) { finish(); return; }
    const mine = session;
    pos++;
    if (pos >= session.length) {                   // still being picked: wait for it, and try once more if that failed
        $("feedback").hidden = true;
        stopAnimation();
        $("q-text").textContent = "Getting the next question ready…";
        $("q-fig").innerHTML = ""; $("q-after").textContent = ""; $("q-options").innerHTML = "";
        $("skip-row").hidden = true;
        await coming;
        if (mine === session && pos >= session.length) { pickNextNow(); await coming; }
        if (mine !== session) return;
    }
    if (pos < session.length) renderQuestion(); else finish();
}

function finish() {
    if (results.length) store.endSession(profile.id).catch((e) => console.error(e));
    $("done-title").textContent = `Nice work, ${profile.name}!`;
    const box = $("done-mistakes");
    box.innerHTML = "";
    // The good news first: skills that went up a rung today, and skills tried for the first time.
    const name = (gen) => index.generators.find((g) => g.key === gen)?.keywords?.[0] || "";
    const real = results;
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
    $("keep").hidden = runOver();                  // a run ends by itself; Start over makes a new one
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
$("quit").onclick = () => (results.length ? finish() : (run = null, show("who"), renderProfiles(), clearProfileUrl()));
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
    const params = new URLSearchParams(location.search), wanted = params.get("profile")?.toLowerCase();
    const p = PROFILES.find((x) => x.name.toLowerCase() === wanted || x.id === wanted);
    if (p && index) {
        const skills = runSkills(index.generators, params.get("skills"));      // a run made on the parent page
        run = skills.length ? skills : null;
        start(p);
        return;
    }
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

// Parent view (parent.html, not linked anywhere): per child, the skill states from smart.js, what the next
// session focuses on, and the exact questions to study together (wrong first try or skipped).
"use strict";

const $ = (id) => document.getElementById(id);
const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
};
const KIDS = [{ id: "deniz", name: "Deniz" }, { id: "toprak", name: "Toprak" }, { id: "koray", name: "Koray (test)" }];
const LEVEL_NAME = RUNG_NAMES;   // easier / aligned / harder than the contest original (smart.js)
const LETTER = "ABCDE";

let secrets = null, index = null, cfg = null, kid = KIDS[0], showing = 0;
const banks = new Map();
const bankFor = (g) => {
    if (!banks.has(g.key)) banks.set(g.key, fetch(g.file).then((r) => r.json()));
    return banks.get(g.key);
};
const day = (t) => new Date(t).toLocaleDateString(undefined, { month: "short", day: "numeric" });
// Text only; a space where a paragraph, list item or line ends (so "rule.Next rule" stays apart).
const plain = (html) => { const d = el("div"); d.innerHTML = html.replace(/<\/(p|li)>|<br\s*\/?>/gi, " $&"); return d.textContent.replace(/\s+/g, " ").trim(); };

/** needs work / getting there / solid (smart.js). */
function status(s) {
    if (!s) return ["Not tried yet", "kt-badge"];
    if (s.status === "needs work") return ["Needs work", "kt-badge kt-badge--soft-danger"];
    if (s.status === "getting there") return ["Getting there", "kt-badge kt-badge--soft-warning"];
    return ["Solid", "kt-badge kt-badge--soft-success"];
}

async function show(k) {
    if (k !== kid) ticked.clear();              // a run is for one child
    kid = k;
    document.querySelectorAll("#kids .kt-nav__link").forEach((b) => b.classList.toggle("is-active", b.dataset.id === k.id));
    $("loading").hidden = false;
    $("content").hidden = true;
    const ticket = ++showing;                   // a later click wins over a slower earlier one
    const attempts = await fetchAttempts(secrets.db, k.id);
    if (ticket !== showing) return;
    const real = attempts.filter((a) => !a.variant?.startsWith("warmup:"));
    const states = skillStates(attempts);
    const gens = index.generators;
    lastEnd = await fetchLastEnd(secrets.db, k.id);
    if (ticket !== showing) return;
    renderSessions(real);

    // summary (for the parent only)
    const counts = { "Needs work": 0, "Getting there": 0, Solid: 0, "Not tried yet": 0 };
    for (const g of gens) counts[status(states.get(g.key))[0]]++;
    const sum = $("summary");
    sum.innerHTML = "";
    for (const [label, n] of [["Answers", real.length], ...Object.entries(counts)]) {
        const s = el("div", "kt-stat");
        s.append(el("div", "kt-stat__value", String(n)), el("div", "kt-stat__label", label));
        sum.append(s);
    }

    // next session
    const focus = $("focus");
    focus.innerHTML = "";
    for (const { g, rung, from } of planSession(gens, states, 12)) {   // if every answer is right
        const why = from === "follow" ? "new" : states.get(g.key) ? status(states.get(g.key))[0].toLowerCase() : "new";
        focus.append(el("span", "kt-chip", `${g.label} · ${g.keywords[0] || ""} · ${why} · ${LEVEL_NAME[rung].toLowerCase()}`));
    }

    // skills, weakest first (rows that are equal in the sorted column keep this order)
    const order = { "Needs work": 0, "Getting there": 1, Solid: 2, "Not tried yet": 3 };
    const rows = gens.map((g) => ({ g, s: states.get(g.key) }))
        .sort((a, b) => order[status(a.s)[0]] - order[status(b.s)[0]] || (a.s?.run ?? 0) - (b.s?.run ?? 0)
            || a.g.label.localeCompare(b.g.label));
    statusOf.clear();
    for (const { g, s } of rows) statusOf.set(g.key, status(s)[0]);
    const body = $("skills");
    body.innerHTML = "";
    skillRows = [];
    for (const { g, s } of rows) {
        const mine = real.filter((a) => a.gen === g.key);
        const right = mine.filter((a) => a.correct).length;
        const skipped = mine.filter((a) => a.chosen < 0).length;
        const tr = el("tr", "is-clickable");
        tr.dataset.key = g.key;
        const [label, cls] = status(s);
        const badge = el("span", cls, label);
        const box = el("input"), first = el("td");
        box.type = "checkbox";
        box.dataset.key = g.key;
        box.setAttribute("aria-label", `Select ${g.label}`);
        box.onchange = () => { if (box.checked) ticked.add(g.key); else ticked.delete(g.key); renderRun(); };
        first.append(box);
        tr.onclick = (e) => { if (e.target !== box) box.click(); };      // anywhere on the row ticks it
        const [year, question] = g.label.split(" ");                     // "2018 Q21"
        const skill = `${question} · ${g.keywords[0] || ""}`;
        const cells = [
            el("td", null, year), el("td", null, skill),
            el("td"), el("td", null, s ? LEVEL_NAME[s.level] : ""),
            el("td", "kt-num", mine.length ? String(mine.length) : ""),
            el("td", "kt-num", mine.length ? `${Math.round((100 * right) / mine.length)}%` : ""),
            el("td", "kt-num"),
            el("td", null, s ? day(s.last) : ""),
            el("td", "kt-num", s ? String(s.run) : ""),
        ];
        cells[2].append(badge);
        if (skipped) cells[6].append(el("span", "kt-badge kt-badge--orange", String(skipped)));
        tr.append(first, ...cells);
        skillRows.push({ tr, by: {                                       // null: an empty cell
            year: Number(year), skill, status: order[label], level: s ? s.level : null,
            answers: mine.length || null, right: mine.length ? right / mine.length : null, skipped: skipped || null,
            last: s ? s.last : null, run: s ? s.run : null,
        } });
    }
    sortSkills();
    applyFilters();

    // the exact questions to study together (studyItems): Solid skills and removed questions are left out
    const [done, removed] = await Promise.all([notesSet(k.id, "studied"), notesSet(k.id, "removed")]);
    if (ticket !== showing) return;
    const cards = [];
    for (const { a, learned, studied } of studyItems(real, states, done, removed)) {
        const g = gens.find((x) => x.key === a.gen);
        const q = g ? (await bankFor(g)).find((x) => x.id === a.id) : null;
        if (ticket !== showing) return;
        cards.push(studyCard(k, a, g, q, studied, learned));
    }
    $("study").replaceChildren(...cards.filter((c) => !c.dataset.studied));
    $("studied").replaceChildren(...cards.filter((c) => c.dataset.studied));
    if (!$("study").children.length) $("study").append(el("div", "kt-text-secondary", "Nothing to study right now."));
    countStudy();
    $("loading").hidden = true;
    $("content").hidden = false;
}

// ------------------------------------------------------------------ sorting the skills table
// A click on a column head sorts by it, a second click turns the order around. Empty cells stay at the bottom either way.
let skillRows = [];              // { tr, by: column -> value } of the child shown, weakest first
const sorting = { column: "status", up: true };
function sortSkills() {
    const { column, up } = sorting;
    const compare = ({ by: { [column]: a } }, { by: { [column]: b } }) => {
        if (a === null || b === null) return (a === null) - (b === null);
        const d = typeof a === "string" ? a.localeCompare(b, undefined, { numeric: true }) : a - b;
        return up ? d : -d;
    };
    $("skills").append(...[...skillRows].sort(compare).map((r) => r.tr));
    for (const th of $("skills-head").querySelectorAll("[data-sort]")) {
        th.setAttribute("aria-sort", th.dataset.sort !== column ? "none" : up ? "ascending" : "descending");
    }
}
for (const th of $("skills-head").querySelectorAll("[data-sort]")) {
    th.onclick = () => {
        sorting.up = sorting.column === th.dataset.sort ? !sorting.up : true;
        sorting.column = th.dataset.sort;
        sortSkills();
    };
    th.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); th.click(); } };
}

// ------------------------------------------------------------------ filters of the skills table
// Pills that switch on and off: points (the contest part the question comes from), level and the child's status. Pills of one group
// add up (3 or 4 points), the groups narrow each other (3 points and Level 5/6); a group with none on shows all.
// Grade 3-4 contests have 8 questions per part, Grade 5-6 contests 10.
const levelOf = (key) => (key.includes("05-06") ? "5/6" : "3/4");
const pointsOf = (key) => {
    const n = Number(key.match(/_q(\d+)$/)[1]), part = levelOf(key) === "5/6" ? 10 : 8;
    return n <= part ? 3 : n <= 2 * part ? 4 : 5;
};
const statusOf = new Map();      // generator key -> status label of the child shown (show)
const FILTERS = [
    { of: pointsOf, on: new Set(), pills: [[3, "3 point questions"], [4, "4 point questions"], [5, "5 point questions"]] },
    { of: levelOf, on: new Set(), pills: [["3/4", "Level 3/4"], ["5/6", "Level 5/6"]] },
    { of: (key) => statusOf.get(key), on: new Set(), pills: ["Needs work", "Getting there", "Solid", "Not tried yet"].map((x) => [x, x]) },
];
const passes = (key) => FILTERS.every((f) => !f.on.size || f.on.has(f.of(key)));
const filterCount = el("span", "kt-text-secondary");
for (const f of FILTERS) {
    for (const [value, label] of f.pills) {
        const b = el("button", "kt-btn kt-btn--sm kt-btn--pill", label);
        b.type = "button";
        b.setAttribute("aria-pressed", "false");
        b.onclick = () => {
            const on = !f.on.has(value);
            if (on) f.on.add(value); else f.on.delete(value);
            b.setAttribute("aria-pressed", String(on));
            b.classList.toggle("kt-btn--primary", on);
            applyFilters();
        };
        $("filters").append(b);
    }
}
$("filters").append(filterCount);
function applyFilters() {
    const rows = [...$("skills").rows];
    for (const tr of rows) tr.hidden = !passes(tr.dataset.key);
    filterCount.textContent = `${rows.filter((tr) => !tr.hidden).length} of ${rows.length} skills`;
    renderRun();
}

// ------------------------------------------------------------------ a practice run of the ticked skills
// The link holds the child and the skills (smart.js runQuery), nothing is saved; practice.js runs it.
// Ticks stay when a filter hides their row; the box in the table head ticks only the rows that show.
const ticked = new Set();        // generator keys
const boxes = () => [...$("skills").querySelectorAll("input[type=checkbox]")];
function renderRun() {
    const all = $("run-all"), n = ticked.size, shown = boxes().filter((b) => passes(b.dataset.key));
    const on = shown.filter((b) => ticked.has(b.dataset.key)).length, hidden = n - on;
    for (const b of boxes()) b.checked = ticked.has(b.dataset.key);
    all.checked = on > 0 && on === shown.length;
    all.indeterminate = on > 0 && !all.checked;
    $("run").hidden = !n;
    $("run-copy").textContent = "Copy link";
    if (!n) return;
    $("run-count").textContent = `Practice run for ${kid.name}: ${n} skill${n === 1 ? "" : "s"}${hidden ? ` (${hidden} hidden by the filters)` : ""}, ${RUN_LENGTH} questions`;
    $("run-link").value = new URL(`practice.html${runQuery(kid.id, index.generators.filter((g) => ticked.has(g.key)))}`, location.href).href;
}
$("run-all").onchange = (e) => {
    for (const { dataset: { key } } of boxes()) if (passes(key)) { if (e.target.checked) ticked.add(key); else ticked.delete(key); }
    renderRun();
};
$("run-clear").onclick = () => { ticked.clear(); renderRun(); };
$("run-link").onclick = () => $("run-link").select();
$("run-copy").onclick = async () => {
    $("run-link").select();
    try { await navigator.clipboard.writeText($("run-link").value); $("run-copy").textContent = "Copied"; }
    catch { $("run-copy").textContent = "Press Cmd+C to copy"; }          // the link is selected
};

// ------------------------------------------------------------------ sessions
// The attempts table has no session column: answers less than SESSION_GAP apart are one session. A session
// whose last answer is under LIVE_GAP old is shown as "now" (the child may still be practising), unless the child
// pressed Stop after that answer (lastEnd: practice.js saves an 'ended' note).
const SESSION_GAP = 30 * 60e3, LIVE_GAP = 10 * 60e3, SHOW_SESSIONS = 10;
let lastEnd = 0;
const clock = (t) => new Date(t).toLocaleTimeString(undefined, { hour: "numeric", minute: "2-digit" });

function renderSessions(real) {
    const sessions = [];
    for (const a of real) {
        const last = sessions.at(-1);
        if (last && new Date(a.at) - new Date(last.at(-1).at) < SESSION_GAP) last.push(a);
        else sessions.push([a]);
    }
    const body = $("sessions");
    body.innerHTML = "";
    for (const s of sessions.slice(-SHOW_SESSIONS).reverse()) {
        const first = new Date(s[0].at), end = new Date(s.at(-1).at);
        const live = Date.now() - end < LIVE_GAP && lastEnd < end.getTime();
        const n = (f) => String(s.filter(f).length);
        const when = el("td");
        const url = `session.html?kid=${encodeURIComponent(kid.id)}&from=${first.getTime()}`;
        const tr = el("tr", "is-clickable");
        tr.title = "Show the questions of this session";
        tr.onclick = (e) => { if (!e.target.closest("a")) location.href = url; };
        const link = el("a", null, `${day(first)}, ${clock(first)} - ${clock(end)}`);
        link.href = url;
        when.replaceChildren(link, document.createTextNode(" "));
        if (live) when.append(el("span", "kt-badge kt-badge--soft-success", "now"));
        tr.append(when,
            el("td", "kt-num", String(Math.max(1, Math.round((end - first) / 60e3)))),
            el("td", "kt-num", String(s.length)),
            el("td", "kt-num", n((a) => a.correct)),
            el("td", "kt-num", n((a) => !a.correct && a.second_try)),
            el("td", "kt-num", n((a) => !a.correct && !a.second_try && a.chosen >= 0)),
            el("td", "kt-num", n((a) => a.chosen < 0)));
        for (let lv = 0; lv < RUNG_NAMES.length; lv++) {
            const at = s.filter((a) => rungOf(a.gen, a.difficulty, a.harder, a.variant) === lv);
            const right = at.filter((a) => a.correct).length;
            tr.append(el("td", "kt-num", at.length ? `${at.length} (${right})` : ""));
        }
        body.append(tr);
    }
    if (!sessions.length) {
        const tr = el("tr"), td = el("td", "kt-text-secondary", "No answers yet.");
        td.colSpan = 10; tr.append(td); body.append(tr);
    }
}

/** Reload only the sessions table (the rest of the page may be in use: study cards). */
async function refreshSessions() {
    if (!secrets || document.hidden || $("content").hidden) return;
    const k = kid, ticket = showing;
    const attempts = await fetchAttempts(secrets.db, k.id);
    if (k !== kid || ticket !== showing) return;
    const ended = await fetchLastEnd(secrets.db, k.id);
    if (k !== kid || ticket !== showing) return;
    lastEnd = ended;
    renderSessions(attempts.filter((a) => !a.variant?.startsWith("warmup:")));
}
setInterval(() => refreshSessions().catch((e) => console.error(e)), 60e3);
document.addEventListener("visibilitychange", () => refreshSessions().catch((e) => console.error(e)));

// ------------------------------------------------------------------ studying together
// "Studied together" is saved in the study_notes table (db/003_study_notes.sql): kind 'studied', ref = question id.
// It also leaves a 'retry' note for the skill: the child's next sessions ask that skill in their first 3
// questions, until it was answered right on two different days (practice.js, smart.js studiedProgress). Undo sets done_at.
let sqlFn = null;
async function sql() {
    if (!sqlFn) {
        const m = await import("https://cdn.jsdelivr.net/npm/@neondatabase/serverless@1.2.0/+esm");
        sqlFn = m.neon(secrets.db, { disableWarningInBrowsers: true });
    }
    return sqlFn;
}
/** The refs of one kind of open note ('studied', 'removed') of a child. */
async function notesSet(profileId, kind) {
    const db = await sql();
    const rows = await db`select ref from study_notes where profile_id = ${profileId} and kind = ${kind} and done_at is null`;
    return new Set(rows.map((r) => r.ref));
}

/**
 * One child's questions to study: first try wrong or skipped, newest first, the same question once. Left out: a
 * question the parent removed, and one the child has learned since when its skill is Solid now (checked each time
 * the page loads). A harder question missed on a solid skill stays until a later one was right. learned: a later question of the same skill right on the
 * first try (not a quick guess); studied: marked "Studied together". Either one puts the card under Done.
 */
function studyItems(real, states, studied, removed) {
    const once = new Set();
    return real.filter((a) => !a.correct).reverse()
        .filter((a) => !once.has(a.id) && once.add(a.id))
        .filter((a) => !removed.has(a.id))
        .map((a) => ({
            a, studied: studied.has(a.id),
            learned: real.find((b) => b.gen === a.gen && b.correct && !b.hinted && new Date(b.at) > new Date(a.at)
                && !isGuess(b.difficulty, b.seconds)),
        }))
        .filter(({ a, learned }) => !(learned && status(states.get(a.gen))[0] === "Solid"));
}

/** "Remove" on a card: a 'removed' note, the question no longer shows (in To study together or Done). */
async function removeQuestion(profileId, qid) {
    const db = await sql();
    await db`insert into study_notes (profile_id, kind, ref)
             select ${profileId}, 'removed', ${qid}
             where not exists (select 1 from study_notes where profile_id = ${profileId} and kind = 'removed'
                               and ref = ${qid} and done_at is null)`;
}
async function markStudied(profileId, qid, on) {
    const db = await sql();
    const gen = qid.split("|")[0];
    if (on) {
        await db`insert into study_notes (profile_id, kind, ref)
                 select ${profileId}, 'studied', ${qid}
                 where not exists (select 1 from study_notes where profile_id = ${profileId} and kind = 'studied'
                                   and ref = ${qid} and done_at is null)`;
        await db`insert into study_notes (profile_id, kind, ref)
                 select ${profileId}, 'retry', ${gen}
                 where not exists (select 1 from study_notes where profile_id = ${profileId} and kind = 'retry'
                                   and ref = ${gen} and done_at is null)`;
    } else {
        await db`update study_notes set done_at = now()
                 where profile_id = ${profileId} and kind = 'studied' and ref = ${qid} and done_at is null`;
        // no other question of this skill still marked as studied: nothing to retry any more
        await db`update study_notes set done_at = now()
                 where profile_id = ${profileId} and kind = 'retry' and ref = ${gen} and done_at is null
                   and not exists (select 1 from study_notes s where s.profile_id = ${profileId} and s.kind = 'studied'
                                   and s.done_at is null and split_part(s.ref, '|', 1) = ${gen})`;
    }
}
function countStudy() {
    const open = $("study").querySelectorAll(".mk-card").length, closed = $("studied").children.length;
    $("study-title").textContent = `To study together (${open})`;
    $("studied-title").textContent = `Done (${closed})`;
    $("studied-box").hidden = !closed;
}

function bigger(container, factor) {
    container.querySelectorAll("svg").forEach((s) => {
        const w = parseFloat(s.getAttribute("width")), h = parseFloat(s.getAttribute("height"));
        if (w && h) { s.setAttribute("width", w * factor); s.setAttribute("height", h * factor); }
    });
}

/**
 * One question as the child saw it, to solve together: no answer and no pick shown. Pick an option and
 * "Check", "Show hint" (the hint the child gets), or "Show answer"; then the solution. learned: a later right answer of the same skill.
 */
function studyCard(k, a, g, q, studied, learned) {
    const card = el("div", "kt-card kt-card--padded kt-stack mk-card");
    if (studied || learned) card.dataset.studied = "1";
    const head = el("div", "kt-cluster");
    head.append(el("span", "kt-fw-bold", `${day(a.at)} · ${g ? `${g.label} · ${g.keywords[0] || ""}` : a.gen}`),
        el("span", "kt-badge kt-badge--soft-info", LEVEL_NAME[rungOf(a.gen, a.difficulty, a.harder, a.variant)] || ""));
    if (a.chosen < 0) head.append(el("span", "kt-badge kt-badge--orange", "Skipped"));
    else head.append(el("span", a.second_try ? "kt-badge kt-badge--soft-warning" : "kt-badge kt-badge--soft-danger",
        a.second_try ? "Wrong, then right on the second try" : a.second_try === false ? "Wrong twice" : "Wrong"));
    if (a.hinted && a.chosen >= 0) head.append(el("span", "kt-badge kt-badge--soft-info", "Used a hint"));
    if (learned) head.append(el("span", "kt-badge kt-badge--soft-success", `Got a similar one right on ${day(learned.at)}`));
    card.append(head);
    if (!q) {
        card.append(el("div", "kt-text-secondary", "This question is no longer in the question bank (the generator changed)."));
    } else {
        const t = el("div", "mk-qtext mk-rich"); t.innerHTML = q.text; card.append(t);
        if (q.figure) { const f = el("div", "mk-fig"); f.innerHTML = q.figure; bigger(f, 1.6); card.append(f); }
        if (q.after) { const t2 = el("div", "mk-qtext mk-rich"); t2.innerHTML = q.after; card.append(t2); }
        const row = q.choice_figures || Math.max(...q.choices.map((c) => plain(c).length)) <= 14;
        const opts = el("div", `kt-choices${row ? " kt-choices--row" : ""}`);
        const buttons = [];
        let selected = null, over = false;
        q.choices.forEach((c, i) => {
            const b = el("button", `kt-choice${q.choice_figures ? " kt-choice--stacked" : ""}`);
            b.type = "button";
            b.setAttribute("aria-pressed", "false");
            b.append(el("span", "kt-choice__key", LETTER[i]));
            const lab = el("span", "kt-choice__label");
            if (q.choice_figures) { lab.innerHTML = q.choice_figures[i]; bigger(lab, 1.3); } else lab.innerHTML = c;
            b.append(lab);
            b.onclick = () => {
                if (over || b.disabled) return;
                selected = i;
                buttons.forEach((x, j) => { if (!x.disabled) x.setAttribute("aria-pressed", String(j === i)); });
                check.disabled = false;
            };
            buttons.push(b);
            opts.append(b);
        });
        card.append(opts);
        const note = el("div", "kt-alert");
        note.hidden = true;
        const check = el("button", "kt-btn kt-btn--primary", "Check answer");
        check.type = "button"; check.disabled = true;
        const reveal = el("button", "kt-btn kt-ml-auto", "Show answer");
        reveal.type = "button";
        const finish = (title, cls) => {
            over = true;
            buttons.forEach((x, j) => { x.disabled = true; if (j === q.answer) x.classList.add("kt-choice--success"); });
            note.className = `kt-alert ${cls}`;
            note.innerHTML = `<div class="kt-alert__title">${title}</div>${q.solution}`;
            note.hidden = false;
            check.hidden = true; reveal.hidden = true;
        };
        check.onclick = () => {
            if (selected === null) return;
            const i = selected;
            selected = null; check.disabled = true;
            if (i === q.answer) return finish("Right!", "kt-alert--success");
            buttons[i].disabled = true;
            buttons[i].classList.add("kt-choice--danger");
            note.className = "kt-alert kt-alert--warning";
            note.innerHTML = `<div class="kt-alert__title">Not quite - try again.</div>`
                + (q.mistakes?.[i] ? `Did you ${q.mistakes[i]}?` : g?.skill ? `Hint: ${g.skill}.` : "");
            note.hidden = false;
        };
        reveal.onclick = () => finish(`The answer is ${LETTER[q.answer]}.`, "kt-alert--info");
        // the same hint the child gets from "Give me a hint" and the first click on Skip (practice.js hintOf)
        const idea = q.key_idea || g?.skill;
        const hint = el("div", "kt-alert kt-alert--info");
        hint.hidden = true;
        hint.innerHTML = `<div class="kt-alert__title">Hint</div>${idea}`;
        const hintBtn = el("button", "kt-btn", "Show hint");
        hintBtn.type = "button";
        hintBtn.onclick = () => { hint.hidden = !hint.hidden; hintBtn.textContent = hint.hidden ? "Show hint" : "Hide hint"; };
        const tools = el("div", "kt-cluster");
        tools.append(check, ...(idea ? [hintBtn] : []), reveal);
        card.append(hint, tools, note);
    }
    const btn = learned ? null : el("button", studied ? "kt-btn" : "kt-btn", studied ? "Undo - study again" : "Studied together");
    if (btn) btn.type = "button";
    if (btn) btn.onclick = async () => {
        btn.disabled = true;
        try {
            await markStudied(k.id, a.id, !card.dataset.studied);
            if (card.dataset.studied) { delete card.dataset.studied; btn.className = "kt-btn"; btn.textContent = "Studied together"; $("study").querySelector(":scope > .kt-text-secondary")?.remove(); $("study").prepend(card); }
            else { card.dataset.studied = "1"; btn.className = "kt-btn"; btn.textContent = "Undo - study again"; $("studied").prepend(card); }
            if (!$("study").children.length) $("study").append(el("div", "kt-text-secondary", "Nothing to study right now."));
            countStudy();
        } catch (e) { alert(`Could not save: ${e.message}`); }
        btn.disabled = false;
    };
    const foot = el("div", "kt-cluster kt-mt-2");
    if (btn) foot.append(btn);                  // learned: done by itself, nothing to undo
    const rm = el("button", "kt-btn kt-btn--ghost kt-ml-auto", "Remove");
    rm.type = "button";
    rm.title = "Take this question off the list for good";
    rm.onclick = async () => {
        rm.disabled = true;
        try {
            await removeQuestion(k.id, a.id);
            card.remove();
            if (!$("study").querySelector(".mk-card")) $("study").replaceChildren(el("div", "kt-text-secondary", "Nothing to study right now."));
            countStudy();
        } catch (e) { rm.disabled = false; alert(`Could not save: ${e.message}`); }
    };
    foot.append(rm);
    card.append(foot);
    return card;
}

// ------------------------------------------------------------------ PDF for both kids
// 20 aligned questions (make_exam.py --plan "...:key@r1,..." through the Generate Practice Exam workflow, like the
// exam website's personal exam), one per skill, never two of the same skill (fewer than 20 when there are fewer
// skills): the skills of both kids' open study questions (most cards first), then the skills under Done, then other
// skills that are not solid for a child, weakest first.
const PDF_KIDS = KIDS.filter((k) => k.id !== "koray"), PDF_COUNT = 20, PDF_NAME = "Deniz and Toprak";

async function pdfSkills() {
    const open = new Map(), done = new Map(), weak = new Map();
    const add = (m, key, v = 1) => m.set(key, (m.get(key) ?? 0) + v);
    for (const k of PDF_KIDS) {
        const attempts = await fetchAttempts(secrets.db, k.id);
        const real = attempts.filter((a) => !a.variant?.startsWith("warmup:"));
        const states = skillStates(attempts);
        const [studied, removed] = await Promise.all([notesSet(k.id, "studied"), notesSet(k.id, "removed")]);
        for (const it of studyItems(real, states, studied, removed)) add(it.studied || it.learned ? done : open, it.a.gen);
        for (const [key, st] of states) if (status(st)[0] !== "Solid") weak.set(key, Math.min(weak.get(key) ?? 1e9, st.missed ? -1 : st.run));
    }
    const known = new Set(index.generators.map((g) => g.key));
    const byCount = (m) => [...m].filter(([key]) => known.has(key)).sort((x, y) => y[1] - x[1]).map(([key]) => key);
    const first = byCount(open);
    const then = byCount(done).filter((key) => !open.has(key));
    const rest = [...weak].filter(([key]) => known.has(key) && !open.has(key) && !done.has(key))
        .sort((x, y) => x[1] - y[1]).map(([key]) => key);
    return [...first, ...then, ...rest].slice(0, PDF_COUNT);       // one question per skill: fewer if fewer skills
}

let pdfUrl = null, pdfRunning = false;
async function makeStudyPdf() {
    if (pdfRunning) return;
    const say = (t) => { $("pdf-status").textContent = t; };
    const gh = async (path, opts = {}) => {
        const r = await fetch(`https://api.github.com/repos/${cfg.repo}${path}`, {
            ...opts, cache: "no-store",
            headers: { Authorization: `Bearer ${secrets.github}`, Accept: "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28", ...(opts.headers || {}) },
        });
        if (!r.ok) throw new Error(`GitHub answered ${r.status}: ${(await r.text()).slice(0, 200)}`);
        return r;
    };
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const examNames = async () => (await (await gh("/contents/output/exams")).json()).map((f) => f.name).filter((n) => n.endsWith(".pdf"));
    pdfRunning = true;
    $("pdf-make").disabled = true;
    $("pdf-error").hidden = true;
    $("pdf-done").hidden = true;
    const t0 = Date.now(), secs = () => Math.round((Date.now() - t0) / 1000);
    try {
        if (!secrets.github) throw new Error("The unlocked secrets have no GitHub token.");
        if (!cfg) cfg = await fetch("questions.json", { cache: "no-store" }).then((r) => r.json());
        say("Picking the questions…");
        const keys = await pdfSkills();
        if (!keys.length) throw new Error("There is nothing to study and no skill that is not solid yet.");
        const items = keys.map((key) => `${key}@r1`).join(",");          // r1 = aligned with the contest question
        say("Asking GitHub to start…");
        const before = new Set(await examNames());
        const lastRun = (await (await gh(`/actions/workflows/${cfg.workflow}/runs?per_page=1`)).json()).workflow_runs[0]?.id ?? 0;
        await gh(`/actions/workflows/${cfg.workflow}/dispatches`, {
            method: "POST",
            body: JSON.stringify({ ref: "main", inputs: { questions: String(PDF_COUNT), harder: "false", one_each: "false",
                website: `plan:${PDF_NAME}:${items}` } }),
        });
        let run = null;
        while (!run) {
            if (secs() > 90) throw new Error("GitHub did not start the run. Try again in a minute.");
            await sleep(3000);
            say(`Waiting for GitHub to start… (${secs()} s)`);
            const r = await gh(`/actions/workflows/${cfg.workflow}/runs?event=workflow_dispatch&per_page=5`);
            run = (await r.json()).workflow_runs.filter((x) => x.id > lastRun).pop() || null;
        }
        while (run.status !== "completed") {
            if (secs() > 600) throw new Error("This is taking too long. Check the run on GitHub.");
            say(`Making the PDF… (${secs()} s, usually about a minute)`);
            await sleep(4000);
            run = await (await gh(`/actions/runs/${run.id}`)).json();
        }
        if (run.conclusion !== "success") throw new Error(`The run ended with "${run.conclusion}": ${run.html_url}`);
        say("Fetching the PDF…");
        let name = null;
        for (let i = 0; i < 10 && !name; i++) {
            name = (await examNames()).filter((n) => !before.has(n)).sort().pop() || null;
            if (!name) await sleep(2000);
        }
        if (!name) throw new Error("The run finished, but no new PDF showed up in output/exams.");
        const pdf = await gh(`/contents/output/exams/${name}`, { headers: { Accept: "application/vnd.github.raw" } });
        if (pdfUrl) URL.revokeObjectURL(pdfUrl);
        pdfUrl = URL.createObjectURL(new Blob([await pdf.arrayBuffer()], { type: "application/pdf" }));
        $("pdf-open").href = pdfUrl;
        $("pdf-save").href = pdfUrl;
        $("pdf-save").download = `study-together-${name}`;
        $("pdf-done").hidden = false;
        say(`${name} is ready: ${keys.length} questions (${secs()} s).`);
    } catch (e) {
        say("");
        $("pdf-error").textContent = e.message;
        $("pdf-error").hidden = false;
    } finally {
        pdfRunning = false;
        $("pdf-make").disabled = false;
    }
}
$("pdf-make").onclick = () => makeStudyPdf();

function start(s) {
    secrets = s;
    $("lock").hidden = true;
    $("view").hidden = false;
    const nav = $("kids");
    for (const k of KIDS) {
        const b = el("button", "kt-nav__link", k.name);
        b.type = "button";
        b.dataset.id = k.id;
        b.onclick = () => show(k).catch(fail);
        nav.append(b);
    }
    show(kid).catch(fail);
}
function fail(e) {
    $("loading").hidden = true;
    $("content").hidden = true;
    const a = el("div", "kt-alert kt-alert--danger", `Could not load: ${e.message}`);
    $("view").append(a);
}

$("lock-form").onsubmit = async (e) => {
    e.preventDefault();
    $("lock-error").hidden = true;
    try {
        const s = await Secrets.unlock($("lock-password").value);
        if (!s.db) throw new Error("The locked file has no database yet.");
        if ($("lock-remember").checked) Secrets.save(s);
        start(s);
    } catch (x) {
        $("lock-error").textContent = x.message;
        $("lock-error").hidden = false;
    }
};

fetch("bank/index.json", { cache: "no-store" }).then((r) => r.json()).then((j) => {
    index = j;
    setRungs(index.generators);
    const s = Secrets.saved();
    if (s?.db) start(s); else { $("lock").hidden = false; $("lock-password").focus(); }
});

// Session page (session.html?kid=<profile>&from=<ms>, opened from the parent view's Sessions table): every
// question of one practice session, newest first, as the child saw it, with the first pick, the right answer,
// the mistake label and the solution. A session that is still going on is reloaded every minute.
"use strict";

const $ = (id) => document.getElementById(id);
const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
};
const KIDS = { deniz: "Deniz", toprak: "Toprak", koray: "Koray (test)" };
const LETTER = "ABCDE";
// The same as the parent view: answers less than SESSION_GAP apart are one session, "now" if under LIVE_GAP old
// and Stop was not pressed after it.
const SESSION_GAP = 30 * 60e3, LIVE_GAP = 10 * 60e3;
const params = new URLSearchParams(location.search);
const kidId = params.get("kid"), from = Number(params.get("from"));

let secrets = null, index = null, shown = 0;
const banks = new Map();
const bankFor = (g) => {
    if (!banks.has(g.key)) banks.set(g.key, fetch(g.file).then((r) => r.json()));
    return banks.get(g.key);
};
const day = (t) => new Date(t).toLocaleDateString(undefined, { month: "short", day: "numeric" });
const clock = (t) => new Date(t).toLocaleTimeString(undefined, { hour: "numeric", minute: "2-digit" });
const plain = (html) => { const d = el("div"); d.innerHTML = html.replace(/<\/(p|li)>|<br\s*\/?>/gi, " $&"); return d.textContent.replace(/\s+/g, " ").trim(); };

/** The answers of the session that starts at `from` (grouped like the parent view). */
async function sessionAnswers() {
    const all = (await fetchAttempts(secrets.db, kidId)).filter((a) => !a.variant?.startsWith("warmup:"));
    let cur = null;
    for (const a of all) {
        const t = new Date(a.at).getTime();
        if (cur && t - new Date(cur.at(-1).at).getTime() < SESSION_GAP) { cur.push(a); continue; }
        if (cur && new Date(cur[0].at).getTime() === from) return cur;
        cur = [a];
    }
    return cur && new Date(cur[0].at).getTime() === from ? cur : null;
}

/** One answered question, read-only: what the child picked first, the right answer, the solution. */
function answerCard(a, g, q) {
    const card = el("div", "kt-card kt-card--padded kt-stack");
    const head = el("div", "kt-cluster");
    head.append(el("span", "kt-fw-bold", `${clock(a.at)} · ${g ? `${g.label} · ${g.keywords[0] || ""}` : a.gen}`),
        el("span", "kt-badge kt-badge--soft-info", RUNG_NAMES[rungOf(a.gen, a.difficulty, a.harder, a.variant)] || ""));
    const [label, cls] = a.chosen < 0 ? ["Skipped", "kt-badge--orange"]
        : a.correct ? ["Right", "kt-badge--soft-success"]
        : a.second_try ? ["Wrong, then right on the second try", "kt-badge--soft-warning"]
        : a.second_try === false ? ["Wrong twice", "kt-badge--soft-danger"] : ["Wrong", "kt-badge--soft-danger"];
    head.append(el("span", `kt-badge ${cls}`, label));
    if (a.hinted && a.chosen >= 0) head.append(el("span", "kt-badge kt-badge--soft-info", "Used a hint"));   // a skip always shows it
    if (a.seconds != null) head.append(el("span", "kt-text-secondary", `${a.seconds} s`));
    card.append(head);
    if (!q) {
        card.append(el("div", "kt-text-secondary", "This question is no longer in the question bank (the generator changed)."));
        return card;
    }
    const t = el("div", "mk-qtext mk-rich"); t.innerHTML = q.text; card.append(t);
    if (q.figure) { const f = el("div", "mk-fig"); f.innerHTML = q.figure; card.append(f); }
    if (q.after) { const t2 = el("div", "mk-qtext mk-rich"); t2.innerHTML = q.after; card.append(t2); }
    const row = q.choice_figures || Math.max(...q.choices.map((c) => plain(c).length)) <= 14;
    const opts = el("div", `kt-choices${row ? " kt-choices--row" : ""}`);
    q.choices.forEach((c, i) => {
        const b = el("button", `kt-choice${q.choice_figures ? " kt-choice--stacked" : ""}`);
        b.type = "button"; b.disabled = true;
        if (i === q.answer) b.classList.add("kt-choice--success");
        else if (i === a.chosen) b.classList.add("kt-choice--danger");
        b.append(el("span", "kt-choice__key", LETTER[i]));
        const lab = el("span", "kt-choice__label");
        lab.innerHTML = q.choice_figures ? q.choice_figures[i] : c;
        b.append(lab);
        opts.append(b);
    });
    card.append(opts);
    if (a.chosen >= 0 && a.chosen !== q.answer) {
        const why = q.mistakes?.[a.chosen];
        card.append(el("div", "kt-text-secondary",
            `First pick ${LETTER[a.chosen]}${why ? ` - the answer you get if you ${why}` : ""}.`));
    }
    const sol = el("details");
    sol.append(el("summary", null, "Solution"));
    const st = el("div", "mk-rich kt-mt-2"); st.innerHTML = q.solution; sol.append(st);
    card.append(sol);
    return card;
}

async function render() {
    const s = await sessionAnswers();
    $("loading").hidden = true;
    $("content").hidden = false;
    if (!s) {
        $("answers").replaceChildren(el("div", "kt-text-secondary", "This session was not found."));
        return;
    }
    const lastEnd = await fetchLastEnd(secrets.db, kidId);     // Stop pressed after the last answer: not "now"
    const first = new Date(s[0].at), end = new Date(s.at(-1).at);
    const live = Date.now() - end < LIVE_GAP && lastEnd < end.getTime();
    $("title").textContent = `${KIDS[kidId] || kidId} · ${day(first)}`;
    document.title = `${KIDS[kidId] || kidId} · ${day(first)} · Session`;
    const sub = $("subtitle");
    sub.replaceChildren(document.createTextNode(`${clock(first)} - ${clock(end)} `));
    if (live) sub.append(el("span", "kt-badge kt-badge--soft-success", "now"));
    const n = (f) => s.filter(f).length;
    const sum = $("summary");
    sum.innerHTML = "";
    for (const [label, v] of [["Questions", s.length], ["Right first try", n((a) => a.correct)],
        ["Right second try", n((a) => !a.correct && a.second_try)],
        ["Wrong", n((a) => !a.correct && !a.second_try && a.chosen >= 0)], ["Skipped", n((a) => a.chosen < 0)]]) {
        const st = el("div", "kt-stat");
        st.append(el("div", "kt-stat__value", String(v)), el("div", "kt-stat__label", label));
        sum.append(st);
    }
    // only the new answers are added on top, so an open solution stays open
    const fresh = s.slice(shown).reverse();
    shown = s.length;
    const cards = await Promise.all(fresh.map(async (a) => {
        const g = index.generators.find((x) => x.key === a.gen);
        const q = g ? (await bankFor(g)).find((x) => x.id === a.id) : null;
        return answerCard(a, g, q);
    }));
    $("answers").prepend(...cards);
    return live;
}

function fail(e) {
    $("loading").hidden = true;
    $("view").append(el("div", "kt-alert kt-alert--danger", `Could not load: ${e.message}`));
}

function start(s) {
    secrets = s;
    $("lock").hidden = true;
    $("view").hidden = false;
    render().then((live) => {
        if (!live) return;
        const timer = setInterval(() => {
            if (document.hidden) return;
            render().then((still) => { if (!still) clearInterval(timer); }).catch((e) => console.error(e));
        }, 60e3);
    }).catch(fail);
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

// The kids' practice results, for /more-questions. Reads only; prints, never writes a file.
//     MK_PASSWORD='<site password>' node .claude/skills/more-questions/results.mjs
// Uses the site's own scoring (site/smart.js) and the live question index.
import { readFileSync } from "node:fs";

const root = new URL("../../../", import.meta.url);
const file = (p) => readFileSync(new URL(p, root), "utf8");
const fail = (m) => { console.error(m); process.exit(1); };
if (!process.env.MK_PASSWORD) fail("Set MK_PASSWORD to the site password.");

const box = JSON.parse(file("site/token.json")), b64 = (s) => Buffer.from(s, "base64");
const base = await crypto.subtle.importKey("raw", new TextEncoder().encode(process.env.MK_PASSWORD), "PBKDF2", false, ["deriveKey"]);
const key = await crypto.subtle.deriveKey({ name: "PBKDF2", hash: "SHA-256", salt: b64(box.salt), iterations: box.iter },
    base, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
const plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(box.iv) }, key, b64(box.data)).catch(() => fail("Wrong password."));
const { db } = JSON.parse(new TextDecoder().decode(plain));

async function select(query) {
    const r = await fetch(`https://${new URL(db).hostname}/sql`, {
        method: "POST", headers: { "Neon-Connection-String": db, "Neon-Batch-Read-Only": "true" },
        body: JSON.stringify({ queries: [{ query, params: [] }] }),
    });
    if (!r.ok) fail(`Database error ${r.status}`);
    return (await r.json()).results[0].rows;
}
const attempts = await select(`select a.profile_id, a.question_id as id, a.gen, a.variant, a.difficulty, a.harder, a.correct,
    a.seconds, a.created_at as at, exists (select 1 from study_notes n where n.profile_id = a.profile_id and n.kind = 'hint'
    and n.ref = a.question_id and n.created_at = a.created_at) as hinted from attempts a order by a.created_at, a.id`);

const live = await fetch("https://koraytugay.github.io/math-kang-claude/bank/index.json");
if (!live.ok) fail(`Question index: ${live.status}`);
const gens = (await live.json()).generators, byKey = new Map(gens.map((g) => [g.key, g]));
const smart = new Function(file("site/smart.js") + "\nreturn { skillStates, setRungs, rungOf };")();
smart.setRungs(gens);

const name = (g) => `${g.contest}, ${g.level}, ${g.label.split(" ").at(-1)}: ${g.keywords[0]}`;
const kids = ["deniz", "toprak"], states = {};
for (const kid of kids) {
    const mine = attempts.filter((a) => a.profile_id === kid && byKey.has(a.gen) && !a.variant.startsWith("warmup:"));
    const st = states[kid] = smart.skillStates(mine);
    const show = (g) => { const s = st.get(g.key); return s ? `${s.status} (${s.rights} right, ${s.wrongs} wrong)` : "not tried yet"; };
    const counts = {};
    for (const g of gens) { const s = st.get(g.key)?.status || "not tried yet"; counts[s] = (counts[s] || 0) + 1; }
    console.log(`\n== ${kid}: ${mine.length} answers, last ${String(mine.at(-1)?.at).slice(0, 10)}`, counts);
    const topics = {};
    for (const a of mine) if (smart.rungOf(a.gen, a.difficulty, a.harder, a.variant) >= 1)
        for (const t of byKey.get(a.gen).topics) (topics[t] ||= []).push(a.correct);
    console.log("Right first try at contest level or harder, weakest first (12+ answers):");
    console.log("  " + Object.entries(topics).filter(([, v]) => v.length >= 12)
        .map(([t, v]) => [t, Math.round(100 * v.filter(Boolean).length / v.length), v.length]).sort((a, b) => a[1] - b[1])
        .map(([t, p, n]) => `${t} ${p}% of ${n}`).join(", "));
    console.log("Needs work or getting there:");
    for (const g of gens) if (st.has(g.key) && !st.get(g.key).solid) console.log(`  ${name(g)} - ${show(g)}`);
    const guessed = gens.filter((g) => g.guessed);
    if (guessed.length) console.log("Guessed skills:");
    for (const g of guessed) console.log(`  ${name(g)} - ${show(g)}`);
}
console.log(`\nNot tried yet by both: ${gens.filter((g) => kids.every((k) => !states[k].has(g.key))).length} of ${gens.length} skills`);

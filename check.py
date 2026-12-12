#!/usr/bin/env python3
"""Coverage report + self-test for all generators.

    python check.py                    # coverage table + stress test (full for new/changed generators)
    python check.py --all              # full stress test of every generator
    python check.py --preview y2002_q06  # PDF showing every variant of one generator, for review
"""
from __future__ import annotations

import argparse
import random
import re
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

try:
    import reportlab  # noqa: F401
except ImportError:
    sys.exit("reportlab is not installed. One-time setup (in this folder):\n"
             "    python3 -m venv .venv\n"
             "    .venv/bin/pip install -r requirements.txt\n"
             "then run:  .venv/bin/python " + Path(sys.argv[0]).name + " ...")

from kangaroo.registry import load_generators, read_pool  # noqa: E402
from kangaroo.render import build_pdf  # noqa: E402


QUICK_RUNS = 20     # unchanged generators: they passed the full run when they were committed

_GENS = None


def _gens():
    global _GENS
    if _GENS is None:
        _GENS = load_generators()
    return _GENS


def _stress_task(task) -> list[str]:
    """One piece of the stress test, run in a worker process: (key, variant or None, harder, runs).
    A variant is generated `runs` times; variant None = the warm-ups and teach page."""
    key, vname, harder, runs = task
    gen = _gens()[key]
    try:
        if vname is None:
            for w in gen.warmups:
                for i in range(runs):
                    try:
                        q = gen.make_warmup(w, random.Random(i * 7919))
                        if q.check is None:
                            raise ValueError("no answer check (set Question.check)")
                    except Exception as e:  # noqa: BLE001
                        return [f"warm-up {w.__name__} seed={i}: {e!r}"]
            gen.teach()
            return []
        for i in range(runs):
            rng = random.Random(i * 7919 + harder)
            try:
                q = gen.generate(rng, harder=harder, only_variant=vname)
                if q.check is None:
                    raise ValueError("no answer check (set Question.check)")
            except Exception as e:  # noqa: BLE001
                return [f"{vname} harder={harder} seed={i}: {e!r}"]
        return []
    except Exception:  # noqa: BLE001
        return [traceback.format_exc()]


def stress_all(gens, keys, runs_of) -> dict:
    """Stress-test the generators `keys` on every core: {key: [errors]}. Every variant is generated
    runs_of[key] times (normal and harder); validate() runs each answer check. Same seeds as before."""
    from concurrent.futures import ProcessPoolExecutor
    tasks = []
    for key in keys:
        g = gens[key]
        tasks += [(key, v.__name__, h, runs_of[key]) for v in g.variants for h in (False, True)]
        tasks.append((key, None, False, runs_of[key]))
    errors = {key: [] for key in keys}
    # the slow puzzle-searching variants first, so no core is left with one long task at the end
    order = sorted(tasks, key=lambda t: -runs_of[t[0]])
    with ProcessPoolExecutor() as pool:
        for task, errs in zip(order, pool.map(_stress_task, order, chunksize=1)):
            errors[task[0]] += errs
    return errors


def changed_files(new: bool = True) -> set[str] | None:
    """Files that differ from the last commit (staged, unstaged or, with new=True, new), or None without git."""
    import subprocess
    try:
        out = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    return {line[3:].split(" -> ")[-1].strip('"') for line in out.splitlines()
            if new or line[:2] not in ("??", "A ")}


def preview(gen, per_variant: int = 2) -> Path:
    qs = []
    rng = random.Random(1)
    for v in gen.variants:
        for k in range(per_variant):
            qs.append(gen.generate(rng, harder=(k % 2 == 1), only_variant=v.__name__))
    qs.sort(key=lambda q: q.difficulty)
    warm = [gen.make_warmup(w, rng) for w in gen.warmups]
    out = ROOT / "output" / "previews" / f"{gen.key}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    build_pdf(qs, str(out), title=f"Preview: {gen.key} (v{gen.meta.get('version', 1)})",
              subtitle=gen.meta.get("skill", ""), teach=gen.teach(), warmups=warm)
    print(f"Wrote {out}")
    return out


CONTESTS = {"set-03": ("canada", "Canada Math Kangaroo"), "set-01": ("austria", "Austrian Kangaroo"),
            "set-02": ("ikmc", "International Kangaroo (IKMC)")}
WORKFLOW = ROOT / ".github" / "workflows" / "generate-exam.yml"


def _contests(gens, pool):
    """[(set, year, level, [generators])] in pool order."""
    out = {}
    for key in pool:
        g = gens.get(key)
        if not g:
            continue
        set_, _, level, name = key.split("/")[:4] if key.count("/") >= 3 else (key.split("/")[0], "", "", key)
        year = Path(key).name[1:5]
        out.setdefault((set_, year, level), []).append(g)
    return [(s, y, l, gs) for (s, y, l), gs in out.items()]


def _level(level: str) -> str:
    m = re.match(r"(?:Grade|Class)_0?(\d+)-0?(\d+)(?:_(\w+))?", level)
    if not m:
        return level
    return (f"{m.group(3)} " if m.group(3) else "") + f"Grade {m.group(1)}-{m.group(2)}"


def catalog(gens) -> None:
    """Write QUESTIONS.md and the contest checkboxes of the exam workflow from the pool + keywords."""
    pool = read_pool()
    contests = _contests(gens, pool)
    lines = ["# Practice questions",
             "",
             "Made by `python check.py --catalog` from `question-pool.txt` and the generators' keywords.",
             "",
             "**Pick questions** with `python make_exam.py --from \"...\"`: type keywords or question names",
             "separated by commas, e.g. `cube counting, hiding digits, 2024 Q19`.",
             "A part of a keyword is enough (`cube` finds every cube question). Topics like `patterns` work too.",
             ""]
    for set_, year, level, gs in contests:
        cid, cname = CONTESTS.get(set_, (set_.replace("-", "_"), set_))
        lines += [f"## {cname} {year}, {_level(level)}", "",
                  "| Question | Keywords | What it practises | Preview |", "|---|---|---|---|"]
        for g in gs:
            q = f"{year} Q{int(Path(g.key).name[7:9])}"
            kws = ", ".join(g.meta.get("keywords", []))
            prev = f"[PDF](output/previews/{g.key}.pdf)"
            lines.append(f"| {q} | {kws} | {g.meta.get('skill', '')} | {prev} |")
        lines.append("")
    (ROOT / "QUESTIONS.md").write_text("\n".join(lines))
    print(f"Wrote {ROOT / 'QUESTIONS.md'}")

    inputs, picks = [], []
    for set_, year, level, gs in contests:
        cid, cname = CONTESTS.get(set_, (set_.replace("-", "_"), set_))
        kws = ", ".join(g.meta.get("keywords", ["?"])[0] for g in gs)
        desc = f"{cname} {year}, {_level(level)}: {kws}".replace("'", "")
        inputs += [f"      {cid}_{year}:", f"        description: '{desc}'", "        type: boolean",
                   "        default: false"]
        picks.append(f'          if [ "${{{{ inputs.{cid}_{year} }}}}" = "true" ]; then SOURCES+=("{set_}/{year}"); fi')
    wf = WORKFLOW.read_text()
    for tag, body in (("contests", inputs), ("contest-sources", picks)):
        start, end = f"# BEGIN {tag}", f"# END {tag}"
        i, j = wf.index(start), wf.index(end)
        i = wf.index("\n", i) + 1
        j = wf.rindex("\n", 0, j) + 1
        wf = wf[:i] + "\n".join(body) + "\n" + wf[j:]
    WORKFLOW.write_text(wf)
    print(f"Updated the contest checkboxes in {WORKFLOW.relative_to(ROOT)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", metavar="KEY", help="Preview one generator (e.g. y2002_q06)")
    ap.add_argument("--preview-all", action="store_true", help="Re-generate previews for all generators")
    ap.add_argument("--runs", type=int, default=200, help="rounds per variant for new or changed generators")
    ap.add_argument("--all", action="store_true",
                    help="full rounds for every generator (default: only new/changed ones, or all after a "
                         "kangaroo/ change; the others get a quick %d)" % QUICK_RUNS)
    ap.add_argument("--rungs", action="store_true",
                    help="Easier / aligned / harder variants per skill (practice needs 2+ aligned ones)")
    ap.add_argument("--catalog", action="store_true",
                    help="Write QUESTIONS.md and the exam workflow's contest checkboxes from the pool")
    args = ap.parse_args()
    gens = load_generators()

    if args.catalog:
        catalog(gens)
        return

    if args.rungs:
        print(f"{'generator':<52} {'rated':<6} {'easier':>6} {'aligned':>8} {'harder':>7}")
        for key in read_pool():
            g = gens.get(key)
            if not g:
                continue
            c = g.rung_variants()
            gap = "  <- needs more aligned variants" if c["aligned"] < 2 else ""
            print(f"{key:<52} {'yes' if g.meta.get('rungs') else 'by part':<6} {c['easier']:>6} {c['aligned']:>8} "
                  f"{c['harder']:>7}{gap}")
        return

    if args.preview_all:
        print(f"Generating previews for all {len(gens)} generators...")
        for g in gens.values():
            preview(g)
        return

    if args.preview:
        preview(gens[args.preview])
        return

    pool = read_pool()
    print(f"{'pool question':<45} {'generator':<10} {'ver':<4} {'variants':<9} self-test")
    print("-" * 85)
    bad = 0
    changed = changed_files()
    edited = changed_files(new=False)       # a brand-new kangaroo/ file only reaches the new generators using it
    lib = changed is None or any(f.startswith("kangaroo/") or f == "check.py" for f in edited)
    full = {key for key in pool if key in gens and
            (args.all or lib or f"generators/{key}.py" in changed)}
    runs_of = {key: (args.runs if key in full else min(QUICK_RUNS, args.runs)) for key in pool if key in gens}
    why = ("--all" if args.all else "kangaroo/ or check.py changed" if lib else
           f"{len(full)} new or changed generator(s)")
    print(f"Stress test: {args.runs} rounds for {len(full)} generator(s) ({why}), "
          f"{QUICK_RUNS} for the {len(runs_of) - len(full)} unchanged ones.")
    errors = stress_all(gens, list(runs_of), runs_of)
    for key in pool:
        g = gens.get(key)
        if not g:
            print(f"{key:<45} {'MISSING':<10}")
            continue
        errs = errors[key][:6]
        bad += bool(errs)
        status = ("ok" if not errs else f"FAIL ({len(errs)})") + ("" if key in full else " (quick)")
        print(f"{key:<45} {'yes':<10} {g.meta.get('version', 1):<4} {len(g.variants):<9} {status}")
        for e in errs:
            print("      " + e)
    # Every pool question has its own sticker on the website (META["sticker"] = (emoji, name)), names unique.
    names = {}
    for key in pool:
        st = gens[key].meta.get("sticker") if key in gens else None
        if key in gens and not (isinstance(st, tuple) and len(st) == 2 and all(st)):
            print(f"NO STICKER: {key} needs META[\"sticker\"] = (\"<emoji>\", \"<name>\")")
            bad += 1
        elif st:
            names.setdefault(st[1], []).append(key)
    for name, keys in names.items():
        if len(keys) > 1:
            print(f"SAME STICKER NAME \"{name}\": {', '.join(keys)}")
            bad += 1
    # The website tracks earned stickers by name: a skill sticker must not reuse a fixed one from stickers.js
    # (it would show as earned at once), and no emoji twice.
    fixed = re.findall(r'\["([^"]+)", "([^"]+)", "', (ROOT / "site" / "stickers.js").read_text())
    fixed_names, fixed_emoji = {n for _, n in fixed}, {e for e, _ in fixed}
    emoji = {}
    for key in pool:
        st = gens[key].meta.get("sticker") if key in gens else None
        if not (isinstance(st, tuple) and len(st) == 2 and all(st)):
            continue
        if st[1] in fixed_names or st[0] in fixed_emoji:
            print(f"STICKER CLASH: {key} {st} is already a sticker in site/stickers.js")
            bad += 1
        emoji.setdefault(st[0], []).append(key)
    for e, keys in emoji.items():
        if len(keys) > 1:
            print(f"SAME STICKER EMOJI {e}: {', '.join(keys)}")
            bad += 1
    for key in pool:                       # validates META["rungs"] (raises on a wrong word)
        if key in gens:
            c = gens[key].rung_variants()
            if "05-06" in key and c["harder"]:    # the kids are in grade 4: Grade 5-6 skills top out at aligned
                print(f"GRADE 5-6 HARDER: {key} has {c['harder']} variant(s) on the harder rung; rate every step "
                      "easier or aligned (META[\"rungs\"], python check.py --rungs)")
                bad += 1
            if c["aligned"] < 2:
                print(f"note: {key} has {c['aligned']} aligned variant(s); practice runs out of fresh aligned questions "
                      "(python check.py --rungs)")
    first = {}
    for key in pool:
        if key in gens and gens[key].meta.get("keywords"):
            first.setdefault(gens[key].meta["keywords"][0], []).append(key)
    for kw, keys in first.items():
        if len(keys) > 1:
            print(f"note: same first keyword \"{kw}\" (shown to the kids and in the exam form): {', '.join(keys)}")
    extra = [k for k in gens if k not in pool]
    done = sum(k in gens for k in pool)
    print("-" * 85)
    print(f"Coverage: {done}/{len(pool)} pool questions have generators. Failing: {bad}.")
    if extra:
        print(f"Generators not in the pool (unused): {', '.join(extra)}")


if __name__ == "__main__":
    main()

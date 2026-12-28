#!/usr/bin/env python3
"""Export the question bank for the practice page into _site/bank/ (run after site/build.py).

    python site/bank.py               # BANK_SEEDS=20 seeds per variant, normal + harder

Every generator x variant x seed (normal and harder) becomes one question with its figures as inline SVG.
The id "<generator>|<variant>|<seed>|h0/h1" always rebuilds the same question. generate() runs
Question.validate(), so every exported answer has passed the generator's independent answer check.

The generators run on every core, and finished questions are kept in .bank-cache/ (the Publish workflow saves
it between runs): a generator is only run again when something its questions depend on has changed, see
fingerprint(). Delete .bank-cache/ to rebuild everything.

    _site/bank/index.json            the skills: key, label, contest, keywords, skill, topics, file, count
    _site/bank/<key with __>.json    the questions of one generator
    _site/bank/<key>.teach.json      its "How to think about it" page, when the generator has teach()
    _site/bank/<key>.warmup.json     its @warmup questions (id "<key>|warmup:<name>|<seed>|h0")
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import random
import re
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from importlib import metadata
from pathlib import Path

from reportlab.graphics import renderSVG

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from check import CONTESTS, _contests, _level  # noqa: E402
from kangaroo import layout  # noqa: E402
from kangaroo.registry import RUNG_NAMES, load_generators, read_pool  # noqa: E402

OUT = ROOT / "_site" / "bank"
SEEDS = int(os.environ.get("BANK_SEEDS", "20"))
CACHE = ROOT / ".bank-cache"


def svg(drawing) -> str | None:
    """A reportlab Drawing as inline SVG (no XML header), scaled by CSS."""
    if drawing is None:
        return None
    s = renderSVG.drawToString(drawing)
    s = s[s.index("<svg"):]
    s = re.sub(r"\s+", " ", s)
    # reportlab rounds the viewBox and the flip down to whole points and clips to the drawing with a
    # shared id="clip" (several figures on one page then use the first one's box): figures lost a sliver
    # at the edges. Use the exact size, no clip, and a little room for strokes on the border.
    w, h, pad = float(drawing.width), float(drawing.height), 2.0
    s = re.sub(r"<clipPath id=\"clip\">.*?</clipPath>", "", s, count=1)
    s = s.replace(' style="clip-path: url(#clip)"', "", 1)
    s = re.sub(r"transform=\"scale\(1,-1\) translate\(0,-[\d.]+\)\"", f'transform="scale(1,-1) translate(0,-{h:g})"', s, count=1)
    s = re.sub(r"<svg width=\"[\d.]+\" height=\"[\d.]+\"", f'<svg width="{w + 2 * pad:g}" height="{h + 2 * pad:g}"', s, count=1)
    s = re.sub(r"viewBox=\"[^\"]*\"", f'viewBox="{-pad:g} {-pad:g} {w + 2 * pad:g} {h + 2 * pad:g}"', s, count=1)
    return s


def export(g) -> list[dict]:
    out, seen = [], set()
    for v in g.variants:
        for harder in (False, True):
            for seed in range(SEEDS):
                qid = f"{g.key}|{v.__name__}|{seed}|h{int(harder)}"
                q = g.generate(random.Random(zlib.crc32(qid.encode())), harder=harder, only_variant=v.__name__)
                # the pictures count too: in picture questions the text and options are the same every time
                sig = (q.text, q.after_figure, tuple(q.choices), svg(q.figure), tuple(map(svg, q.choice_figures or [])))
                if sig in seen:
                    continue
                seen.add(sig)
                out.append({
                    "id": qid, "variant": v.__name__, "harder": harder, "difficulty": q.difficulty,
                    "text": layout.html(q.text, not q.after_figure), "after": layout.html(q.after_figure or "", False), "figure": svg(q.figure),
                    "choices": q.choices,
                    "choice_figures": [svg(d) for d in q.choice_figures] if q.choice_figures else None,
                    "answer": q.answer, "solution": q.solution,
                    "mistakes": {str(i): t for i, t in q.meta.get("mistakes", {}).items()} or None,
                    "key_idea": q.key_idea or None,
                    **({"animation": q.animation} if q.animation else {}),
                })
    return out


def warmups(g) -> list[dict]:
    out, seen = [], set()
    for w in g.warmups:
        for seed in range(10):
            qid = f"{g.key}|warmup:{w.__name__}|{seed}|h0"
            q = g.make_warmup(w, random.Random(zlib.crc32(qid.encode())))
            sig = (q.text, q.after_figure, tuple(q.choices))
            if sig in seen:
                continue
            seen.add(sig)
            out.append({"id": qid, "variant": f"warmup:{w.__name__}", "harder": False, "difficulty": 1,
                        "text": layout.html(q.text, not q.after_figure), "after": layout.html(q.after_figure or "", False), "figure": svg(q.figure),
                        "choices": q.choices,
                        "choice_figures": [svg(d) for d in q.choice_figures] if q.choice_figures else None,
                        "answer": q.answer, "solution": q.solution})
    return out


def teach(g) -> list[dict]:
    """teach() items (see render._teach) as JSON: {"p"}, {"h"}, {"li"}, {"tip"}, {"table": rows}, {"svg"}."""
    out = []
    for it in g.teach():
        if isinstance(it, str):
            out.append({"p": it})
        elif isinstance(it, tuple) and it[0] in ("h", "tip"):
            out.append({it[0]: it[1]})
        elif isinstance(it, tuple) and it[0] == "-":
            out.append({"li": it[1]})
        elif isinstance(it, tuple) and it[0] == "table":
            out.append({"table": [[str(c) for c in row] for row in it[1]]})
        else:
            out.append({"svg": svg(it)})
    return out


def added_ms(g) -> int:
    """When the generator was added to the repo (first commit of its file), in ms; now if unknown."""
    path = ROOT / "generators" / f"{g.key}.py"
    try:
        out = subprocess.run(["git", "log", "--diff-filter=A", "--follow", "--format=%at", "--", str(path)],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
        return int(out[-1]) * 1000 if out else 0
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return 0


# ------------------------------------------------------------------ run each generator, or reuse its questions
def shared_fingerprint() -> str:
    """Everything the questions of ALL generators depend on: kangaroo/, this file, the number of seeds, Python and
    the libraries that draw."""
    h = hashlib.sha256()
    for f in sorted((ROOT / "kangaroo").rglob("*.py")) + [Path(__file__).resolve()]:
        h.update(f"{f.relative_to(ROOT)}\n".encode() + f.read_bytes() + b"\0")
    h.update(repr((SEEDS, sys.version, platform.system(), platform.machine(),
                   [(p, metadata.version(p)) for p in ("reportlab", "pillow")])).encode())
    return h.hexdigest()


def fingerprint(key: str, shared: str) -> str:
    """Changes whenever the questions of this generator could change (generators only import from kangaroo/)."""
    return hashlib.sha256(shared.encode() + key.encode() + (ROOT / "generators" / f"{key}.py").read_bytes()).hexdigest()


_GENS = None


def build(key: str) -> dict:
    """The finished files of one generator, as JSON texts. Runs in a worker process."""
    global _GENS
    if _GENS is None:
        _GENS = load_generators()
    g = _GENS[key]
    qs, warm, page = export(g), warmups(g), teach(g)
    pack = lambda v: json.dumps(v, separators=(",", ":")) if v else None                          # noqa: E731
    return {"count": len(qs), "questions": json.dumps(qs, separators=(",", ":")), "warmup": pack(warm), "teach": pack(page)}


def cached(path: Path, mark: str) -> dict | None:
    """The kept questions, if they were made from exactly the same code; None if not, or if the file is damaged."""
    try:
        kept = json.loads(path.read_text())
        return kept["built"] if kept["fingerprint"] == mark else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def build_all(keys: list[str]) -> dict[str, dict]:
    """{key: finished files}. A generator that fails stops everything, so a broken bank is never published."""
    CACHE.mkdir(exist_ok=True)
    shared = shared_fingerprint()
    marks = {k: fingerprint(k, shared) for k in keys}
    path = lambda k: CACHE / f"{k.replace('/', '__')}.json"                                       # noqa: E731
    built = {k: b for k in keys if (b := cached(path(k), marks[k]))}
    todo = [k for k in keys if k not in built]
    print(f"Question bank: {len(built)} generators reused, {len(todo)} to build", flush=True)
    if todo:
        with ProcessPoolExecutor() as pool:
            for k, b in zip(todo, pool.map(build, todo)):
                built[k] = b
                tmp = path(k).with_suffix(".tmp")          # never a half-written file under the real name
                tmp.write_text(json.dumps({"fingerprint": marks[k], "built": b}))
                tmp.replace(path(k))
    return built


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    gens, pool = load_generators(), read_pool()
    contests = _contests(gens, pool)
    built = build_all([g.key for *_, gs in contests for g in gs])
    index, total = [], 0
    for set_, year, level, gs in contests:
        cname = CONTESTS.get(set_, (set_, set_))[1]
        for g in gs:
            b = built[g.key]
            warm, page = b["warmup"], b["teach"]
            name = g.key.replace("/", "__") + ".json"
            (OUT / name).write_text(b["questions"])
            if warm:
                (OUT / name.replace(".json", ".warmup.json")).write_text(warm)
            if page:
                (OUT / name.replace(".json", ".teach.json")).write_text(page)
            index.append({"key": g.key, "label": f"{year} Q{int(g.name[7:9])}",
                          "contest": f"{cname} {year}", "pill": f"Set {set_.split('-')[-1]} · {year}",
                          "level": _level(level), "keywords": g.meta.get("keywords", []),
                          "skill": g.meta.get("skill", ""), "topics": g.meta.get("topics", []),
                          "sticker": list(g.meta["sticker"]) if g.meta.get("sticker") else None,
                          "rungs": [RUNG_NAMES.index(r) for r in g.rungs],
                          "vr": {v.__name__: [RUNG_NAMES.index(g.question_rung(v, h)) for h in (False, True)]
                                 for v in g.variants},
                          "file": f"bank/{name}", "count": b["count"], "added": added_ms(g),
                          "teach": f"bank/{name.replace('.json', '.teach.json')}" if page else None,
                          "warmup": f"bank/{name.replace('.json', '.warmup.json')}" if warm else None})
            total += b["count"]
    (OUT / "index.json").write_text(json.dumps({"generators": index}, indent=1))
    size = sum(f.stat().st_size for f in OUT.iterdir()) // 1024
    print(f"Wrote {OUT}: {len(index)} generators, {total} questions, {size} KB")


if __name__ == "__main__":
    main()

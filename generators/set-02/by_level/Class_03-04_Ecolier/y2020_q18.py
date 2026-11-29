"""2020 Q18 (IKMC, Class 3-4 Ecolier) - ice cream scoops and toppings: no two ice creams alike.

Original: 6 people each order one scoop of ice cream. They order 3 scoops of vanilla, 2 scoops of
chocolate and 1 scoop of lemon. They top the ice creams with 3 cherries, 2 wafers and 1 chocolate
chip. They use one topping on each scoop, such that no two ice creams are alike. Which of the
following combinations is not possible?
(A) chocolate with a cherry  (B) vanilla with cherry  (C) lemon with a wafer
(D) chocolate with a wafer  (E) chocolate with a wafer      Answer key (Ecolier row): C.
(The printed paper shows "chocolate with a wafer" twice, D and E - a misprint; the key is C either way.)

Solution: the 3 vanilla scoops must all have different toppings and there are only 3 kinds, so
vanilla gets cherry, wafer and chip. Left: 2 cherries and 1 wafer. The 2 chocolate scoops need two
different toppings, so cherry and wafer. Lemon gets the last cherry. The 6 ice creams are
vanilla+cherry/wafer/chip, chocolate+cherry/wafer, lemon+cherry: "lemon with a wafer" never appears.

Core skill: start with the biggest group. A flavour with as many scoops as there are kinds of
topping (all scoops different) must use every kind - cross those toppings off, then the next group
has no choice left. Traps: checking only whether a flavour and a topping both exist ("there are
wafers and lemon, so it works") instead of counting how many of each are left; forgetting that
"no two alike" lets a pair be ordered only ONCE.

Puzzles are built at random and kept only when this step-by-step method solves them completely (so
there is exactly one way to hand out the toppings); every answer is checked by trying all the ways.
"""
from itertools import combinations, product

from kangaroo import Question, numeric_choices, variant
from kangaroo.choices import number_in, text_choices

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q18",
    "skill": "Start with the biggest group: if its scoops are all different and it has as many scoops as there are "
             "kinds of topping, it uses every kind. Cross those off, then the next group",
    "topics": ["logic", "counting"],
    "keywords": ["no two alike", "scoops and toppings", "pairing up"],
    "sticker": ("🍦", "Scoop sorter"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 1,
}


# ------------------------------------------------------------------ stories
def _s(k, one, many):
    return one if k == 1 else many


STORIES = [
    dict(  # ice cream (the contest story)
        intro=lambda n: f"{n} people each order one scoop of ice cream:",
        a_names=["vanilla", "chocolate", "lemon", "strawberry", "mango"],
        a_item=lambda a, k: f"{k} {_s(k, 'scoop', 'scoops')} of {a}",
        mid="Each ice cream gets exactly one topping:",
        b_names=[("cherry", "cherries"), ("wafer", "wafers"), ("marshmallow", "marshmallows"),
                 ("hazelnut", "hazelnuts")],
        b_item=lambda b, k: f"{k} {b[0] if k == 1 else b[1]}",
        pair=lambda a, b: f"{a} with a {b[0]}",
        thing="ice creams", kind_a="flavour", kind_b="topping"),
    dict(  # sandwiches
        intro=lambda n: f"{n} friends each get one sandwich:",
        a_names=["white", "brown", "seeded", "rye"],
        a_item=lambda a, k: f"{k} {_s(k, 'sandwich', 'sandwiches')} on {a} bread",
        mid="Each sandwich has exactly one filling:",
        b_names=[("cheese", "cheese"), ("ham", "ham"), ("egg", "egg"), ("tomato", "tomato")],
        b_item=lambda b, k: f"{k} with {b[0]}",
        pair=lambda a, b: f"{a} bread with {b[0]}",
        thing="sandwiches", kind_a="bread", kind_b="filling"),
    dict(  # T-shirts
        intro=lambda n: f"{n} children each wear one T-shirt:",
        a_names=["red", "blue", "green", "yellow", "white"],
        a_item=lambda a, k: f"{k} {a} {_s(k, 'T-shirt', 'T-shirts')}",
        mid="Each T-shirt has exactly one badge:",
        b_names=[("star", "stars"), ("heart", "hearts"), ("sun", "suns"), ("moon", "moons")],
        b_item=lambda b, k: f"{k} {b[0] if k == 1 else b[1]}",
        pair=lambda a, b: f"{a} T-shirt with a {b[0]}",
        thing="T-shirts", kind_a="colour", kind_b="badge"),
]


def and_list(xs):
    return ", ".join(xs[:-1]) + " and " + xs[-1] if len(xs) > 1 else xs[0]


def cap(s):
    return s[0].upper() + s[1:]


# ------------------------------------------------------------------ the maths
def propagate(rows, cols):
    """The method for kids: a group with as many items as there are toppings still available takes
    one of each. Returns [(row, [columns], counts left before this step)] or None if it gets stuck."""
    rem, todo, steps = list(cols), set(range(len(rows))), []
    while todo:
        active = [j for j in range(len(cols)) if rem[j] > 0]
        cand = sorted(i for i in todo if rows[i] == len(active))
        if not cand:
            return None
        i = cand[0]
        steps.append((i, active, list(rem)))
        for j in active:
            rem[j] -= 1
        todo.discard(i)
    return steps if not any(rem) else None


def all_tables(rows, cols):
    """Every way to give each group its toppings (recursive search): list of sets of (row, col)."""
    out = []

    def rec(i, rem, acc):
        if i == len(rows):
            if not any(rem):
                out.append(frozenset(acc))
            return
        for sub in combinations([j for j in range(len(cols)) if rem[j] > 0], rows[i]):
            rem2 = list(rem)
            for j in sub:
                rem2[j] -= 1
            rec(i + 1, rem2, acc | {(i, j) for j in sub})
    rec(0, list(cols), frozenset())
    return out


def brute_tables(rows, cols):
    """The same, written differently for the answer checks: every choice of toppings per group,
    keep the ones that use each topping the right number of times."""
    per_row = [list(combinations(range(len(cols)), k)) for k in rows]
    out = []
    for pick in product(*per_row):
        used = [0] * len(cols)
        for sub in pick:
            for j in sub:
                used[j] += 1
        if used == list(cols):
            out.append(frozenset((i, j) for i, sub in enumerate(pick) for j in sub))
    return out


def composition(rng, n, parts, cap_):
    if not parts <= n <= parts * cap_:
        return None
    xs = [1] * parts
    for _ in range(n - parts):
        xs[rng.choice([i for i in range(parts) if xs[i] < cap_])] += 1
    return xs


def make_puzzle(rng, rs, cs, ns, accept=lambda p: True, tries=6000):
    """Random counts with exactly one solution that the step-by-step method finds."""
    story = rng.choice(STORIES)
    for _ in range(tries):
        r, c, n = rng.choice(rs), rng.choice(cs), rng.choice(ns)
        rows, cols = composition(rng, n, r, c), composition(rng, n, c, r)
        if not rows or not cols:
            continue
        steps = propagate(rows, cols)
        if not steps:
            continue
        a = rng.sample(story["a_names"], r)
        b = rng.sample(story["b_names"], c)
        cells = {(i, j) for i, act, _ in steps for j in act}
        p = dict(story=story, rows=rows, cols=cols, a=a, b=b, n=n, steps=steps, cells=cells,
                 zeros=[(i, j) for i in range(r) for j in range(c) if (i, j) not in cells])
        if accept(p):
            return p
    raise RuntimeError("no puzzle found")


def pair_text(p, cell):
    return p["story"]["pair"](p["a"][cell[0]], p["b"][cell[1]])


def bullets(items):
    return "\n".join(f"- {x}" for x in items)


def puzzle_text(p, lead_in=""):
    s = p["story"]
    order_a = list(range(len(p["a"])))
    order_b = list(range(len(p["b"])))
    p.setdefault("show_a", order_a)
    a_lines = [s["a_item"](p["a"][i], p["rows"][i]) for i in p["show_a"]]
    b_lines = [s["b_item"](p["b"][j], p["cols"][j]) for j in p["show_b"]] if "show_b" in p else \
        [s["b_item"](p["b"][j], p["cols"][j]) for j in order_b]
    return (f"{s['intro'](p['n'])}\n{bullets(a_lines)}\n{s['mid']}\n{bullets(b_lines)}\n"
            f"No two {s['thing']} are alike (two are alike when they have the same {s['kind_a']} "
            f"<i>and</i> the same {s['kind_b']}).")


def shuffle_display(rng, p):
    """List the groups and the toppings in a random order (not biggest first)."""
    p["show_a"] = rng.sample(range(len(p["a"])), len(p["a"]))
    p["show_b"] = rng.sample(range(len(p["b"])), len(p["b"]))


def explain_steps(p):
    """The step-by-step method in words (1-3 short sentences per group)."""
    s = p["story"]
    kb = s["kind_b"]
    out = []
    for first, (i, act, rem) in enumerate(p["steps"]):
        a, k = p["a"][i], p["rows"][i]
        kinds = and_list([p["b"][j][0] for j in act])
        left = and_list([s["b_item"](p["b"][j], rem[j]) for j in act])
        what = s["a_item"](a, k)
        if k == 1:
            out.append(f"Left: {left}. {cap(what)} needs a {kb}, so {a} gets the last one: {kinds}.")
        elif first == 0 and len(act) == len(p["b"]):
            out.append(f"{cap(what)} need different {kb}s and there are only {k} kinds, so {a} gets "
                       f"{kinds}, one of each.")
        else:
            out.append(f"Left: {left}. {cap(what)} need different {kb}s and only {len(act)} kinds are "
                       f"left, so {a} gets {kinds}.")
    return " ".join(out)


# ------------------------------------------------------------------ questions
def pick_options(rng, good, bad, n_good):
    """n_good cells from `good`, the rest (5 - n_good) from `bad`."""
    return rng.sample(good, n_good), rng.sample(bad, 5 - n_good)


def not_possible_question(rng, p, diff):
    s = p["story"]
    ones = sorted(p["cells"])
    zero = rng.choice(p["zeros"])
    possible = rng.sample(ones, 4)
    shuffle_display(rng, p)
    texts = {c: pair_text(p, c) for c in possible + [zero]}
    wrong = []
    for c in possible:
        rare = p["cols"][c[1]] < p["rows"][c[0]]
        wrong.append((texts[c], f"think a {s['kind_b']} you have only a few of can't be used with that {s['kind_a']}"
                      if rare else "pick a combination that can be made"))
    choices, ai = text_choices(texts[zero], wrong, rng)
    cell_of = {t: c for c, t in texts.items()}
    rows, cols = p["rows"], p["cols"]
    letter = "ABCDE"[ai]
    sol = (explain_steps(p) + f" So every one of the {p['n']} {s['thing']} is different, and {texts[zero]} never "
           f"comes up: answer {letter}.")

    def check(i):
        return all(cell_of[choices[i]] not in t for t in brute_tables(rows, cols))
    text = puzzle_text(p) + "\n\nWhich of these combinations is <b>not</b> possible?"
    return Question(text=text, choices=choices, answer=ai, solution=sol, difficulty=diff, check=check)


@variant(difficulty=1, rungs=("aligned", "harder"))
def not_possible(rng, harder):
    """The contest question: 3 kinds x 3 toppings, which combination can never happen?"""
    if harder:
        p = make_puzzle(rng, [3, 4], [4], [8, 9], accept=lambda z: len(z["zeros"]) >= 2)
    else:
        p = make_puzzle(rng, [3], [3], [6], accept=lambda z: len(z["zeros"]) >= 1)
    return not_possible_question(rng, p, 1)


@variant(difficulty=1, rungs=("easier", "aligned"))
def small_not_possible(rng, harder):
    """The same question with only 4-5 people (the contest's size when harder)."""
    if harder:
        p = make_puzzle(rng, [3], [3], [6])
    else:
        p = make_puzzle(rng, [2, 3], [3], [4, 5], accept=lambda z: len(z["zeros"]) >= 1)
    return not_possible_question(rng, p, 1)


@variant(difficulty=2, rungs=("aligned", "harder"))
def which_is_possible(rng, harder):
    """Turned round: four of the combinations never happen - which one does?"""
    if harder:
        p = make_puzzle(rng, [3, 4], [4], [7, 8], accept=lambda z: len(z["zeros"]) >= 6)
    else:
        p = make_puzzle(rng, [3, 4], [3, 4], [5, 6], accept=lambda z: len(z["zeros"]) >= 5)
    s = p["story"]
    good = rng.choice(sorted(p["cells"]))
    bad = rng.sample(p["zeros"], 4)
    shuffle_display(rng, p)
    texts = {c: pair_text(p, c) for c in bad + [good]}
    wrong = [(texts[c], "pick a combination just because its " + s["kind_a"] + " and its " + s["kind_b"]
              + " are both on the list") for c in bad]
    choices, ai = text_choices(texts[good], wrong, rng)
    cell_of = {t: c for c, t in texts.items()}
    rows, cols = p["rows"], p["cols"]
    sol = (explain_steps(p) + f" So {texts[good]} is made, and the other four are never made: answer "
           f"{'ABCDE'[ai]}.")

    def check(i):
        return any(cell_of[choices[i]] in t for t in brute_tables(rows, cols))
    text = puzzle_text(p) + "\n\nWhich of these combinations <b>is</b> possible?"
    return Question(text=text, choices=choices, answer=ai, solution=sol, difficulty=2, check=check)


@variant(difficulty=2, rungs=("easier", "easier"))
def how_many_never(rng, harder):
    """How many of all the possible combinations are never ordered?"""
    if harder:
        p = make_puzzle(rng, [4], [4], [8, 9], accept=lambda z: len(z["zeros"]) >= 6)
    else:
        p = make_puzzle(rng, [3], [3], [5, 6], accept=lambda z: len(z["zeros"]) >= 2)
    s = p["story"]
    shuffle_display(rng, p)
    r, c, n = len(p["a"]), len(p["b"]), p["n"]
    ans = r * c - n
    choices, ai = numeric_choices(ans, [
        (n, f"count the combinations that are made instead of the ones that are never made"),
        (r * c, "count all the combinations, also the ones that are made"),
        (r + c, f"add the number of {s['kind_a']}s and {s['kind_b']}s"),
    ], rng, lo=1)
    rows, cols = p["rows"], p["cols"]
    sol = (f"There are {r} × {c} = {r * c} different combinations. {n} {s['thing']} are made and no two are "
           f"alike, so {n} different combinations are used. {r * c} − {n} = {ans} are never made.")

    def check(i):
        ts = brute_tables(rows, cols)
        used = set().union(*ts)
        return len(ts) == 1 and number_in(choices[i]) == r * c - len(used)
    text = (puzzle_text(p) + f"\n\nThink of all the different combinations of one {s['kind_a']} with one "
            f"{s['kind_b']}. How many of these combinations are <b>never</b> made?")
    return Question(text=text, choices=choices, answer=ai, solution=sol, difficulty=2, check=check)


@variant(difficulty=3, rungs=("harder", "harder"))
def must_be_made(rng, harder):
    """Several ways to hand out the toppings: which combination is made in every one of them?"""
    for _ in range(4000):
        story = rng.choice(STORIES)
        r, c = (4, 4) if harder else rng.choice([(3, 3), (3, 4), (4, 3)])
        n = rng.choice([8, 9]) if harder else rng.choice([6, 7])
        rows, cols = composition(rng, n, r, c), composition(rng, n, c, r)
        if not rows or not cols:
            continue
        ts = all_tables(rows, cols)
        if not 2 <= len(ts) <= 3:
            continue
        always = frozenset.intersection(*ts)
        sometimes = frozenset.union(*ts) - always
        never = [(i, j) for i in range(r) for j in range(c) if (i, j) not in always | sometimes]
        if not always or len(sometimes) < 2 or len(sometimes) + len(never) < 4:
            continue
        break
    else:
        raise RuntimeError("no puzzle found")
    a, b = rng.sample(story["a_names"], r), rng.sample(story["b_names"], c)
    p = dict(story=story, rows=rows, cols=cols, a=a, b=b, n=n)
    shuffle_display(rng, p)
    good = rng.choice(sorted(always))
    some_n = min(len(sometimes), rng.choice([2, 3]), 4)
    bad = rng.sample(sorted(sometimes), some_n) + rng.sample(never, min(len(never), 4 - some_n))
    while len(bad) < 4:
        bad.append(rng.choice([x for x in sorted(sometimes) if x not in bad]))
    texts = {x: pair_text(p, x) for x in bad + [good]}
    wrong = [(texts[x], "pick a combination that can be made but does not have to be" if x in sometimes
              else "pick a combination that can never be made") for x in bad]
    choices, ai = text_choices(texts[good], wrong, rng)
    cell_of = {t: x for x, t in texts.items()}
    ways = " ".join(
        f"Way {w + 1}: " + "; ".join(f"{a[i]}: {and_list([b[j][0] for j in sorted(jj for ii, jj in t if ii == i)])}"
                                     for i in range(r)) + "."
        for w, t in enumerate(ts))
    sol = (f"The {story['kind_b']}s can be handed out in {len(ts)} ways. {ways} Only {texts[good]} is in every way: "
           f"answer {'ABCDE'[ai]}.")

    def check(i):
        tables = brute_tables(rows, cols)
        return all(cell_of[choices[i]] in t for t in tables)
    text = puzzle_text(p) + "\n\nWhich of these combinations <b>must</b> be made?"
    return Question(text=text, choices=choices, answer=ai, solution=sol, difficulty=3, check=check)

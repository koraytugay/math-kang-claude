"""2023 Q19 (Canada, Grade 5-6) - moving a tower two blocks at a time: which blocks end up touching?

Original: On a table, there is a tower made of blocks numbered from 1 to 50. Emma builds a new tower in the
following way. She takes two blocks from the top of the original tower and puts them on the table as the base
of the new tower. She continues by taking the two top blocks from the remainder of the original tower and
putting them on the top of the new tower, as seen in the figure. [Old tower, top to bottom: 50, 49, ..., 4, 3,
2, 1. New tower, top to bottom: 2, 1, ..., 48, 47, 50, 49.]
Which of the following pairs of numbers are on adjacent blocks in the new tower?
(A) 29 and 28  (B) 34 and 35  (C) 29 and 26  (D) 31 and 33  (E) 27 and 30
Answer (answer key): E. The two blocks lifted together keep their order, so bottom to top the new tower is
49, 50, 47, 48, ..., 29, 30, 27, 28, ...: 30 lies right on 27.

Core skill: the blocks lifted together stay in the same order, but the pairs come off in the reverse order.
Write the start of the new tower and find the pattern: the top block of one pair (30) is under the bottom
block of the next pair (27). The trap: numbers that follow each other (28 and 29) were neighbours in the old
tower, so they look like neighbours, but they are now in different pairs.

`check` builds the new tower block by block (lift the top blocks off a list, put them on the other list) and
looks at the neighbours there; the answers are worked out from the pattern.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import number_in, numeric_choices, text_choices, value_check
from kangaroo.figures import row

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q19",
    "skill": "The blocks lifted together keep their order, but the groups come off in the reverse order. Write "
             "the start of the new tower and find its pattern: the top block of one group is under the bottom "
             "block of the next group",
    "topics": ["patterns", "logic", "arithmetic"],
    "keywords": ["rebuilding a tower", "adjacent blocks", "pairs of blocks"],
    "sticker": ("🪆", "Block shifter"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "aligned", "aligned"),
    "version": 2,
}

NAMES = ["Emma", "Goran", "Mia", "Leo", "Nina", "Sam", "Ravi", "Zoe"]
WORDS = {2: "two", 3: "three"}
GROUP = {2: "pair", 3: "group of three"}
GROUPS = {2: "pairs", 3: "groups of three"}
FILL = colors.Color(0.93, 0.93, 0.93)


# ------------------------------------------------------------------ the tower
def build(n, g):
    """Simulate: lift the top g blocks off the old tower (1 at the bottom) and put them on the new one.
    Returns the new tower from bottom to top."""
    old, new = list(range(1, n + 1)), []
    while old:
        lifted = old[-g:]          # bottom to top, as they were
        del old[-g:]
        new.extend(lifted)         # put down as they are: the lower one goes down first
    return new


def touching(n, g, a, b):
    """Are blocks a and b one directly on the other in the new tower? (from the built tower)"""
    t = build(n, g)
    return abs(t.index(a) - t.index(b)) == 1


def on_top_of(x, g):
    """The pattern: a block that is not the top of its group has the next number on it; the top block of a
    group has the bottom block of the next group on it."""
    return x + 1 if x % g else x - 2 * g + 1


def under(x, g):
    """The block right below x (pattern)."""
    return x - 1 if (x - 1) % g else x + 2 * g - 1


def seq(t):
    return ", ".join(map(str, t))


def window(n, g, nums, small):
    """The new tower bottom to top, the start and the part around the given numbers."""
    t = build(n, g)
    if small:
        return seq(t) + "."
    lo = min(t.index(x) for x in nums) - 2
    hi = max(t.index(x) for x in nums) + 3
    if lo <= 2 * g:
        return f"{seq(t[:hi])} and so on."
    return f"{seq(t[:2 * g])}, ..., {seq(t[lo:hi])} and so on."


# ------------------------------------------------------------------ pictures
BW, BH = 1.7, 0.62


def draw_tower(bottom, top, caption, broken):
    """A tower: `bottom` blocks (bottom to top), a break, then `top` blocks; or one tower if not broken."""
    gap = 0.8 if broken else 0
    rows = len(bottom) + len(top)
    f = Fig(BW, rows * BH + gap + 0.7, scale=17, margin=4, font_size=9)
    y = 0.0
    for i, b in enumerate(bottom):
        f.rect(0, y, BW, BH, fill=FILL, width=0.7)
        f.text(BW / 2, y + BH / 2, str(b), size=9)
        y += BH
    if broken:
        for x in (0, BW):
            f.line((x, y + 0.12), (x, y + 0.32), width=0.7)
            f.line((x, y + gap - 0.32), (x, y + gap - 0.12), width=0.7)
        for k in (-1, 0, 1):
            f.circle(BW / 2, y + gap / 2 + 0.2 * k, 0.045, fill=colors.black, width=0.3)
        y += gap
    for b in top:
        f.rect(0, y, BW, BH, fill=FILL, width=0.7)
        f.text(BW / 2, y + BH / 2, str(b), size=9)
        y += BH
    f.text(BW / 2, y + 0.4, caption, size=8, italic=True)
    return f.drawing()


def big_picture(n, g):
    """Like the contest: both towers with the middle left out."""
    t = build(n, g)
    old = draw_tower(list(range(1, 2 * g + 1)), [n - g + 1 + i for i in range(g)], "old tower", True)
    new = draw_tower(t[:2 * g], t[-g:], "new tower", True)
    return row([old, new], gap=20)


def small_picture(n, g):
    """The whole old tower, and the new tower after the first two moves."""
    t = build(n, g)
    old = draw_tower(list(range(1, n + 1)), [], "old tower", False)
    new = draw_tower(t[:2 * g], [], "after 2 moves", False)
    return row([old, new], gap=20)


def animate(n, g, x, y, small):
    """Move the tower over, group by group, until block y lies on block x. In a big tower only the top groups and
    the groups around x are drawn; a block with dots stands for the many blocks between them."""
    count, mx = n // g, (x - 1) // g + 1                    # groups 1..count from the bottom; x is in group mx
    show = range(1, count + 1) if small else sorted({k for k in (mx - 1, mx, count - 1, count) if k >= 1})
    parts, last = [], 0                                     # the old tower from the bottom: group numbers, None = dots
    for k in show:
        parts += [None] * (k - last > 1) + [k]
        last = k
    rows = [1 if k is None else g for k in parts]
    w, h, left, right = 2.4, 0.8, 1.4, 5.0
    H = sum(rows) * h
    top = H + 0.5                                           # carried across at this height
    sc = anim.Scene(6.4, top + g * h, scale=30)
    names, y0 = [], 0.0
    for q, (k, r) in enumerate(zip(parts, rows)):
        names.append([])
        for j in range(r):
            num = None if k is None else (k - 1) * g + j + 1
            names[-1].append(sc.actor(f"dots{q}" if num is None else f"b{num}",
                                      [anim.rect(-w / 2, -h / 2, w, h, fill="#ededed" if num else "#ffffff"),
                                       anim.text(0, 0, num or "• • •", size=17 if num else 13)],
                                      x=left, y=y0 + (j + 0.5) * h))
        y0 += r * h
    word, grp = WORDS[g], GROUP[g]
    new = [0.0]                                             # height of the new tower

    def carry(q):
        go = [[], [], []]
        for j, a in enumerate(names[q]):
            go[0].append(anim.move(a, y=top + (j + 0.5) * h))
            go[1].append(anim.move(a, x=right))
            go[2].append(anim.move(a, y=new[0] + (j + 0.5) * h))
        new[0] += rows[q] * h
        return go
    sc.step(f"The old tower: 1 is at the bottom, {n} is on top. The new tower will stand next to it.")
    q = len(parts) - 1
    sc.step(f"Take the {word} top blocks together, without turning them. {n - g + 1} stays under {n - g + 2}.",
            *carry(q), ms=600)
    q -= 1
    if parts[q] is not None:
        sc.step(f"The next {grp} goes on top: now {n - 2 * g + 1} lies on {n}.", *carry(q), ms=600)
        q -= 1
    rest = [ph for i in range(q, -1, -1) for ph in carry(i)]
    if rest:
        sc.step(f"Keep going. Inside a {grp} the order stays the same, but the {GROUPS[g]} come in the reverse order.",
                *rest, ms=380)
    assert touching(n, g, x, y)
    reason = "they were lifted together" if (y - 1) // g + 1 == mx else f"a new {grp} starts there"
    sc.step(f"Block {y} lies directly on top of block {x}: {reason}.",
            [anim.move([f"b{x}", f"b{y}"], f="#ffe27a")])
    return sc.data


# ------------------------------------------------------------------ text
def story(name, n, g, small):
    w = WORDS[g]
    pic = ("The picture shows the old tower and the new tower after the first two moves."
           if small else "The picture shows both towers (the middle of each tower is left out).")
    return (f"On a table, there is a tower made of blocks numbered from 1 to {n}, with 1 at the bottom. "
            f"{name} builds a new tower in the following way.\n\n"
            f"- {name} takes the {w} top blocks of the old tower and puts them on the table, without turning "
            f"them, as the base of the new tower.\n"
            f"- {name} keeps taking the {w} top blocks of what is left of the old tower and putting them on the "
            f"top of the new tower.\n\n{pic}")


def why(g):
    return (f"Each move lifts {WORDS[g]} blocks together, so they stay in the same order: the lower one goes "
            f"down first.")


def pick_name(rng):
    return rng.choice(NAMES)


# ------------------------------------------------------------------ pairs of blocks
def pair_text(a, b, rng):
    return f"{a} and {b}" if rng.random() < 0.5 else f"{b} and {a}"


def pair_options(n, g, rng):
    """The right pair (top of one group, bottom of the group put on it) and real mistakes."""
    lo, hi = (2, n - 1) if n <= 16 else (7, n - 7)
    t = build(n, g)
    ok = lambda a, b: lo <= min(a, b) and max(a, b) <= hi     # noqa: E731
    while True:
        m = rng.randint(2, n // g)                 # group m: g(m-1)+1 .. gm
        top, nxt = g * m, g * m - 2 * g + 1        # nxt = bottom of group m-1, put on group m
        if not ok(top, nxt):
            continue
        wrong = {}                                  # {frozenset pair: what you did}
        # neighbours in the old tower, now in different groups
        for j in rng.sample(range(1, n // g), min(2, n // g - 1)):
            if ok(g * j, g * j + 1):
                wrong.setdefault(frozenset((g * j, g * j + 1)),
                                 "pick two numbers that follow each other" if wrong else
                                 "think blocks keep the neighbours they had in the old tower")
        # one block between them in the new tower
        for _ in range(2):
            p = rng.randrange(0, n - 2)
            if ok(t[p], t[p + 2]):
                wrong.setdefault(frozenset((t[p], t[p + 2])), "pick two blocks that have one block between them")
        # the right difference, the wrong blocks
        if ok(top - 1, nxt - 1):
            wrong.setdefault(frozenset((top - 1, nxt - 1)),
                             f"look only for two numbers {2 * g - 1} apart, without checking which blocks touch")
        wrong.pop(frozenset((top, nxt)), None)
        if len(wrong) >= 4:
            return (pair_text(top, nxt, rng), top, nxt,
                    [(pair_text(*sorted(k), rng), lab) for k, lab in wrong.items()])


def ask_pairs(rng, n, g, small):
    name = pick_name(rng)
    right, top, nxt, wrong = pair_options(n, g, rng)
    choices, ai = text_choices(right, wrong, rng)
    text = (story(name, n, g, small) + "\n\nWhich of the following pairs of numbers are on adjacent blocks "
            "(one directly on top of the other) in the new tower?")
    fig = small_picture(n, g) if small else big_picture(n, g)
    sol = (f"{why(g)} Bottom to top the new tower is {window(n, g, [top, nxt], small)} "
           f"So {nxt} lies right on top of {top}: the top block of one {GROUP[g]} is under the bottom block of "
           f"the next {GROUP[g]}. Numbers that follow each other, like {top} and {top + 1}, were neighbours in "
           f"the old tower, but now they are in different {GROUPS[g]}.")

    def chk(i):
        a, b = (int(x) for x in choices[i].split(" and "))
        return touching(n, g, a, b)
    return Question(text=text, figure=fig, choices=choices, answer=ai, solution=sol, check=chk,
                    animation=animate(n, g, top, nxt, small))


# ------------------------------------------------------------------ which block is on top
def ask_on_top(rng, n, g, small):
    name = pick_name(rng)
    lo, hi = (2, n - 2) if small else (8, n - 8)
    t = build(n, g)
    while True:
        x = rng.randint(lo, hi)
        if rng.random() < 0.65 and x % g:          # most of the time: the top block of a group (the trap)
            continue
        ans = on_top_of(x, g)
        i = t.index(x)
        jump = (x - 2 * g + 1, f"jump to the next {GROUP[g]}, even though block {x} is not the top of its {GROUP[g]}") \
            if x % g else (x + 2 * g - 1, f"count {2 * g - 1} up instead of {2 * g - 1} down")
        mist = [(x + 1, "keep the block that was on top of it in the old tower"),
                (x - 1, "think the new tower is the old one turned upside down"),
                (under(x, g), "give the block right below it"),
                (t[i + 2] if i + 2 < n else None, "count two blocks up instead of one"),
                jump]
        mist = [(v, lab) for v, lab in mist if v and 1 <= v <= n and v != ans]
        if len({v for v, _ in mist}) >= 4:
            break
    choices, ai = numeric_choices(ans, mist, rng, lo=1)
    text = story(name, n, g, small) + f"\n\nWhich block lies directly on top of block {x} in the new tower?"
    fig = small_picture(n, g) if small else big_picture(n, g)
    sol = f"{why(g)} Bottom to top the new tower is {window(n, g, [x, ans], small)} So block {ans} is on {x}."
    if x % g == 0:
        sol += (f" Block {x} is the top of its {GROUP[g]}, so the next {GROUP[g]} comes on it, and that "
                f"{GROUP[g]} starts with {ans}.")
    else:
        sol += f" Block {x} and block {x + 1} were lifted together, so {x + 1} is still on it."

    def chk(k):                                    # read it off the built tower
        return t.index(x) + 1 < n and t[t.index(x) + 1] == number_in(choices[k])
    return Question(text=text, figure=fig, choices=choices, answer=ai, solution=sol, check=chk,
                    animation=animate(n, g, x, ans, small))


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="Build the new tower step by step: each pair goes down in the same order it had in the old "
                  "tower.")
def small_on_top(rng, harder):
    """A small tower (12 or 16 blocks) you can build in your head: which block is on top of block x?"""
    return ask_on_top(rng, 16 if harder else rng.choice([10, 12]), 2, True)


@variant(difficulty=1,
         key_idea="Write the new tower from the bottom up, pair by pair, then look for the two numbers.")
def small_pairs(rng, harder):
    """A small tower: which two blocks touch?"""
    return ask_pairs(rng, 16 if harder else 12, 2, True)


@variant(difficulty=2,
         key_idea="Write the start of the new tower and find the pattern: the top block of one pair is under the "
                  "bottom block of the next pair.")
def contest(rng, harder):
    """The contest question: 40-60 blocks, which pair of numbers is on adjacent blocks?"""
    return ask_pairs(rng, rng.choice([40, 50, 60]), 2, False)


@variant(difficulty=2,
         key_idea="A block that is the top of its pair has the bottom block of the next pair on it; any other "
                  "block keeps its partner on it.")
def big_on_top(rng, harder):
    """A big tower: which block lies directly on top of block x?"""
    return ask_on_top(rng, rng.choice([40, 50, 60]), 2, False)


@variant(difficulty=3,
         key_idea="Each group of three goes down in the same order: write the start of the new tower and find "
                  "where one group meets the next.")
def threes(rng, harder):
    """Three blocks at a time: the same pattern with groups of three."""
    n = rng.choice([30, 36, 45])
    return ask_on_top(rng, n, 3, False) if harder else ask_pairs(rng, n, 3, False)

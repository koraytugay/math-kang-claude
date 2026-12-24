"""2024 Q24 (Ecolier, Grade 3-4) - cookies on a tray, taken by three girls in an unknown order.

Original: a tray with 2 large white round cookies, 4 large brown hearts, 1 large white heart,
1 small white heart, 5 small brown hearts and 3 small white round cookies (16 cookies).
Tina takes all the heart-shaped cookies still on the tray, Emma all the white cookies still on
the tray, Rosa all the large cookies still on the tray (in an unknown order). One girl takes 3,
one 6 and one 7 cookies. Which of these groups did one of the girls take?
Only the order Rosa, Tina, Emma gives 3, 6, 7: Rosa takes the 7 large cookies, Tina the 6
small hearts, Emma the 3 small white round ones.  Answer: E (three small white round cookies).

Core skill: "takes all that are STILL on the tray" - what a girl gets depends on who went before
her. Try the orders one by one and keep track of what is left; a cookie that fits two girls goes
to whoever comes first.
Printed in black and white: the brown cookies are drawn dark, the white ones as outlines.
"""
from collections import Counter
from itertools import permutations

from reportlab.lib import colors

from kangaroo.choices import Choices
from kangaroo import Fig, Question, anim, numeric_choices, value_check, variant

META = {
    "source": "set-01/by_level/Grade_03-04_Ecolier/2024 Q24",
    "skill": "Taking turns: what is still left depends on who went first - try the orders and keep track",
    "topics": ["logic", "counting"],
    "keywords": ["cookies on a tray", "who went first"],
    "sticker": ("🍪", "Cookie counter"),   # earned when this skill is solid (website)
    "version": 5,
}

# a cookie type is (shape, colour, size)
SHAPES, COLOURS, SIZES = ("heart", "round"), ("dark", "white"), ("large", "small")
TYPES = [(s, c, z) for z in SIZES for s in SHAPES for c in COLOURS]
ORIGINAL = Counter({("round", "white", "large"): 2, ("heart", "dark", "large"): 4,
                    ("heart", "white", "large"): 1, ("heart", "white", "small"): 1,
                    ("heart", "dark", "small"): 5, ("round", "white", "small"): 3})
GIRLS = ["Tina", "Emma", "Rosa", "Mia", "Lena", "Ida", "Zoe", "Nora"]
# what each girl takes: (attribute index, value, words)
RULES = [(0, "heart", "all the <b>heart-shaped</b> cookies"),
         (1, "white", "all the <b>white</b> cookies"),
         (2, "large", "all the <b>large</b> cookies")]
DARK = colors.Color(0.25, 0.25, 0.25)


# ------------------------------------------------------------------ the rules
def takes(tray, order):
    """Counts version: each girl in turn takes every cookie type that fits her rule."""
    left = Counter(tray)
    out = []
    for g in order:
        idx, val, _ = RULES[g]
        got = Counter({t: n for t, n in left.items() if t[idx] == val and n})
        for t in got:
            left[t] = 0
        out.append(got)
    return out, +left


def simulate(tray, order):
    """Answer check, written separately: a list of single cookies, removed one at a time."""
    cookies = [t for t in TYPES for _ in range(tray.get(t, 0))]
    got = []
    for g in order:
        idx, val, _ = RULES[g]
        mine = [c for c in cookies if c[idx] == val]
        cookies = [c for c in cookies if c[idx] != val]
        got.append(sorted(mine))
    return got, sorted(cookies)


def random_tray(rng, harder, leftover=False):
    kinds = [t for t in TYPES if not (t[0] == "round" and t[1] == "dark" and t[2] == "small")]
    k = rng.randint(5, 6) if harder else rng.randint(4, 5)
    chosen = rng.sample(kinds, k)
    tray = Counter({t: rng.randint(1, 4 if harder else 3) for t in chosen})
    if leftover:
        tray[("round", "dark", "small")] = rng.randint(1, 4)
    return tray


def unique_order(rng, harder):
    """A tray where the three numbers taken (in any order) give away the order."""
    while True:
        tray = ORIGINAL if (not harder and rng.random() < 0.3) else random_tray(rng, harder)
        res = {o: sorted(sum(c.values()) for c in takes(tray, o)[0]) for o in permutations(range(3))}
        for o, nums in res.items():
            if len(set(nums)) == 3 and min(nums) > 1 and sum(1 for v in res.values() if v == nums) == 1:
                return tray, o


# ------------------------------------------------------------------ picture
def heart(f, cx, cy, r, fill):
    import math
    pts = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + r * x / 17, cy + r * (y + 2) / 17))
    f.poly(pts, fill=fill, width=0.9)


def cookie(f, x, t, y=0):
    shape, col, size = t
    r = 0.45 if size == "large" else 0.27
    fill = DARK if col == "dark" else colors.white
    if shape == "heart":
        heart(f, x, y + 0.5, r, fill)
    else:
        f.circle(x, y + 0.5, r * 0.9, fill=fill, width=0.9)


def row_pic(cookie_list, scale=22, tray=True, per_row=None):
    """Cookies side by side (large ones first, as on the tray); per_row wraps them into rows."""
    rows = [cookie_list[i:i + per_row] for i in range(0, len(cookie_list), per_row)] if per_row else [cookie_list]
    widths = [0.3 + sum(1.0 if t[2] == "large" else 0.65 for t in r) for r in rows]
    W, H = max(widths), len(rows)
    f = Fig(W, H, scale=scale, margin=3)
    if tray:
        f.rect(0, 0, W, H, fill=colors.white, width=1.2)
    for j, r in enumerate(rows):
        x = 0.15
        for t in r:
            w = 1.0 if t[2] == "large" else 0.65
            cookie(f, x + w / 2, t, y=H - 1 - j)
            x += w
    return f.drawing()


def tray_pic(tray):
    order = sorted(tray.elements(), key=lambda t: (t[2] != "large", t[0], t[1]))
    return row_pic(order)


def _names(rng):
    return rng.sample(GIRLS, 3)


def _story(names, tray_text=True):
    lines = "\n".join(f"- {names[i]} takes {RULES[i][2]} that are still on the tray." for i in range(3))
    return ("This tray of cookies lies in the kitchen. Some cookies are dark (chocolate), some are white. "
            "Three girls take cookies from the tray, one after the other:\n" + lines + "\n\n")


def _list(names, idx):
    return ", ".join(names[i] for i in idx[:-1]) + " and then " + names[idx[-1]]


# ---------------------------------------------------------------- the animation (practice website)
PLAIN = ["heart-shaped", "white", "large"]


class _Cookies:
    """Takes the drawing calls of `cookie` and keeps the shapes for an animation."""

    def __init__(self, fill):
        self.shapes, self.colour = [], fill

    def poly(self, pts, fill=None, width=1):
        self.shapes.append(anim.poly(pts, fill=self.colour, width=1.3))

    def circle(self, x, y, r, fill=None, width=1):
        self.poly(anim.disc(x, y, r))


def animate_cookies(tray, order, names, nums=None, who=None, ask="order", first=None):
    """The girls take their cookies one after the other. nums: the numbers that are known (then a wrong order is
    tried first); who: the girl asked for; ask: order | one | left | group; first: the wrong order to try."""
    pile = sorted(tray.elements(), key=lambda t: (t[2] != "large", t[0], t[1]))
    per = 9
    rows = -(-len(pile) // per)
    sc = anim.Scene(10.8, rows + 0.9 + 5.2, scale=41, margin=8)
    base = 5.8
    sc.actor("tray", [anim.rect(0, 0, 10.8, rows + 0.4, fill="#f7f0dc", width=1.4)], x=0, y=base)
    home = {}
    for i, t in enumerate(pile):
        f = _Cookies("#5a3a22" if t[1] == "dark" else "#ffffff")
        cookie(f, 0, t, y=-0.5)
        home[i] = (0.95 + 1.1 * (i % per), base + rows - 0.3 - i // per)
        sc.actor(f"c{i}", f.shapes, x=home[i][0], y=home[i][1])
    for g in range(3):
        sc.actor(f"p{g}", [anim.rect(0, 0, 3.5, 4.2, fill="#ffffff", width=1.3), anim.text(1.75, 4.75, f"{names[g]}: {PLAIN[g]}", 15)], x=3.65 * g, y=0)

    def play(o):
        """[(girl, how many, phase)] and the cookies that are left."""
        left, out = list(range(len(pile))), []
        for g in o:
            mine = [i for i in left if pile[i][RULES[g][0]] == RULES[g][1]]
            left = [i for i in left if i not in mine]
            step = 0.8 if len(mine) <= 20 else 0.68
            out.append((g, len(mine), [anim.move(f"c{i}", x=3.65 * g + 0.55 + step * (k % 4), y=3.7 - step * (k // 4)) for k, i in enumerate(mine)]))
        return out, left
    draw_order = [d["id"] for d in sc.data["actors"]]                    # cookies are drawn on top of the plates
    sc.data["actors"].sort(key=lambda d: (d["id"][0] == "c", draw_order.index(d["id"])))
    if nums:
        known = f"{nums[0]}, {nums[1]} and {nums[2]}"
        turns, _ = play(first)
        got = [n for _, n, _ in turns]
        sc.step(f"We know the numbers: {known}. Try an order: first {names[first[0]]}, then {names[first[1]]}, then {names[first[2]]}.", *[ph for _, _, ph in turns if ph], ms=1000)
        sc.step(f"They take {got[0]}, {got[1]} and {got[2]}. That is not {known}! So this order is wrong.")
        back = [[anim.move(f"c{i}", x=home[i][0], y=home[i][1]) for i in home]]
    turns, left = play(order)
    back = back if nums else []
    for k, (g, n, ph) in enumerate(turns):
        sc.step(f"{('Put everything back. Now ' if nums else '') + names[g] + (' goes first' if not nums else ' first') if k == 0 else 'Then ' + names[g]}: all the {PLAIN[g]} cookies{' that are still there' if k else ''}. "
                f"{'That is' if n == 1 else 'That makes'} {n}.", *(back if k == 0 else []), *([ph] if ph else []))
        if ask == "one" and g == who and not nums:
            break
    if ask == "left":
        sc.step(f"These are not heart-shaped, not white and not large: nobody wants them. In every order {len(left)} {'is' if len(left) == 1 else 'are'} left.",
                [anim.move(f"c{i}", by=(0, 0), hop=0.3) for i in left])
    elif nums:
        by_girl = {g: n for g, n, _ in turns}
        right = ", ".join(str(n) for _, n, _ in turns)
        if ask == "one":
            sc.step(f"{right}: these are the right numbers. So {names[who]} took {by_girl[who]}.")
        else:
            sc.step(f"{right}: these are the right numbers. " + ("So this is the right order!" if ask == "order" else "Now look at the three groups."))
    sc.ending(f"{sorted(tray.items())} {order} {who} {ask}")
    return sc.data


def _wrong_order(tray, order):
    """An order to try first that does not give the right numbers."""
    count = lambda o: sorted(sum(c.values()) for c in takes(tray, o)[0])                                                # noqa: E731
    return next(o for o in permutations(range(3)) if count(o) != count(order))


# ------------------------------------------------------------------ variants
@variant(difficulty=1,
         key_idea="Go girl by girl in the right order and cross out what each one takes: a girl only gets what is still on the tray.")
def given_order(rng, harder):
    """The order is known: how many cookies does the last girl get?"""
    tray = random_tray(rng, harder) if rng.random() < 0.7 else ORIGINAL
    names = _names(rng)
    order = list(rng.sample(range(3), 3))
    who = 2 if harder else rng.choice([1, 2])
    got, _ = takes(tray, order)
    ans = sum(got[who].values())
    g = order[who]
    text = (_story(names) + f"First {names[order[0]]} goes, then {names[order[1]]}, then {names[order[2]]}. "
            f"How many cookies does <b>{names[g]}</b> take?")
    alone = sum(n for t, n in tray.items() if t[RULES[g][0]] == RULES[g][1])
    sol = (f"Cross out what the girls before {names[g]} take first. Of her cookies only {ans} {'is' if ans == 1 else 'are'} still on "
           f"the tray (she would get {alone} if she went first).")
    mistakes = [(alone, f"give {names[g]} all her cookies, as if she went first"),
                (sum(tray.values()) - ans, "count all the other cookies")]
    for x in order[:who]:                       # forgot one girl who went before
        rest = [o for o in order if o != x]
        mistakes.append((sum(takes(tray, rest)[0][rest.index(g)].values()), f"forget what {names[x]} took before her"))
    for o in permutations(range(3)):            # thought another girl went before her
        if o.index(g) != who:
            mistakes.append((sum(takes(tray, list(o))[0][o.index(g)].values()), "mix up who went before her"))
    choices, ai = numeric_choices(ans, mistakes, rng, lo=0, order="asc")
    scene = animate_cookies(tray, order, names, who=g, ask="one")
    return Question(animation=scene, text=text, figure=tray_pic(tray), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, len(simulate(tray, order)[0][who])))


@variant(difficulty=2,
         key_idea="A cookie stays only if no girl wants it: check each kind of cookie against all three rules.")
def left_over(rng, harder):
    """Some cookies fit nobody: how many are left at the end, whatever the order?"""
    tray = random_tray(rng, harder, leftover=True)
    names = _names(rng)
    ans = tray[("round", "dark", "small")]
    text = (_story(names) + "We do not know in which order they go. How many cookies are still on the tray "
            "after all three girls have taken theirs?")
    sol = (f"A cookie stays only if it is not a heart, not white and not large: the small dark round ones. "
           f"There {'is' if ans == 1 else 'are'} {ans} of them - the order does not matter.")
    word = {"heart": "heart-shaped", "white": "white", "large": "large"}
    only = lambda g: sum(n for t, n in tray.items() if t[RULES[g][0]] == RULES[g][1]
                         and not any(t[RULES[h][0]] == RULES[h][1] for h in range(3) if h != g))
    mistakes = [(ans + only(g), f"forget that {names[g]} takes the {word[RULES[g][1]]} cookies") for g in range(3)]
    mistakes += [(0, "think every cookie gets taken"), (sum(tray.values()) - ans, "count the cookies that are taken")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=0, order="asc")
    lefts = {len(simulate(tray, o)[1]) for o in permutations(range(3))}
    value = lefts.pop() if len(lefts) == 1 else -1
    scene = animate_cookies(tray, (0, 1, 2), names, ask="left")
    return Question(animation=scene, text=text, figure=tray_pic(tray), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, value))


def _numbers_text(nums):
    return f"One of the girls takes {nums[0]} cookies, one takes {nums[1]} and one takes {nums[2]}. "


@variant(difficulty=2,
         key_idea="Try the orders one by one and keep track of what is still on the tray after each girl.")
def which_order(rng, harder):
    """The three numbers are known: in which order did the girls go?"""
    tray, order = unique_order(rng, harder)
    names = _names(rng)
    nums = sorted(sum(c.values()) for c in takes(tray, order)[0])
    others = [o for o in permutations(range(3)) if o != order]
    rng.shuffle(others)
    opts = others[:4] + [order]
    rng.shuffle(opts)
    text = (_story(names) + _numbers_text(nums) + "In which order did the girls take their cookies?")
    got = takes(tray, order)[0]
    sol = (f"Try the orders and count what is still on the tray. Only {_list(names, order)} gives "
           + ", ".join(f"{names[g]} {sum(got[i].values())}" for i, g in enumerate(order)) + ".")

    def check(i):
        return sorted(len(x) for x in simulate(tray, opts[i])[0]) == nums
    gives = lambda o: ", ".join(map(str, sorted(sum(c.values()) for c in takes(tray, o)[0])))
    scene = animate_cookies(tray, order, names, nums, first=_wrong_order(tray, order))
    return Question(animation=scene, text=text, figure=tray_pic(tray),
                    choices=Choices([_list(names, o) for o in opts], {i: f"miss that this order gives {gives(o)}"
                                                                      for i, o in enumerate(opts) if o != order}),
                    answer=opts.index(order), solution=sol, check=check)


@variant(difficulty=3,
         key_idea="Try the orders one by one, crossing out what each girl takes, until the numbers match.")
def how_many_one(rng, harder):
    """The three numbers are known: how many did one named girl take?"""
    tray, order = unique_order(rng, harder)
    names = _names(rng)
    got = takes(tray, order)[0]
    nums = sorted(sum(c.values()) for c in got)
    g = rng.randrange(3)
    ans = sum(got[order.index(g)].values())
    text = _story(names) + _numbers_text(nums) + f"How many cookies did <b>{names[g]}</b> take?"
    alone = sum(n for t, n in tray.items() if t[RULES[g][0]] == RULES[g][1])
    sol = (f"Try the orders one by one. Only {_list(names, order)} gives {nums[0]}, {nums[1]} and {nums[2]}. "
           f"So {names[g]} took {ans}.")
    mistakes = [(n, "give what another girl took") for n in nums if n != ans] + [
        (alone, f"give {names[g]} all her cookies, as if she went first")]
    mistakes += [(sum(takes(tray, list(o))[0][o.index(g)].values()), f"use an order that does not give {nums[0]}, {nums[1]} and {nums[2]}")
                 for o in permutations(range(3)) if tuple(o) != tuple(order)]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1, order="asc")

    def value():
        fits = [o for o in permutations(range(3))
                if sorted(len(x) for x in simulate(tray, o)[0]) == nums]
        vals = {len(simulate(tray, o)[0][o.index(g)]) for o in fits}
        return vals.pop() if len(vals) == 1 else -1
    scene = animate_cookies(tray, order, names, nums, who=g, ask="one", first=_wrong_order(tray, order))
    return Question(animation=scene, text=text, figure=tray_pic(tray), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, value()))


@variant(difficulty=3,
         key_idea="First find the order that gives the right numbers, crossing out what each girl takes, then look at the groups.")
def which_group(rng, harder):
    """The original: which group of cookies did one of the girls take?"""
    tray, order = unique_order(rng, harder)
    names = _names(rng)
    got = takes(tray, order)[0]
    nums = sorted(sum(c.values()) for c in got)
    real = [frozenset(c.items()) for c in got]
    small = [r for r in real if sum(n for _, n in r) <= 8]
    if not small:
        return which_group(rng, harder)
    right = rng.choice(small)
    pool, why = set(), {}
    for o in permutations(range(3)):
        for c in takes(tray, o)[0]:
            fc = frozenset(c.items())
            if sum(c.values()) and fc not in real:
                pool.add(fc)
                why.setdefault(fc, f"use an order that does not give {nums[0]}, {nums[1]} and {nums[2]}")
    for c in got:                               # near misses: one cookie more or less
        for t in TYPES:
            for d in (1, -1):
                cc = Counter(c)
                cc[t] += d
                if cc[t] >= 0 and cc[t] <= tray.get(t, 0):
                    fc = frozenset((+cc).items())
                    if fc not in real and sum(cc.values()) > 0:
                        pool.add(fc)
                        why.setdefault(fc, f"count one cookie too {'many' if d > 0 else 'few'}")
    pool = sorted((p for p in pool if sum(n for _, n in p) <= 8), key=lambda s: sorted(s))
    if len(pool) < 4:
        return which_group(rng, harder)
    rng.shuffle(pool)
    opts = pool[:4] + [right]
    rng.shuffle(opts)
    text = (_story(names) + _numbers_text(nums) + "Which of these groups of cookies did one of the girls take?")
    sol = (f"Try the orders. Only {_list(names, order)} gives {nums[0]}, {nums[1]} and {nums[2]}: "
           + ", ".join(f"{names[g]} takes {sum(got[i].values())}" for i, g in enumerate(order)) + ".")

    def draw(fc):
        return row_pic(sorted(Counter(dict(fc)).elements(), key=lambda t: (t[2] != "large", t[0], t[1])),
                       scale=17, tray=False, per_row=4)

    def check(i):
        want = sorted(Counter(dict(opts[i])).elements())
        for o in permutations(range(3)):
            got_o = simulate(tray, o)[0]
            if sorted(len(x) for x in got_o) == nums and any(x == want for x in got_o):
                return True
        return False
    scene = animate_cookies(tray, order, names, nums, ask="group", first=_wrong_order(tray, order))
    return Question(animation=scene, text=text, figure=tray_pic(tray), choices=Choices(list("ABCDE"), {i: why[o] for i, o in enumerate(opts) if o != right}),
                    choice_figures=[draw(o) for o in opts], answer=opts.index(right), solution=sol, check=check)

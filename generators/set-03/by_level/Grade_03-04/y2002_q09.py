"""2002 Q9 - balance: how many oranges does a melon weigh?

Original: one plate has 6 oranges, the other 2 melons. When one more melon
(like the others) is put on the orange plate, the balance is level.
6 oranges + 1 melon = 2 melons, so 1 melon = 6 oranges.  Answer: E.

Core skill: reasoning with a balance - taking the same thing off both sides,
substituting one kind of object for another, and turning a balance into a
"1 X = n Y" fact.
"""
import math

from kangaroo import Question, anim, numeric_choices, value_check, variant
from kangaroo.figures import column, row
from kangaroo.pictures import balance, legend
from kangaroo.solve import balance_weights, only

META = {
    "source": "set-03/by_level/Grade_03-04/2002 Q9",
    "skill": "Balance scales: remove equal things from both sides, substitute, scale up",
    "topics": ["logic", "arithmetic", "balance"],
    "keywords": ["balance scales", "weights"],
    "sticker": ("⚖️", "Balance boss"),   # earned when this skill is solid (website)
    "version": 4,
}

# (small, big) object names: singular, plural
PAIRS = [
    (("orange", "oranges"), ("melon", "melons")),
    (("apple", "apples"), ("pumpkin", "pumpkins")),
    (("plum", "plums"), ("pineapple", "pineapples")),
    (("marble", "marbles"), ("ball", "balls")),
    (("nut", "nuts"), ("coconut", "coconuts")),
]
# (big, medium, small) for chains
TRIPLES = [
    (("pumpkin", "pumpkins"), ("melon", "melons"), ("orange", "oranges")),
    (("watermelon", "watermelons"), ("pineapple", "pineapples"), ("apple", "apples")),
    (("bowling ball", "bowling balls"), ("football", "footballs"), ("tennis ball", "tennis balls")),
]


def n_of(k, names):
    return f"{k} {names[0] if k == 1 else names[1]}"


# ---------------------------------------------------------------- the animation (practice website)
SIZE = {"dot": 0.62, "ball": 1.45, "box": 1.05}
PAN, HALF = 5.6, 3.3                                  # the width of a plate, half the beam
GROUPS = ["#ffd166", "#a9d2f5", "#b9e3b0", "#f4a09a"]


class Scale:
    """A balance whose plates move with everything on them. on: [left, right], lists of actor names."""

    def __init__(self, left, right, tilt=0, names=()):
        """names: [(kind, name)] for the legend."""
        self.kind, self.n = {}, 0
        self.sc = sc = anim.Scene(2 * HALF + PAN + 0.4, 9.7, scale=34, margin=8)
        self.cx, self.by, self.tilt = HALF + PAN / 2 + 0.2, 4.1, tilt
        slot = (2 * HALF + PAN + 0.4) / max(2, len(names))
        sc.actor("foot", [anim.rect(self.cx - 1.4, 1.7, 2.8, 0.3, fill="#bbb"),
                          anim.poly([(self.cx - 0.6, 2), (self.cx + 0.6, 2), (self.cx, self.by)], fill="#bbb")]
                 + [s for i, (k, name) in enumerate(names) for s in
                    (self._shape(k, 0.8 + i * slot, 0.75), anim.text(1.75 + i * slot + 0.1 * len(name), 0.75, name, 15))])
        sc.actor("beam", [anim.rect(-HALF, -0.07, 2 * HALF, 0.14, fill="#555")], x=self.cx, y=self.by)
        for i in (0, 1):
            sc.actor(f"pan{i}", [anim.rect(-0.04, 0, 0.08, 0.7, fill="#555"), anim.poly([(-PAN / 2, 0.95), (-PAN / 2 + 0.25, 0.7),
                     (PAN / 2 - 0.25, 0.7), (PAN / 2, 0.95), (PAN / 2 - 0.2, 0.82), (-PAN / 2 + 0.2, 0.82)], fill="#555")],
                     x=self._pan(i)[0], y=self._pan(i)[1])
        self.on = [[self.new(k) for k in side] for side in (left, right)]
        self.moves()                                          # puts everything in its place
        for a, (x, y) in self.place.items():
            self._at(a, x, y)
        if tilt:                                              # the beam starts tilted
            sc.data["actors"][1]["at"]["r"] = 8 * tilt

    def _at(self, name, x, y):
        a = next(a for a in self.sc.data["actors"] if a["id"] == name)
        a["at"].update(self.sc._px({"x": x, "y": y}))

    def _shape(self, kind, x, y):
        s = SIZE[kind] / 2
        if kind == "box":
            return anim.rect(x - s, y - s, 2 * s, 2 * s, fill="#c9b8e8")
        return anim.poly(anim.disc(x, y, s, 20), fill="#8a6d4b" if kind == "dot" else "#fff")

    def new(self, kind):
        self.n += 1
        name = f"{kind}{self.n}"
        self.kind[name] = kind
        self.sc.actor(name, [self._shape(kind, 0, 0)], o=1)
        return name

    def _pan(self, i):
        t = math.radians(8 * self.tilt) * (1 if i else -1)
        return self.cx + (HALF if i else -HALF), self.by - HALF * math.sin(t)

    def moves(self, groups=0):
        """Everything to its place on the plates (big things at the bottom). groups: the small things on that many piles."""
        out, self.place = [], {}
        for i, items in enumerate(self.on):
            px, py = self._pan(i)
            out.append(anim.move(f"pan{i}", y=py))
            y0 = py + 0.82
            if groups and any(self.kind[a] == "dot" for a in items):
                for g in range(groups):
                    mine, wide = items[g::groups], 2 if groups > 2 else 3
                    for j, a in enumerate(mine):
                        self.place[a] = (px + (g - (groups - 1) / 2) * PAN / groups + (j % wide - (wide - 1) / 2) * 0.66,
                                         y0 + 0.31 + (j // wide) * 0.64)
                continue
            dots = [a for a in items if self.kind[a] == "dot"]
            big = [a for a in items if a not in dots]
            wide = sum(SIZE[self.kind[a]] + 0.06 for a in big)
            cols = int((PAN - 0.3 - wide) / 0.66)
            if big and dots and cols and -(-len(dots) // cols) <= (6 if cols > 2 else 3):      # the small ones next to the big
                x = px - (wide + min(cols, len(dots)) * 0.66) / 2
                for a in big:
                    b = SIZE[self.kind[a]]
                    self.place[a] = (x + b / 2 + 0.03, y0 + b / 2)
                    x += b + 0.06
                for j, a in enumerate(dots):
                    self.place[a] = (x + 0.33 + j % cols * 0.66, y0 + 0.31 + j // cols * 0.63)
                continue
            rows, x = [[]], 0
            for a in big + dots:
                w = SIZE[self.kind[a]] + 0.06
                if rows[-1] and x + w > PAN - 0.3:
                    rows.append([])
                    x = 0
                rows[-1].append(a)
                x += w
            for r in rows:
                if not r:
                    continue
                x = px - sum(SIZE[self.kind[a]] + 0.06 for a in r) / 2
                for a in r:
                    s = SIZE[self.kind[a]]
                    self.place[a] = (x + s / 2 + 0.03, y0 + s / 2)
                    x += s + 0.06
                y0 += max(SIZE[self.kind[a]] for a in r)
        return out + [anim.move(a, x=x, y=y, o=1) for a, (x, y) in self.place.items()]

    def balance_to(self, tilt):
        """The beam turns; call before moves()."""
        deg, self.tilt = 8 * (tilt - self.tilt), tilt
        return [anim.turn(["beam"], (self.cx, self.by), deg)] if deg else []

    def take(self, i, kind, n):
        """Take n things off plate i: they fade away upwards."""
        gone = [a for a in self.on[i] if self.kind[a] == kind][-n:] if n else []
        self.on[i] = [a for a in self.on[i] if a not in gone]
        return [anim.move(a, by=(0, 1.2), o=0) for a in gone]

    def swap(self, i, kind, for_kind, n):
        """Every `kind` on plate i becomes n of `for_kind`. -> the phases."""
        old = [a for a in self.on[i] if self.kind[a] == kind]
        rest = [a for a in self.on[i] if a not in old]
        new = [(self.new(for_kind), a) for a in old for _ in range(n)]
        for a, was in new:                                    # they come out of the big one
            self._at(a, *self.place[was])
            next(x for x in self.sc.data["actors"] if x["id"] == a)["at"]["o"] = 0
        self.on[i] = rest + [a for a, _ in new]
        here = [anim.move([a for a, _ in new], o=1), anim.move(old, o=0)]
        return [here, self.moves()]

    def share(self, i, groups):
        """The small things on plate i on equal piles, one pile and one big thing in each colour."""
        big, small = [a for a in self.on[1 - i]], self.on[i]
        paint = [anim.move([a for a in small[g::groups]] + [big[g]], f=GROUPS[g]) for g in range(groups)]
        return [self.moves(groups), paint]


def animate_add(a, q, r, m, sm, bg):
    """r big things on the light plate make it level; take them off both plates again, then share."""
    s = Scale(["dot"] * a, ["ball"] * q, tilt=1, names=[("dot", sm[0]), ("ball", bg[0])])
    d = q - r
    s.sc.step(f"{n_of(a, sm)} on the left, {n_of(q, bg)} on the right. The right plate is heavier.")
    new = [s.new("ball") for _ in range(r)]
    for b in new:
        s._at(b, s.cx, 8)
        next(x for x in s.sc.data["actors"] if x["id"] == b)["at"]["o"] = 0
    s.on[0] += new
    s.sc.step(f"Put {n_of(r, bg)} on the left plate: now the balance is level.", s.balance_to(0) + s.moves(), ms=1500)
    s.sc.step(f"Take {n_of(r, bg)} off both plates. It stays level!", s.take(0, "ball", r) + s.take(1, "ball", r), s.moves())
    s.sc.step(f"Left on the plates: {n_of(a, sm)} and {n_of(d, bg)}. They weigh the same.")
    _share_out(s, 0, a, d, m, sm, bg)
    return s.sc.data


def _share_out(s, small_side, dots, d, m, sm, bg):
    if d > 1:
        s.sc.step(f"Share the {dots} {sm[1]} among the {d} {bg[1]}: {dots} ÷ {d} = {m}.", *s.share(small_side, d))
    s.sc.step(f"One {bg[0]} weighs the same as {n_of(m, sm)}.")


def animate_both(L, R, m, sm, bg):
    """Take what both plates have in common off both, then share."""
    s = Scale(L, R, names=[("dot", sm[0]), ("ball", bg[0])])
    balls, dots = min(L.count("ball"), R.count("ball")), min(L.count("dot"), R.count("dot"))
    s.sc.step("The balance is level. When we take the same things off both plates, it stays level.")
    if balls:
        s.sc.step(f"Take {n_of(balls, bg)} off both plates.", s.take(0, "ball", balls) + s.take(1, "ball", balls), s.moves())
    if dots:
        s.sc.step(f"Take {n_of(dots, sm)} off both plates.", s.take(0, "dot", dots) + s.take(1, "dot", dots), s.moves())
    side = 0 if L.count("dot") > R.count("dot") else 1
    d, left = abs(L.count("ball") - R.count("ball")), abs(L.count("dot") - R.count("dot"))
    s.sc.step(f"Left on the plates: {n_of(left, sm)} and {n_of(d, bg)}. They weigh the same.")
    _share_out(s, side, left, d, m, sm, bg)
    return s.sc.data


def animate_chain(n, k, c, big, med, sml):
    s = Scale(["ball"], ["box"] * n, names=[("ball", big[0]), ("box", med[0]), ("dot", sml[0])])
    s.sc.step(f"One {big[0]} weighs as much as {n_of(n, med)}.")
    s.sc.step(f"One {med[0]} weighs as much as {n_of(k, sml)}. So swap every {med[0]} for {n_of(k, sml)}: it stays level.",
              *s.swap(1, "box", "dot", k))
    s.sc.step(f"Now there are {n} × {k} = {n * k} {sml[1]}. One {big[0]} weighs as much as {n * k} {sml[1]}."
              + (f" So {n_of(c, big)}: {c} × {n * k} = {c * n * k} {sml[1]}." if c > 1 else ""))
    return s.sc.data


def animate_grams(a, b, k, w, W, ask_big, sm, bg):
    s = Scale(["ball"] * a + ["dot"] * b, [], names=[("dot", sm[0]), ("ball", bg[0])])
    s.sc.actor("weight", [anim.rect(-1.5, 0, 3, 1.3, fill="#dfe3e8"), anim.text(0, 0.65, f"{W} g", 20)],
               x=s._pan(1)[0], y=s.by + 0.82)
    units = a * k + b
    s.sc.step(f"{n_of(a, bg)} and {n_of(b, sm)} weigh {W} g together.")
    s.sc.step(f"One {bg[0]} weighs as much as {n_of(k, sm)}. So swap every {bg[0]} for {n_of(k, sm)}: the weight stays the same.",
              *s.swap(0, "ball", "dot", k))
    s.sc.step(f"Now there are only {sm[1]}: {a} × {k} + {b} = {units}. They weigh {W} g.")
    s.sc.step(f"One {sm[0]} weighs {W} ÷ {units} = {w} g." + (f" One {bg[0]} is {k} of them: {k} × {w} = {k * w} g." if ask_big else ""))
    return s.sc.data


def animate_missing(a, b, c, k, ans, sm, bg):
    s = Scale(["ball"] * a + ["dot"] * b, ["dot"] * c, tilt=-1, names=[("dot", sm[0]), ("ball", bg[0])])
    s.sc.step(f"One {bg[0]} weighs as much as {n_of(k, sm)}. Swap every {bg[0]} for {n_of(k, sm)}.", *s.swap(0, "ball", "dot", k))
    s.sc.step(f"The left plate is worth {a} × {k}{f' + {b}' if b else ''} = {n_of(a * k + b, sm)}. On the right there "
              f"{'is' if c == 1 else 'are'} only {c}.")
    new = [s.new("dot") for _ in range(ans)]
    for x in new:
        s._at(x, s.cx + HALF, 7.5)
        next(y for y in s.sc.data["actors"] if y["id"] == x)["at"]["o"] = 0
    s.on[1] += new
    s.sc.step(f"Put {sm[1]} on the right plate until it is level: {a * k + b} - {c} = {ans}.", s.balance_to(0) + s.moves(), ms=1500)
    s.sc.step(f"{n_of(ans, sm)} must be added.")
    return s.sc.data


@variant(difficulty=1,
         key_idea="Take the same things off both plates and the balance stays level; then look at what is left on each side.")
def one_more_balances(rng, harder):
    """The original: adding r big items to the small side makes it level."""
    (sm, bg) = rng.choice(PAIRS)
    q = rng.choice([2, 3, 3, 4] if harder else [2, 2, 3])
    r = rng.randint(1, q - 1)
    d = q - r
    m = rng.randint(2, 9 if harder else 6)
    a = m * d
    fig = balance(["dot"] * a, ["ball"] * q, tilt=1,
                  legend=[("dot", sm[0]), ("ball", bg[0])], scale=12)
    more = "one more" if r == 1 else f"{r} more"
    text = (f"On one plate of a balance there are {a} {sm[1]} and on the other there are "
            f"{q} {bg[1]}. When we put {more} {bg[0] if r == 1 else bg[1]}, exactly like the others, "
            f"on the plate with the {sm[1]}, the balance is level.")
    after = f"One {bg[0]} weighs the same as how many {sm[1]}?"
    sol = (f"Take {r} {bg[0] if r == 1 else bg[1]} off both plates: {a} {sm[1]} balance "
           f"{q} − {r} = {d} {bg[0] if d == 1 else bg[1]}"
           + (f". So one {bg[0]} = {a} {sm[1]}." if d == 1 else
              f". So one {bg[0]} = {a} ÷ {d} = {m} {sm[1]}."))
    big = bg[0] if r == 1 else bg[1]
    mistakes = [(a, f"use all {a} {sm[1]} for one {bg[0]}"),
                (a // q if a % q == 0 else -1, f"share the {sm[1]} among the {q} {bg[1]} on the other plate"),
                (a // (q + r) if a % (q + r) == 0 else -1, f"share the {sm[1]} among all {q + r} {bg[1]}"),
                (a // r if a % r == 0 else -1, f"share the {sm[1]} among the {big} that were added"),
                (a + r, f"add {r} to the {a} {sm[1]}"), (a - r, f"take {r} away from the {sm[1]}"),
                (q, f"count the {bg[1]} on the other plate"),
                (d, f"stop after taking the {big} off both plates"), (q + r, f"count all the {bg[1]}")]
    choices, ai = numeric_choices(m, mistakes, rng, unit=sm, lo=1)
    w = only(balance_weights([(["dot"] * a + ["ball"] * r, ["ball"] * q)], ["dot", "ball"], {"dot": 1}, 100))
    scene = animate_add(a, q, r, m, sm, bg)
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, w["ball"]))


@variant(difficulty=2,
         key_idea="Take away what both plates have in common, then share out what is left.")
def both_sides(rng, harder):
    """Both kinds of object on both plates - remove what is common."""
    (sm, bg) = rng.choice(PAIRS)
    d = rng.choice([1, 2] if harder else [1, 1, 2])
    m = rng.randint(2, 6 if harder else 4)
    a2 = rng.randint(1, 2)
    a1 = a2 + d
    b1 = rng.randint(1, 3)
    b2 = b1 + m * d
    if harder and rng.random() < 0.5:     # swap sides for variety
        L, R = (["ball"] * a2 + ["dot"] * b2), (["ball"] * a1 + ["dot"] * b1)
        lt = f"{n_of(a2, bg)} and {n_of(b2, sm)}"
        rt = f"{n_of(a1, bg)} and {n_of(b1, sm)}"
    else:
        L, R = (["ball"] * a1 + ["dot"] * b1), (["ball"] * a2 + ["dot"] * b2)
        lt = f"{n_of(a1, bg)} and {n_of(b1, sm)}"
        rt = f"{n_of(a2, bg)} and {n_of(b2, sm)}"
    fig = balance(L, R, tilt=0, legend=[("dot", sm[0]), ("ball", bg[0])], scale=12)
    text = f"The balance is level: {lt} on one plate, {rt} on the other."
    after = f"One {bg[0]} weighs the same as how many {sm[1]}?"
    sol = (f"Take {n_of(a2, bg)} and {n_of(b1, sm)} off both plates. Left: "
           f"{n_of(d, bg)} = {n_of(b2 - b1, sm)}"
           + (f"." if d == 1 else f", so one {bg[0]} = {b2 - b1} ÷ {d} = {m}."))
    ex = lambda top, bot: top // bot if top % bot == 0 else -1     # an exact share, or nothing
    mistakes = [(b2, f"forget to take {n_of(b1, sm)} off both plates"),
                (b2 - b1, f"stop before sharing among the {d} {bg[1]} that are left"),
                (b1 + b2, f"add the {sm[1]} of both plates"),
                (ex(b2 - b1, a1), f"share among all {a1} {bg[1]} instead of the {d} that {'is' if d == 1 else 'are'} left"),
                (ex(b2, a1), f"share all {b2} {sm[1]} among the {a1} {bg[1]}"),
                (ex(b2 - b1, a1 + a2), f"share among the {bg[1]} of both plates"),
                (ex(b1 + b2, d), f"add the {sm[1]} of both plates instead of taking them away"),
                (d, f"count the {bg[1]} that are left")]
    choices, ai = numeric_choices(m, mistakes, rng, unit=sm, lo=1)
    w = only(balance_weights([(L, R)], ["dot", "ball"], {"dot": 1}, 100))
    scene = animate_both(L, R, m, sm, bg)
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, w["ball"]))


@variant(difficulty=2,
         key_idea="Swap step by step: first each big one for middle ones, then each middle one for small ones.")
def chain(rng, harder):
    """Two balances: big = n medium, medium = k small. Swap twice."""
    big, med, sml = rng.choice(TRIPLES)
    n = rng.randint(2, 3)
    k = rng.randint(2, 4 if harder else 3)
    c = rng.choice([2, 3]) if harder else 1
    b1 = balance(["ball"], ["box"] * n, scale=10)
    b2 = balance(["box"], ["dot"] * k, scale=10)
    fig = column([row([b1, b2], gap=24), legend([("ball", big[0]), ("box", med[0]), ("dot", sml[0])])], gap=4)
    text = (f"The two balances are level. One {big[0]} weighs as much as {n} {med[1]}, "
            f"and one {med[0]} weighs as much as {k} {sml[1]}.")
    after = f"How many {sml[1]} weigh as much as {n_of(c, big)}?"
    ans = c * n * k
    sol = (f"One {big[0]} = {n} {med[1]} = {n} × {k} = {n*k} {sml[1]}"
           + (f"; {c} {big[1]} = {c} × {n*k} = {ans} {sml[1]}." if c > 1 else "."))
    mistakes = [(c * (n + k), f"add {n} and {k} instead of multiplying"),
                (c * n, f"stop at the {med[1]}"), (c * k, f"swap each {big[0]} straight for {k} {sml[1]}"),
                (n * k, f"work out one {big[0]} and forget there are {c}"),
                (c + n + k, "add all the numbers in the question"), (c * n * k + c * n, f"count the {med[1]} too")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    w = only(balance_weights([(["ball"], ["box"] * n), (["box"], ["dot"] * k)], ["dot", "box", "ball"],
                             {"dot": 1}, 20))
    scene = animate_chain(n, k, c, big, med, sml)
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, c * w["ball"]))


@variant(difficulty=3,
         key_idea="Swap every big one for small ones first, so all the weight is in small ones, then divide.")
def grams(rng, harder):
    """From a balance fact to real weights."""
    (sm, bg) = rng.choice(PAIRS[:3])
    k = rng.randint(2, 5)
    a = rng.randint(1, 3)
    b = rng.randint(1, 4)
    w = rng.choice([50, 100, 150, 200] if not harder else [75, 120, 125, 150, 250])
    units = a * k + b
    W = units * w
    fig = balance(["ball"], ["dot"] * k, legend=[("dot", sm[0]), ("ball", bg[0])], scale=12)
    ask_big = rng.random() < 0.4
    text = (f"The balance shows that one {bg[0]} weighs as much as {k} {sm[1]}. "
            f"{n_of(a, bg).capitalize()} and {n_of(b, sm)} weigh {W} g altogether.")
    after = f"How much does one {bg[0] if ask_big else sm[0]} weigh?"
    ans = k * w if ask_big else w
    sol = (f"Swap each {bg[0]} for {k} {sm[1]}: {a} × {k} + {b} = {units} {sm[1]} weigh {W} g. "
           f"One {sm[0]}: {W} ÷ {units} = {w} g"
           + (f"; one {bg[0]}: {k} × {w} = {k*w} g." if ask_big else "."))
    ex = lambda top, bot: top // bot if top % bot == 0 else -1     # an exact share, or nothing
    wrong = [(ex(W, a + b), f"share the {W} g among all {a + b} fruits as if they weighed the same"),
             (W, "give the weight of everything together"),
             (ex(W, b), f"share the {W} g among the {sm[1]} only"), (units, f"give the number of {sm[1]}, not the weight")]
    if ask_big:
        wrong += [(w, f"give the weight of one {sm[0]}"), (ex(W, a), f"give all the weight to the {bg[1]}"),
                  (k * ex(W, a * k + b + k), f"swap the {bg[1]} for {k + 1} {sm[1]} each instead of {k}"),
                  (k * ex(W, a * k + b - k), f"swap the {bg[1]} for {k - 1} {sm[1]} each instead of {k}")]
    else:
        wrong += [(k * w, f"give the weight of one {bg[0]}"), (ex(W, a * k), f"forget to count the {n_of(b, sm)}"),
                  (ex(W, k + b), f"swap only one {bg[0]} for {sm[1]}"),
                  (ex(W, a + b * k), f"swap the wrong fruit: each {sm[0]} for {k} {bg[1]}")]
    choices, ai = numeric_choices(ans, wrong, rng, unit="g", lo=10, step=25 if w % 25 == 0 else 5)
    small = only(g for g in range(1, W + 1) if a * (k * g) + b * g == W)
    scene = animate_grams(a, b, k, w, W, ask_big, sm, bg)
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, k * small if ask_big else small))


@variant(difficulty=3,
         key_idea="Swap each big one for small ones to find what the left plate is worth, then see how many the right plate is missing.")
def what_to_add(rng, harder):
    """Second balance is missing some small items - how many to add?"""
    (sm, bg) = rng.choice(PAIRS)
    k = rng.randint(2, 4)
    a = rng.randint(1, 2 if not harder else 3)
    b = rng.randint(0, 3)
    c = rng.randint(1, a * k + b - 1)
    ans = a * k + b - c
    b1 = balance(["ball"], ["dot"] * k, scale=9)
    b2 = balance(["ball"] * a + ["dot"] * b, ["dot"] * c, tilt=-1, scale=9, right_extra="?")
    fig = column([row([b1, b2], gap=24), legend([("dot", sm[0]), ("ball", bg[0])])], gap=4)
    text = (f"The first balance is level. On the second balance there "
            f"{'is' if a == 1 else 'are'} {n_of(a, bg)}"
            + (f" and {n_of(b, sm)}" if b else "") + f" on the left and {n_of(c, sm)} on the right.")
    after = f"How many {sm[1]} must be added to the right plate to make it level?"
    sol = (f"One {bg[0]} = {k} {sm[1]}, so the left plate is worth {a} × {k}"
           + (f" + {b}" if b else "") + f" = {a*k + b} {sm[1]}. "
           f"The right plate has {c}, so add {a*k + b} − {c} = {ans}.")
    mistakes = [(a * k + b, f"forget the {n_of(c, sm)} already on the right"),
                (a * k - c, f"forget the {n_of(b, sm)} on the left"),
                (a + b - c, f"count each {bg[0]} as one {sm[0]}"),
                (a * k + b + c, f"add the {sm[1]} on the right instead of taking them away"),
                (a * k - b - c, f"take the {sm[1]} on the left away instead of adding them"),
                ((a + 1) * k + b - c, f"count one {bg[0]} too many"),
                (a * k, f"give only what the {bg[1]} are worth"), (a + b, f"count every fruit on the left as one {sm[0]}")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    big = only(balance_weights([(["ball"], ["dot"] * k)], ["dot", "ball"], {"dot": 1}, 20))["ball"]
    add = only(x for x in range(0, 100) if a * big + b == c + x)
    scene = animate_missing(a, b, c, k, ans, sm, bg)
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, add))

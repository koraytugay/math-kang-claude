"""2023 Q14 (Canada, Grade 5-6) - animals jumping round a ring of points: who lands exactly on F first?

Original: A rabbit, a beaver and a kangaroo are having a competition. The beaver moves one step at a time,
the rabbit moves two steps at a time and the kangaroo moves three steps at a time. They all start from the
point marked S. The winner is the animal who lands exactly on the point marked F in the smallest number of
complete moves. Who wins the competition?
(A) the beaver  (B) the rabbit  (C) the kangaroo  (D) the kangaroo and the rabbit
(E) the kangaroo and the beaver
[Picture: an oval ring of 22 points, S at the top and F at the bottom, 11 steps from S either way.]
Answer (answer key): E. The beaver needs 11 moves. The rabbit only lands on every second point and F is an
odd number of steps away, so it never lands on F. The kangaroo jumps past F (9, 12) and lands on F after
going round once more: 33 = 22 + 11 steps, 11 moves. The beaver and the kangaroo tie.

Core skill: a jumper on a ring does not have to stop when it passes F - it keeps going round and may land on
F later, or never. Kids pick the biggest jumper ("3 at a time is fastest", answer C), or forget that the
rabbit can never land on an odd point (D).

In the contest F is opposite S, so the direction does not matter. Our variants with F elsewhere draw an arrow:
all animals go round that way. `check` walks every animal point by point round the drawn ring (both ways when
F is opposite S) and finds who lands on F first.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
import math
from math import gcd

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import numeric_choices, text_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q14",
    "skill": "Jumping round a ring: an animal that jumps past F keeps going round and may land on F later - "
             "or never. Work out for each animal when it really lands on F",
    "topics": ["patterns", "logic", "counting"],
    "keywords": ["jumping round a ring", "landing on F", "laps"],
    "sticker": ("🐾", "Lap hopper"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "aligned", "aligned"),
    "version": 2,
}

CONTEST = [("beaver", 1), ("rabbit", 2), ("kangaroo", 3)]
ANIMALS = ["frog", "squirrel", "grasshopper", "deer", "fox", "mouse", "hedgehog", "goat"]
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
INF = 10 ** 9


# ------------------------------------------------------------------ the ring
def walk(n, f, a, both_ways):
    """Moves until an animal with jumps of `a` first stands on point f (points 0..n-1, S = 0), found by
    walking point by point; None if it never does. both_ways: it may go either way round (any mix)."""
    dist, frontier = {0: 0}, [0]
    while frontier:
        nxt = []
        for p in frontier:
            for step in ((a, -a) if both_ways else (a,)):
                q = p
                for _ in range(abs(step)):                  # one point at a time
                    q = (q + (1 if step > 0 else -1)) % n
                if q not in dist:
                    dist[q] = dist[p] + 1
                    nxt.append(q)
        frontier = nxt
    return dist.get(f)


class Race:
    """Animals [(name, jump)] on a ring of n points, F is d steps from S (clockwise, or opposite S)."""

    def __init__(self, n, d, animals, arrow):
        self.n, self.d, self.animals, self.arrow = n, d, animals, arrow

    def moves(self, a):
        """Moves for a jump of a (worked out by sums, not by walking)."""
        for k in range(1, 2 * self.n + 1):
            if (a * k - self.d) % self.n == 0 or (not self.arrow and (a * k + self.d) % self.n == 0):
                return k
        return None

    def winners(self, moves):
        best = min(m for m in moves.values() if m is not None)
        return frozenset(x for x, m in moves.items() if m == best)

    def real(self):
        return {x: self.moves(a) for x, a in self.animals}

    def past_f(self):
        """Mistake: the animal is done as soon as it reaches or passes F."""
        return {x: -(-self.d // a) for x, a in self.animals}

    def first_trip(self):
        """Mistake: an animal that does not land on F on its first trip never does."""
        return {x: (self.d // a if self.d % a == 0 else None) for x, a in self.animals}

    def walked(self):
        return {x: walk(self.n, self.d, a, not self.arrow) for x, a in self.animals}

    def oval(self, rx=1.6, ry=0.95, n=400):
        """The ring's outline, and at(fraction of the way round, clockwise from the top) -> point."""
        pts = [(rx * math.sin(2 * math.pi * i / n), ry * math.cos(2 * math.pi * i / n)) for i in range(n + 1)]
        length = [0.0]
        for p, q in zip(pts, pts[1:]):
            length.append(length[-1] + math.dist(p, q))

        def at(frac):            # point at this fraction of the way round, clockwise from the top
            t = frac * length[-1]
            i = next(j for j in range(1, n + 1) if length[j] >= t)
            (x0, y0), (x1, y1) = pts[i - 1], pts[i]
            u = (t - length[i - 1]) / (length[i] - length[i - 1])
            return x0 + u * (x1 - x0), y0 + u * (y1 - y0)
        return pts, at

    def draw(self):
        rx, ry = 1.6, 0.95
        pts, at = self.oval(rx, ry)
        f = Fig(2 * rx + 0.4, 2 * ry + 0.6, max_px=170, margin=6)
        cx, cy = rx + 0.2, ry + 0.3
        f.polyline([(cx + x, cy + y) for x, y in pts], width=0.7)
        for i in range(self.n):
            x, y = at(i / self.n)
            if i in (0, self.d):
                f.circle(cx + x, cy + y, 0.15, fill=colors.white, width=0.8)
                f.text(cx + x, cy + y, "S" if i == 0 else "F", size=10)
            else:
                f.circle(cx + x, cy + y, 0.05, fill=colors.white, width=0.6)
        if self.arrow:           # a curved arrow just outside the ring, going clockwise from S
            out = [(cx + 1.17 * x, cy + 1.17 * y) for x, y in (at(0.025 + 0.06 * j / 10) for j in range(11))]
            f.polyline(out, width=0.8)
            (x0, y0), (x1, y1) = out[-2], out[-1]
            ux, uy = (x1 - x0) / math.dist(out[-2], out[-1]), (y1 - y0) / math.dist(out[-2], out[-1])
            s = 0.09
            f.poly([(x1 + ux * s, y1 + uy * s), (x1 - uy * s * 0.6, y1 + ux * s * 0.6),
                    (x1 + uy * s * 0.6, y1 - ux * s * 0.6)], fill=colors.black, width=0.5)
        return f.drawing()


# ------------------------------------------------------------------ the animation (practice website)
FACES = {"frog": "🐸", "squirrel": "🐿️", "grasshopper": "🦗", "deer": "🦌", "fox": "🦊", "mouse": "🐭",
         "hedgehog": "🦔", "goat": "🐐", "rabbit": "🐰", "beaver": "🦫", "kangaroo": "🦘"}


def disc(x, y, r, fill="#fff"):
    return anim.poly([(x + r * math.cos(math.pi * i / 10), y + r * math.sin(math.pi * i / 10)) for i in range(20)],
                     fill=fill, width=1.2)


def animate(r):
    """Every animal hops round the ring, one after the other; each landing gets the number of the move."""
    rx, ry = 3.2, 2.1
    pts, at = r.oval(rx, ry)
    sc = anim.Scene(2 * rx + 1.4, 2 * ry + 1.4, scale=52, margin=10)
    cx, cy = rx + 0.7, ry + 0.7
    ring = [at(i / r.n) for i in range(r.n)]

    def off(i, d):                                   # d outside (or inside, d < 0) the ring at point i
        x, y = ring[i]
        nx, ny = x / rx ** 2, y / ry ** 2
        s = d / math.hypot(nx, ny)
        return cx + x + nx * s, cy + y + ny * s
    shapes = [anim.poly([(cx + x, cy + y) for x, y in pts[:-1:8]], fill="none", width=1.2)]
    for i, (x, y) in enumerate(ring):
        if i in (0, r.d):
            shapes += [disc(cx + x, cy + y, 0.26, "#fff" if i == 0 else "#ffe27a"),
                       anim.text(cx + x, cy + y, "F" if i else "S", size=18)]
        else:
            shapes.append(disc(cx + x, cy + y, 0.08))
    sc.actor("ring", shapes)
    one = len(r.animals) == 1
    for j, (x, _) in enumerate(r.animals):           # waiting in the middle, the hopping one starts at S
        px, py = off(0, -0.55) if one else (cx + 1.1 * (j - 1), cy)
        sc.actor(f"a{j}", [anim.text(0, 0, FACES[x], size=34)], x=px, y=py)
    if one:
        x, a = r.animals[0]
        sc.step(f"The {x} moves {steps(a)} at a time and must land exactly on F. We number every landing.")
    else:
        sc.step("One animal after the other goes round the ring. We number every landing and look: "
                "when does it land exactly on F?")
    results = []
    for j, (x, a) in enumerate(r.animals):
        me, k, marks = f"a{j}", r.moves(a), []
        if not one:
            sx, sy = off(0, -0.55)
            sc.step(f"The {x} starts at S and moves {steps(a)} at a time.", [anim.move(me, x=sx, y=sy)])
        last = k or r.n // gcd(a, r.n)               # never on F: until it is back on S
        hops = []
        for m in range(1, last + 1):
            i = m * a % r.n
            tx, ty = off(i, -0.55)
            mx, my = off(i, 0.5)
            sc.actor(f"m{j}_{m}", [anim.text(0, 0, m, size=17)], x=mx, y=my, o=0)
            marks.append(f"m{j}_{m}")
            hops.append([anim.move(me, x=tx, y=ty, hop=0.45), anim.move(marks[-1], o=1)])
        ms = max(330, min(650, 6500 // last))
        over = r.d // a + 1                          # the move that goes past F on the first trip
        if k == r.d // a and r.d % a == 0:
            sc.step(f"Move {k} lands exactly on F.", *hops, ms=ms)
            results.append(f"the {x} {k} {'move' if k == 1 else 'moves'}")
        else:
            sc.step(f"Move {over} jumps over F. That is not landing on F, so the {x} keeps going round.",
                    *hops[:over], ms=ms)
            if k:
                sc.step(f"On the next trip it lands on other points. Move {k} lands exactly on F!" if (k * a - r.d) == r.n
                        else f"It keeps going round. Move {k} lands exactly on F!", *hops[over:], ms=ms)
                results.append(f"the {x} {k} moves")
            else:
                sc.step(f"Now the {x} is back on S. From here it lands on the same points again and again, "
                        "so it never lands on F.", *hops[over:], ms=ms)
                results.append(f"the {x} never")
        if not one:
            sc.step(f"So: {results[-1]}.", [anim.move(marks, o=0), anim.move(me, x=cx + 1.1 * (j - 1), y=cy)])
    if one:
        rounds = (k * a - r.d) // r.n
        way = {0: "", 1: f" = once round ({r.n}) + {r.d}", 2: f" = twice round (2 × {r.n}) + {r.d}"}[rounds]
        sc.step(f"Exactly on F after {k} moves: {k} × {a} = {k * a} steps{way}.")
    else:
        sc.step("Landing exactly on F: " + ", ".join(results) + ".")
    return sc.data


# ------------------------------------------------------------------ words
def steps(k):
    return f"{WORDS[k] if k < len(WORDS) else k} {'step' if k == 1 else 'steps'}"


def jumps_text(animals):
    parts = [f"the {x} moves {steps(a)} at a time" for x, a in animals]
    s = ", ".join(parts[:-1]) + " and " + parts[-1]
    return s[0].upper() + s[1:] + "."


def intro(r, lead):
    text = lead + " " + jumps_text(r.animals) + " They all start from the point marked S."
    if r.arrow:
        text += " They all go round the ring in the direction of the arrow."
    return text


RULE = (" The winner is the animal who lands exactly on the point marked F in the smallest number of "
        "complete moves.")


def ordinal(g):
    return {2: "2nd", 3: "3rd"}.get(g, f"{g}th")


def explain(r, x, a):
    """One sentence: when does this animal land on F?"""
    k = r.moves(a)
    if k is None:
        g = gcd(a, r.n)
        return (f"The {x} only ever lands on every {ordinal(g)} point from S, and F is {steps(r.d)} away, "
                f"so the {x} never lands on F.")
    if k * a == r.d:
        return f"The {x} needs {r.d} : {a} = {k} {'move' if k == 1 else 'moves'}."
    rounds = (k * a - r.d) // r.n
    return (f"The {x} jumps past F, keeps going round and lands on F after {k} moves: "
            f"{k} × {a} = {k * a} steps = {'once' if rounds == 1 else 'twice'} round ({r.n}) + {r.d}.")


def group(names):
    """Option text for a set of animals, in the order they are listed."""
    if not names:
        return "none of them"
    if len(names) == 3:
        return "all three"
    return " and ".join(f"the {x}" for x in names)


def winners_in(r, label):
    """The animals an option names (read from its text)."""
    if label == "all three":
        return frozenset(x for x, _ in r.animals)
    return frozenset(x for x, _ in r.animals if f"the {x}" in label)


def who_check(r, choices):
    walked = r.walked()
    best = min(m for m in walked.values() if m is not None)
    win = frozenset(x for x, m in walked.items() if m == best)
    return lambda i: winners_in(r, choices[i]) == win


def winner_choices(r, rng):
    """Text options for 'Who wins?' - every wrong one labelled with the mistake that gives it."""
    names = [x for x, _ in r.animals]
    real = r.real()
    win = r.winners(real)
    order = lambda s: [x for x in names if x in s]
    labels = {}
    past = r.winners(r.past_f())
    if past != win:
        labels[past] = "let the animals jump past F instead of landing exactly on it"
    trip = r.first_trip()
    if any(v is not None for v in trip.values()):
        t = r.winners(trip)
        if t != win:
            labels.setdefault(t, "stop each animal after its first trip, without letting it go round again")
    best = real[next(iter(win))]
    sets = [frozenset([x]) for x in names] + [frozenset(p) for p in
                                              [(names[0], names[1]), (names[0], names[2]), (names[1], names[2])]]
    sets.append(frozenset(names))
    for s in sets:
        if s == win or s in labels:
            continue
        never = [x for x in order(s) if real[x] is None]
        slower = [x for x in order(s) if real[x] is not None and real[x] > best]
        if never:
            labels[s] = f"forget that the {never[0]} can never land exactly on F"
        elif slower:
            x = slower[0]
            labels[s] = f"miss that the {x} needs {real[x]} moves, more than the winner"
        else:
            other = order(win - s)[0]
            labels[s] = f"miss that the {other} needs just as few moves"
    first = [s for s in (past, r.winners(trip) if any(v is not None for v in trip.values()) else None)
             if s is not None and s != win]
    rest = [s for s in labels if s not in first]
    rng.shuffle(rest)
    pick = list(dict.fromkeys(first + rest))[:4]
    return text_choices(group(order(win)), [(group(order(s)), labels[s]) for s in pick], rng)


def solution(r, end):
    return " ".join(explain(r, x, a) for x, a in r.animals) + " " + end


# ------------------------------------------------------------------ making races
def ring_race(rng, animals, lo, hi, trap=True):
    """F somewhere on the ring, the animals go clockwise. Every animal lands on F with at most one extra
    trip round, or never; the biggest-jumper guess is wrong (when trap)."""
    while True:
        n = rng.randint(lo, hi)
        d = rng.randint(n // 3 + 1, 2 * n // 3)
        r = Race(n, d, animals, arrow=True)
        real = r.real()
        if any(real[x] is not None and real[x] * a > n + d for x, a in animals):
            continue
        if all(v is None for v in real.values()):
            continue
        if not any(v is not None and v * a > d for (x, a), v in zip(animals, real.values())):
            continue                                       # nobody has to go round: no trap
        if trap and r.winners(r.past_f()) == r.winners(real):
            continue
        return r


def random_animals(rng, jumps):
    names = rng.sample(ANIMALS, 3)
    js = sorted(rng.sample(jumps, 3))
    return list(zip(names, js))


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="If a jump goes past F, keep going round the ring until a jump lands exactly on F.")
def one_animal(rng, harder):
    """One animal: how many moves until it lands exactly on F?"""
    while True:
        n = rng.randint(14, 22) if harder else rng.randint(10, 16)
        d = rng.randint(n // 3 + 1, 2 * n // 3)
        a = rng.choice([3, 4, 5] if harder else [3, 4])
        if d % a and (n + d) % a == 0:
            break
    x = rng.choice(["kangaroo", "frog", "grasshopper", "squirrel"])
    r = Race(n, d, [(x, a)], arrow=True)
    k = (n + d) // a
    text = (f"A {x} starts from the point marked S and moves {steps(a)} at a time round the ring, in the "
            f"direction of the arrow. It wants to land exactly on the point marked F.\n\n"
            f"How many moves does the {x} need?")
    mist = [(-(-d // a), "stop at the first jump that goes past F"),
            (d // a, "stop at the last jump before F"),
            (d, "count the steps to F, not the moves"),
            (n + d, "count the steps, not the moves"),
            (n // a, "count only the moves for one whole trip round")]
    choices, ai = numeric_choices(k, mist, rng)
    sol = explain(r, x, a)
    return Question(text=text, figure=r.draw(), animation=animate(r), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, walk(n, d, a, False)))


@variant(difficulty=1,
         key_idea="An animal that misses F can try again on the next trip round; only one that keeps landing "
                  "on the same points never gets there.")
def never_lands(rng, harder):
    """Which animal can never land on F?"""
    while True:
        animals = random_animals(rng, [2, 3, 4, 5, 6])
        r = ring_race(rng, animals, 14, 24 if harder else 18, trap=False)
        real = r.real()
        never = [x for x, _ in animals if real[x] is None]
        laps = [x for x, a in animals if real[x] is not None and real[x] * a > r.d]
        if len(never) == 1 and laps:
            break
    bad = never[0]
    names = [x for x, _ in animals]
    wrong = []
    for x in names:
        if x != bad:
            if x in laps:
                wrong.append((f"the {x}", f"give up on the {x} when it jumps past F the first time"))
            else:
                wrong.append((f"the {x}", f"miss that the {x} lands on F after {real[x]} moves"))
    wrong.append(("none of them", "think every animal lands on F if it keeps going round long enough"))
    y = laps[0]
    pair = [z for z in names if z in (bad, y)]
    wrong.append((group(pair), f"give up on the {y} when it jumps past F the first time"))
    choices, ai = text_choices(f"the {bad}", wrong, rng)
    text = (intro(r, "Three animals jump round a ring of points.")
            + "\n\nWhich animal can <b>never</b> land exactly on the point marked F?")
    walked = r.walked()
    truth = frozenset(x for x in names if walked[x] is None)
    chk = lambda i: (frozenset() if choices[i] == "none of them" else winners_in(r, choices[i])) == truth
    return Question(text=text, figure=r.draw(), animation=animate(r), choices=choices, answer=ai,
                    solution=solution(r, f"Only the {bad} never gets there."), check=chk)


@variant(difficulty=2,
         key_idea="Do not guess that the biggest jumper wins: check for each animal when it lands exactly on F.")
def contest(rng, harder):
    """The contest question: beaver, rabbit and kangaroo, F opposite S."""
    while True:
        n = 2 * rng.randint(8, 15 if harder else 13)
        r = Race(n, n // 2, CONTEST, arrow=False)
        win = r.winners(r.real())
        if r.winners(r.past_f()) != win or rng.random() < 0.15:
            break
    choices, ai = winner_choices(r, rng)
    text = (intro(r, "A rabbit, a beaver and a kangaroo are having a competition.") + RULE
            + "\n\nWho wins the competition?")
    best = r.real()[next(iter(win))]
    end = f"So {group([x for x, _ in CONTEST if x in win])} {'win' if len(win) > 1 else 'wins'} with {best} moves."
    return Question(text=text, figure=r.draw(), animation=animate(r), choices=choices, answer=ai,
                    solution=solution(r, end), check=who_check(r, choices))


@variant(difficulty=2,
         key_idea="Follow each animal round the ring: one that jumps past F may land on it on the next trip, "
                  "or never.")
def ring_race_who(rng, harder):
    """Other animals and jumps, F anywhere, everybody goes the way of the arrow."""
    animals = random_animals(rng, [1, 2, 3, 4, 5])
    r = ring_race(rng, animals, 14 if harder else 12, 24 if harder else 18)
    choices, ai = winner_choices(r, rng)
    names = [x for x, _ in animals]
    text = (intro(r, f"A {names[0]}, a {names[1]} and a {names[2]} are having a race round a ring of points.")
            + RULE + "\n\nWho wins the race?")
    win = r.winners(r.real())
    best = r.real()[next(iter(win))]
    end = (f"So {group([x for x in names if x in win])} {'win' if len(win) > 1 else 'wins'} "
           f"with {best} {'move' if best == 1 else 'moves'}.")
    return Question(text=text, figure=r.draw(), animation=animate(r), choices=choices, answer=ai,
                    solution=solution(r, end), check=who_check(r, choices))


@variant(difficulty=3,
         key_idea="Find for each animal when it lands exactly on F, then take the smallest number of moves.")
def winner_moves(rng, harder):
    """How many moves does the winner need?"""
    while True:
        animals = random_animals(rng, [1, 2, 3, 4, 5])
        r = ring_race(rng, animals, 14 if harder else 12, 24 if harder else 18)
        real = r.real()
        win = r.winners(real)
        best = real[next(iter(win))]
        names = [x for x, _ in animals]
        mist = [(min(r.past_f().values()), "let the animals jump past F instead of landing exactly on it")]
        trip = [v for v in r.first_trip().values() if v is not None]
        if trip:
            mist.append((min(trip), "stop each animal after its first trip, without letting it go round again"))
        for x, a in animals:
            if real[x] is not None and real[x] != best:
                mist.append((real[x], f"take the {x}'s moves, but the {x} does not win"))
            if real[x] is None or real[x] * a > r.d:
                mist.append((-(-r.d // a), f"stop the {x} at its first jump past F"))
        mist += [(r.d, "count the steps to F, not the moves"),
                 (r.n + r.d, "count the steps once round and on to F, not the moves")]
        if len({v for v, _ in mist} - {best}) >= 4:
            break
    choices, ai = numeric_choices(best, mist, rng)
    text = (intro(r, f"A {names[0]}, a {names[1]} and a {names[2]} are having a race round a ring of points.")
            + RULE + "\n\nHow many moves does the winner need?")
    walked = [m for m in r.walked().values() if m is not None]
    return Question(text=text, figure=r.draw(), animation=animate(r), choices=choices, answer=ai,
                    solution=solution(r, f"The smallest number is {best}."),
                    check=value_check(choices, min(walked)))

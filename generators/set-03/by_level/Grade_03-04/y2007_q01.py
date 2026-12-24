"""2007 Q1 - which numbers could Zita have written along the forking road?

Original: Zita walked from left to right along a road that splits three times
(branches 1|2, then 3|4, then 5|6) and wrote down the numbers she saw. Which group
could she have written?  A 1,2,4  B 2,3,4  C 2,3,5  D 1,5,6  E 1,2,5.  Answer: C.

Core skill: a route through forks takes exactly one branch at every fork, in
order - so a valid list has one number from each fork, never two from the same
fork, and none missing. Counting routes multiplies the choices.
"""
import math
import re
from itertools import product

from kangaroo.choices import Choices
from kangaroo import Fig, Question, anim, numeric_choices, text_choices, value_check, variant

META = {
    "source": "set-03/by_level/Grade_03-04/2007 Q1",
    "skill": "Routes through forks: one branch from every fork; number of routes = product of choices",
    "topics": ["logic", "counting"],
    "keywords": ["routes through forks", "counting routes"],
    "sticker": ("🛤️", "Route finder"),   # earned when this skill is solid (website)
    "version": 4,
}

NAMES = ["Zita", "Mia", "Leo", "Sara", "Tom", "Nina"]
FORK_W, LINK = 4.0, 1.4


def road_pic(forks, name):
    """forks: list of lists of labels, one list per fork (top branch first)."""
    k = len(forks)
    W = 2.4 + k * FORK_W + (k - 1) * LINK + 0.8
    f = Fig(W, 4.2, scale=14, margin=4)
    y0 = 2.1
    f.text(0.6, y0 + 0.75, name, size=9)
    f.line((0, y0), (1.6, y0), width=1.3)
    f.poly([(1.6, y0 + 0.25), (2.1, y0), (1.6, y0 - 0.25)], fill=None, width=1.0)
    x = 2.4
    f.line((2.1, y0), (x, y0), width=1.3)
    for i, labels in enumerate(forks):
        n = len(labels)
        bulges = [1.5, -1.5] if n == 2 else [1.6, 0.0, -1.6]
        for lab, b in zip(labels, bulges):
            pts = [(x + FORK_W * t / 20, y0 + b * math.sin(math.pi * t / 20)) for t in range(21)]
            f.polyline(pts, width=1.3)
            ly = y0 + b + (0.45 if b > 0 else -0.45 if b < 0 else 0.62)
            f.text(x + FORK_W / 2, ly, str(lab), size=10)
        x += FORK_W
        if i < k - 1:
            f.line((x, y0), (x + LINK, y0), width=1.3)
            x += LINK
    f.line((x, y0), (x + 0.8, y0), width=1.3)
    return f.drawing()


def _forks(rng, k, three=False, numbers=False):
    if numbers:
        pool = rng.sample(range(1, 20), 3 * k)
    else:
        pool = list(range(1, 3 * k + 1))
    out, j = [], 0
    for i in range(k):
        n = 3 if three and rng.random() < 0.5 else 2
        out.append(pool[j:j + n])
        j += n
    return out


def all_ways(forks):
    """Answer checks: every way along the road, one branch per fork (itertools, not _all_routes)."""
    return list(product(*forks))


def numbers_in(label):
    return sorted(int(x) for x in re.findall(r"\d+", label))


def _fmt(group):
    return ", ".join(map(str, group[:-1])) + " and " + str(group[-1])


# ---------------------------------------------------------------- the animation (practice website)
class Road:
    """The road with its forks; a walker goes along it."""
    LONG, GAP, LEFT = 3.2, 1.1, 1.0

    def __init__(self, forks, low=0.0):
        """low: free room under the road."""
        self.forks, k = forks, len(forks)
        W = 2 * self.LEFT + k * self.LONG + (k - 1) * self.GAP
        self.scale = s = min(46, 450 / W)
        self.low, self.W = low, W
        self.sc = sc = anim.Scene(W, 5.1 + low, scale=s, margin=10)
        self.mid = y0 = low + 2.2
        self.x = [self.LEFT + i * (self.LONG + self.GAP) for i in range(k)]
        t = 5 / s
        flat = [anim.bar((0, y0), (self.LEFT, y0), t)] + [anim.bar((x + self.LONG, y0), (x + self.LONG + (self.GAP if i < k - 1 else self.LEFT), y0), t)
                                                          for i, x in enumerate(self.x)]
        sc.actor("road", [anim.poly(*flat, fill="#999", width=0)])
        self.top = {}
        for i, labels in enumerate(forks):
            for j, (lab, b) in enumerate(zip(labels, [1.4, -1.4] if len(labels) == 2 else [1.5, 0, -1.5])):
                pts = [(self.x[i] + self.LONG * u / 12, y0 + b * math.sin(math.pi * u / 12)) for u in range(13)]
                sc.actor(f"w{i}_{j}", [anim.poly(*[anim.bar(p, q, t) for p, q in zip(pts, pts[1:])], fill="#999", width=0)])
                self.top[i, j] = (self.x[i] + self.LONG / 2, y0 + b)
        for (i, j), (x, y) in self.top.items():
            sc.actor(f"n{i}_{j}", [anim.poly(anim.disc(0, 0, 14 / s), fill="#ffffff", width=1.2), anim.text(0, 0, forks[i][j], 16)], x=x, y=y)
        sc.actor("me", [anim.text(0, 0, "🚶", 26, mirror=True)], x=0.3, y=y0 + 0.35)

    def walk(self, i, j):
        """Phases: over branch j of fork i, to the end of the fork."""
        x, y = self.top[i, j]
        return [[anim.move("me", x=x, y=y + 0.75)], [anim.move("me", x=self.x[i] + self.LONG + 0.3, y=self.mid + 0.35), *self.paint([(i, j)], "#3fa85a", "#c9efc0")]]

    def paint(self, ways, road, dot):
        return [anim.move([f"w{i}_{j}" for i, j in ways], f=road), anim.move([f"n{i}_{j}" for i, j in ways], f=dot)]


WHICH = ["first", "second", "third", "fourth"]


def animate_group(forks, good, wrong):
    r = Road(forks)
    r.sc.step("Walk along the road from left to right.")
    for i, f in enumerate(forks):
        r.sc.step(f"At the {WHICH[i]} fork you can take only one way. Take {good[i]}, for example. The other way is not on your list.", *r.walk(i, f.index(good[i])),
                  r.paint([(i, j) for j in range(len(f)) if f[j] != good[i]], "#e3e3e3", "#eeeeee"))
    r.sc.step(f"Your list: {_fmt(sorted(good))}. One number from every fork.")
    i = next(i for i, f in enumerate(forks) if f[0] in wrong and f[1] in wrong)
    ways = [(a, b) for a, f in enumerate(forks) for b in range(len(f))]
    r.sc.step(f"Can a list have {_fmt(sorted(wrong))}? No: {forks[i][0]} and {forks[i][1]} are at the same fork (red). You cannot walk both ways!",
              r.paint(ways, "#999999", "#ffffff") + r.paint([(i, 0), (i, 1)], "#e0402f", "#f9c4bd"))
    return r.sc.data


def animate_count(forks):
    r = Road(forks)
    total = 1
    r.sc.step("Walk along the road from left to right. At every fork you take one way.")
    for i, f in enumerate(forks):
        n = len(f)
        say = (f"The first fork: {n} ways to go." if i == 0 else
               f"The {WHICH[i]} fork: each of the {total} ways before can go on in {n} ways. {total} × {n} = {total * n}.")
        total *= n
        r.sc.step(say, r.walk(i, 0)[0], r.walk(i, 0)[1][:1] + r.paint([(i, j) for j in range(n)], "#3fa85a", "#c9efc0"))
    r.sc.step(f"So there are {total} different routes.")
    return r.sc.data


def animate_biggest(forks):
    r = Road(forks)
    r.sc.step("Walk along the road and make the total as big as you can. You must take one number at every fork.")
    best = [max(f) for f in forks]
    for i, f in enumerate(forks):
        r.sc.step(f"The {WHICH[i]} fork: {_fmt(f)}. Take the {'bigger' if len(f) == 2 else 'biggest'} one, {best[i]}." + (f" Together: {' + '.join(map(str, best[:i + 1]))} = {sum(best[:i + 1])}." if i else ""),
                  *r.walk(i, f.index(best[i])))
    r.sc.ending(f"{best}")
    return r.sc.data


def animate_list(forks, total, second=False):
    """Every route with its total under the road; look for `total`."""
    routes = all_ways(forks)
    cols = 3 if len(routes) > 12 else 2
    rows = -(-len(routes) // cols)
    H = 0.62
    r = Road(forks, low=rows * H + 0.3)
    w = r.W / cols
    hits = []
    for n, way in enumerate(routes):
        r.sc.actor(f"l{n}", [anim.rect(0.06, 0.04, w - 0.12, H - 0.08, fill="#ffffff", width=0.8),
                             anim.text(w / 2, H / 2, " + ".join(map(str, way)) + f" = {sum(way)}", 14)], x=(n // rows) * w, y=(rows - 1 - n % rows) * H, o=0)
        if sum(way) == total:
            hits.append(n)
    r.sc.step("One number from every fork: write down all the routes, one after the other, and add.")
    size = len(routes) // len(forks[0])
    for j, first in enumerate(forks[0]):
        r.sc.step(f"All the routes that start with {first}: there are {size}.", *r.walk(0, j)[:1],
                  [anim.move(f"l{n}", o=1) for n in range(j * size, (j + 1) * size)])
    if hits:
        way = routes[hits[0]]
        r.sc.step(f"Look for the total {total}. Only one route has it (green): {' + '.join(map(str, way))}.", [anim.move(f"l{hits[0]}", f="#c9efc0")] +
                  r.paint([(i, f.index(v)) for i, (f, v) in enumerate(zip(forks, way))], "#3fa85a", "#c9efc0"))
        if second:
            r.sc.step(f"At the second fork the number was {way[1]}.")
    else:
        r.sc.step(f"Look for the total {total}: no route has it. It is impossible!")
    return r.sc.data


@variant(difficulty=1,
         key_idea="A route takes exactly one branch at every fork, so a good list has one number from each fork.")
def which_group(rng, harder):
    """The original."""
    k = 4 if harder else 3
    forks = _forks(rng, k)
    good = [rng.choice(f) for f in forks]
    wrong = set()
    while len(wrong) < 4:
        g = list(good)                             # both branches of one fork, another fork skipped
        i, j = rng.sample(range(k), 2)
        g[j] = [b for b in forks[i] if b != g[i]][0]
        wrong.add(tuple(sorted(g)))
    good_t = tuple(sorted(good))
    def same_fork(w):
        a, b = next(f for f in forks if all(x in w for x in f[:2]))[:2]
        return f"miss that {a} and {b} are on the same fork"
    opts = [(_fmt(list(w)), same_fork(w)) for w in wrong]
    name = rng.choice(NAMES)
    text = f"{name} walks along the road from left to right and writes down every number on the way."
    after = f"Which group of numbers could {name} have written?"
    sol = (f"At every fork {name} takes exactly one branch, so there must be one number from each fork: "
           f"{_fmt(list(good_t))} works. Each of the others has two numbers from the same fork.")
    choices, ai = text_choices(_fmt(list(good_t)), opts, rng)
    walks = {tuple(sorted(r)) for r in all_ways(forks)}
    scene = animate_group(forks, good, sorted(wrong)[0])
    return Question(animation=scene, text=text, figure=road_pic(forks, name), after_figure=after, choices=choices,
                    answer=ai, solution=sol, check=lambda i: tuple(numbers_in(choices[i])) in walks)


@variant(difficulty=1,
         key_idea="Every choice at one fork can go with every choice at the next, so multiply the numbers of branches.")
def how_many_routes(rng, harder):
    """How many different groups of numbers can be written?"""
    k = rng.choice([3, 4] if harder else [2, 3])
    forks = _forks(rng, k, three=harder)
    sizes = [len(f) for f in forks]
    ans = math.prod(sizes)
    name = rng.choice(NAMES)
    text = f"{name} walks along the road from left to right and writes down every number on the way."
    after = f"How many different groups of numbers can {name} write?"
    sol = (f"The forks have {', '.join(map(str, sizes))} branches; every choice can go with "
           f"every other: {' × '.join(map(str, sizes))} = {ans}.")
    mistakes = [(sum(sizes), "add the branches instead of multiplying"), (k, "count the forks"),
                (ans // sizes[-1], "forget the last fork"), (2 ** k, "think every fork has 2 branches"),
                (ans * 2, "count one fork too many")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_count(forks)
    return Question(animation=scene, text=text, figure=road_pic(forks, name), after_figure=after, choices=choices,
                    answer=ai, solution=sol,
                    check=value_check(choices, len(all_ways(forks))))


@variant(difficulty=2,
         key_idea="You must take one branch at each fork, so look at the forks one at a time and pick the bigger number there.")
def largest_sum(rng, harder):
    """Largest possible total of the numbers written."""
    k = 4 if harder else 3
    forks = _forks(rng, k, three=harder, numbers=True)
    name = rng.choice(NAMES)
    best = [max(f) for f in forks]
    ans = sum(best)
    text = f"{name} walks along the road from left to right and adds up the numbers along the way."
    after = f"What is the biggest total {name} can get?"
    sol = f"Take the bigger number at every fork: {' + '.join(map(str, best))} = {ans}."
    two_big = sorted(sum(forks, []), reverse=True)[:k]
    mistakes = [(sum(two_big), "take the biggest numbers, even two from the same fork"),
                (sum(sum(f) for f in forks), "add all the numbers"), (sum(min(f) for f in forks), "take the smaller number at every fork"),
                (ans - max(forks[0]) + min(forks[0]), "take the smaller number at the first fork"),
                (ans - max(forks[-1]) + min(forks[-1]), "take the smaller number at the last fork")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_biggest(forks)
    return Question(animation=scene, text=text, figure=road_pic(forks, name), after_figure=after, choices=choices,
                    answer=ai, solution=sol,
                    check=value_check(choices, max(sum(r) for r in all_ways(forks))))


def _all_routes(forks):
    routes = [[]]
    for f in forks:
        routes = [r + [b] for r in routes for b in f]
    return routes


@variant(difficulty=2,
         key_idea="List the totals route by route: one number from each fork, then add them.")
def impossible_total(rng, harder):
    """Which total can she not get?"""
    for _ in range(300):
        k = 3
        forks = _forks(rng, k, three=harder, numbers=True)
        sums = {sum(r) for r in _all_routes(forks)}
        lo, hi = min(sums), max(sums)
        holes = [s for s in range(lo + 1, hi) if s not in sums]
        if holes and len(sums) >= 4:
            break
    else:
        raise RuntimeError("no road found")
    bad = rng.choice(holes)
    good = rng.sample(sorted(sums), 4)
    vals = sorted(good + [bad])
    name = rng.choice(NAMES)
    text = f"{name} walks along the road from left to right and adds up the numbers along the way."
    after = f"Which total can {name} <b>not</b> get?"
    ways = "; ".join(f"{s} = " + " + ".join(map(str, next(r for r in _all_routes(forks) if sum(r) == s)))
                     for s in sorted(good))
    sol = f"{ways}. No route gives {bad}."
    scene = animate_list(forks, bad)
    return Question(animation=scene, text=text, figure=road_pic(forks, name), after_figure=after,
                    choices=Choices([str(v) for v in vals], {i: f"miss the route that gives {v}" for i, v in enumerate(vals) if v != bad}),
                    answer=vals.index(bad), solution=sol,
                    check=lambda i: vals[i] not in {sum(r) for r in all_ways(forks)})


@variant(difficulty=3,
         key_idea="Try the routes one by one, one number from each fork, until the total is right; then look at the second fork.")
def which_branch(rng, harder):
    """Reverse: the total is known - which number did she see at the middle fork?"""
    for _ in range(500):
        k = 4 if harder else 3
        forks = _forks(rng, k, numbers=True)
        routes = _all_routes(forks)
        totals = {}
        for r in routes:
            totals.setdefault(sum(r), []).append(r)
        unique = [t for t, rs in totals.items() if len(rs) == 1]
        if unique:
            break
    else:
        raise RuntimeError("no road found")
    t = rng.choice(unique)
    route = totals[t][0]
    j = 1
    ans = route[j]
    others = [b for f in forks for b in f if b != ans]
    vals = sorted(rng.sample(others, 4) + [ans])
    name = rng.choice(NAMES)
    text = (f"{name} walks along the road from left to right and adds up the numbers along the way. "
            f"The total is {t}.")
    after = f"Which number did {name} see at the second fork?"
    sol = f"Only one route gives {t}: {' + '.join(map(str, route))} = {t}. At the second fork: {ans}."
    scene = animate_list(forks, t, second=True)
    return Question(animation=scene, text=text, figure=road_pic(forks, name), after_figure=after,
                    choices=Choices([str(v) for v in vals], {i: f"miss that with {v} the total cannot be {t}" if v in forks[j]
                                                            else "pick a number from another fork" for i, v in enumerate(vals) if v != ans}),
                    answer=vals.index(ans), solution=sol,
                    check=lambda i: {r[1] for r in all_ways(forks) if sum(r) == t} == {vals[i]})

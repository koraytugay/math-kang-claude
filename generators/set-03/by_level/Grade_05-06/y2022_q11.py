"""2022 Q11 (Canada, Grade 5-6) - elephants at a junction: which picture cannot be?

Original: Five big elephants and four small ones are walking along a path, as shown [from the back to the front:
small, big, small, big, small, big, big, small, big]. When they reach the junction, each elephant turns either to the
left or to the right. Which of the following cannot be the situation after they all pass the junction?
[(A) ssssB / BBBB (B) ssBB / sBBBs (C) BssB / BssBB (D) sBBB / BssBs (E) sBsBB / sBsB, back to front]
Answer (answer key): C. The last elephant in the line is small, but in C the last one in both lanes is big.

Core skill: nobody overtakes, so in each lane the elephants stay in the same order. Send the elephants off one by one
from the front and see if there is a place for each. Traps: only counting big and small ones (the numbers are always
right), starting from the wrong end.

`check` lets every elephant turn left or right in all possible ways and looks for the picture.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
import math
from itertools import product

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices, text_choices
from kangaroo.figures import column, row

META = {
    "source": "set-03/by_level/Grade_05-06/2022 Q11",
    "skill": "Nobody overtakes: send them off one by one from the front and look for a place for each in one of the lanes",
    "topics": ["logic", "order"],
    "keywords": ["elephants at a junction", "keeping the order", "two lanes"],
    "sticker": ("🐘", "Elephant guide"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

ROAD = colors.Color(0.88, 0.88, 0.88)
BLUE = colors.Color(0.45, 0.63, 0.95)
TEAL = colors.Color(0.55, 0.8, 0.76)
RED = colors.Color(0.9, 0.45, 0.35)


# ---------------------------------------------------------------- drawing
def oval(f, cx, cy, rx, ry, fill, width=0.5):
    f.poly([(cx + rx * math.cos(t * math.pi / 12), cy + ry * math.sin(t * math.pi / 12)) for t in range(24)],
           fill=fill, width=width)


def elephant(f, x, y, s, fill):
    """An elephant walking to the right; about 1.5 s wide and 1.1 s tall, feet at y."""
    for lx in (0.12, 0.34, 0.68, 0.88):
        f.rect(x + lx * s, y, 0.17 * s, 0.4 * s, fill=fill, width=0.4)
    oval(f, x + 0.55 * s, y + 0.62 * s, 0.52 * s, 0.38 * s, fill)
    f.poly([(x + 1.28 * s, y + 0.75 * s), (x + 1.4 * s, y + 0.5 * s), (x + 1.36 * s, y + 0.15 * s),
            (x + 1.48 * s, y + 0.12 * s), (x + 1.54 * s, y + 0.5 * s), (x + 1.42 * s, y + 0.92 * s)], fill=fill, width=0.5)
    oval(f, x + 1.16 * s, y + 0.8 * s, 0.28 * s, 0.28 * s, fill)
    oval(f, x + 1.0 * s, y + 0.76 * s, 0.14 * s, 0.22 * s, colors.white, 0.4)
    f.circle(x + 1.27 * s, y + 0.86 * s, 0.035 * s, fill=colors.black, width=0.2)


def truck(f, x, y, s, fill):
    f.rect(x, y + 0.2 * s, 1.05 * s, 0.8 * s, fill=fill, width=0.5)
    f.rect(x + 1.05 * s, y + 0.2 * s, 0.4 * s, 0.55 * s, fill=colors.white, width=0.5)
    for wx in (0.25, 0.8, 1.22):
        f.circle(x + wx * s, y + 0.16 * s, 0.15 * s, fill=colors.black, width=0.3)


def car(f, x, y, s, fill):
    f.poly([(x, y + 0.2 * s), (x + 1.45 * s, y + 0.2 * s), (x + 1.45 * s, y + 0.55 * s), (x + 1.15 * s, y + 0.6 * s),
            (x + 0.95 * s, y + 0.95 * s), (x + 0.4 * s, y + 0.95 * s), (x + 0.2 * s, y + 0.6 * s), (x, y + 0.55 * s)],
           fill=fill, width=0.5)
    for wx in (0.35, 1.1):
        f.circle(x + wx * s, y + 0.18 * s, 0.17 * s, fill=colors.black, width=0.3)


SIZE = {"B": 1.0, "s": 0.55}
STEP = {"B": 1.62, "s": 1.02}


def walk(f, line, x, y, theme):
    """Draw the line (back to front = left to right), feet at y."""
    for c in line:
        s = SIZE[c]
        if theme == "elephants":
            elephant(f, x, y, s, BLUE if c == "B" else TEAL)
        elif c == "B":
            truck(f, x, y, s, BLUE)
        else:
            car(f, x, y, s, RED)
        x += STEP[c]
    return x


def length(line):
    return sum(STEP[c] for c in line)


def road_line(line, theme):
    L = length(line) + 0.4
    f = Fig(L + 3, 3.4, max_px=min(330, 26 * (L + 3)), margin=3)
    f.poly([(0, 1.1), (L, 1.1), (L + 1, 0), (L + 3, 0), (L + 3, 0.75), (L + 1.4, 0.75), (L + 0.65, 1.5), (L + 1.4, 2.25),
            (L + 3, 2.25), (L + 3, 3), (L + 1, 3), (L, 1.9), (0, 1.9)], fill=ROAD, width=0.7)
    walk(f, line, 0.2, 1.3, theme)
    return f.drawing()


def fork(lanes, theme, L, scale):
    f = Fig(L + 1.4, 3.6, scale=scale, margin=2)
    f.poly([(0, 1.1), (0.5, 1.1), (1.3, 0), (L + 1.4, 0), (L + 1.4, 0.7), (1.7, 0.7), (1.1, 1.5), (1.7, 2.3),
            (L + 1.4, 2.3), (L + 1.4, 3), (1.3, 3), (0.5, 1.9), (0, 1.9)], fill=ROAD, width=0.5)
    walk(f, lanes[0], 1.5, 2.5, theme)
    walk(f, lanes[1], 1.5, 0.2, theme)
    return f.drawing()


def option(name, drawing):
    """The letter in front of a picture."""
    f = Fig(18, drawing.height, scale=1, margin=0)
    f.text(9, drawing.height / 2, f"({name})", size=12)
    return row([f.drawing(), drawing], 2)


# ---------------------------------------------------------------- the maths (lines are written back to front)
def places(line, lanes):
    """Send them off from the front. -> how many find a place, at best."""
    states = {(len(lanes[0]), len(lanes[1]))}             # still free places in each lane
    for k, c in enumerate(reversed(line)):
        nxt = {(a - 1, b) for a, b in states if a and lanes[0][a - 1] == c} | \
              {(a, b - 1) for a, b in states if b and lanes[1][b - 1] == c}
        if not nxt:
            return k
        states = nxt
    return len(line)


def all_ends(line):
    """Every picture after the junction (each one turns left or right)."""
    out = set()
    for turn in product((0, 1), repeat=len(line)):
        lanes = ["", ""]
        for c, t in zip(line, turn):
            lanes[t] += c
        out.add(tuple(lanes))
    return out


def random_ends(rng, line, lo):
    """A picture that is possible, or a mixed-up one with the right numbers."""
    while True:
        turn = [rng.randrange(2) for _ in line]
        if lo <= sum(turn) <= len(line) - lo:
            break
    good = tuple("".join(c for c, t in zip(line, turn) if t == k) for k in (0, 1))
    mixed = list(line)
    rng.shuffle(mixed)
    mixed = "".join(mixed)
    return good, (mixed[:len(good[0])], mixed[len(good[0]):])


THEMES = {
    "elephants": dict(big="big elephant", small="small one", each="elephant", one="elephant",
                      go="are walking along a path, as shown"),
    "cars": dict(big="big truck", small="small car", each="vehicle", one="vehicle",
                 go="are driving along a road, as shown. They cannot overtake each other"),
}
ORD = {1: "1st", 2: "2nd", 3: "3rd"}
WORDS = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six"}


def many(n, word, cap=False):
    w = WORDS[n] if cap else WORDS[n].lower()
    return f"{w} {word}{'s' if n > 1 else ''}"


def junction(rng, theme, n_big, n_small, lo, want_bad):
    T = THEMES[theme]
    n = n_big + n_small
    while True:
        line = list("B" * n_big + "s" * n_small)
        rng.shuffle(line)
        line = "".join(line)
        good, bad = set(), set()
        for _ in range(60):
            g, m = random_ends(rng, line, lo)
            good.add(g)
            if places(line, m) < n:
                bad.add(m)
        one, four = (bad, good) if want_bad else (good, bad)
        four = [p for p in sorted(four) if p[::-1] > p or p[::-1] not in four]
        if not one or len(four) < 4:
            continue
        opts = [rng.choice(sorted(one))] + rng.sample(four, 4)
        if max(length(l) for o in opts for l in o) <= 8.2:
            break
    odd = opts[0]
    rng.shuffle(opts)
    ai = opts.index(odd)
    N = "ABCDE"[ai]
    L = max(length(l) for o in opts for l in o) + 0.2
    figs = [option(k, fork(o, theme, L, min(14, 140 / (L + 1.4)))) for k, o in zip("ABCDE", opts)]
    picture = column([road_line(line, theme), row(figs[:2], 20), row(figs[2:4], 20), figs[4]], 8)
    ends = all_ends(line)
    text = (f"{many(n_big, T['big'], True)} and {many(n_small, T['small'])} {T['go']}.\n\nWhen they reach the junction, each "
            f"{T['each']} turns either to the left or to the right. ")
    word = {"B": "big", "s": "small"}

    def stop(o):
        k = places(line, o)
        c = line[n - 1 - k]
        return k + 1, word[c]
    if want_bad:
        lab = {i: "stop too early: from the front, every one of them finds a place in one of the lanes"
               for i in range(5) if i != ai}
        for i, o in enumerate(opts):
            if i != ai and (set(o[0]) == {"s"} or set(o[1]) == {"s"} or set(o[0]) == {"B"} or set(o[1]) == {"B"}):
                lab[i] = "think that not all in one lane can have the same size, but they can"
        text += "Which of the following <b>cannot</b> be the situation after they all pass the junction?"
        k, w = stop(odd)
        sol = (f"Nobody overtakes, so in each lane they stay in order. Send them off one by one from the front (the right end). "
               f"In {N} the {ORD.get(k, f'{k}th')} from the front is {w}, but there is no place for it: the next free "
               f"place in each lane is for a {'small' if w == 'big' else 'big'} one, or the lane is full.")
        check = lambda i: opts[i] not in ends
    else:
        lab = {}
        for i, o in enumerate(opts):
            if i != ai:
                k, w = stop(o)
                lab[i] = f"only count big and small ones: the {ORD.get(k, f'{k}th')} from the front ({w}) has no place"
        text += "Which of the following <b>can</b> be the situation after they all pass the junction?"
        sol = ("Nobody overtakes, so in each lane they stay in order. Send them off one by one from the front (the right end) "
               f"and look for a place for each. Only in {N} everyone finds a place.")
        check = lambda i: opts[i] in ends
    scene = animate_junction(line, odd, theme)
    return Question(text=text, animation=scene,
                    figure=picture, choices=Choices(list("ABCDE"), lab),
                    answer=ai, solution=sol, check=check)


# ---------------------------------------------------------------- the animation (practice website)
def send_off(line, lanes):
    """The best way to send them off from the front: the lane of each one, as far as it goes."""
    best = []

    def go(k, a, b, way):
        nonlocal best
        if len(way) > len(best):
            best = way
        if k == len(line) or len(best) == len(line):
            return
        c = line[-1 - k]
        if a and lanes[0][a - 1] == c:
            go(k + 1, a - 1, b, way + [0])
        if b and lanes[1][b - 1] == c:
            go(k + 1, a, b - 1, way + [1])
    go(0, len(lanes[0]), len(lanes[1]), [])
    return best


def animate_junction(line, lanes, theme, numbers=None):
    """They leave one by one from the front and look for a place in the picture `lanes` (all back to front). numbers: the
    line and the lanes are cars with these numbers instead of big and small ones."""
    wide = {"B": 1.25, "s": 0.9}
    size = (lambda c: 1.3) if numbers else wide.get
    total = sum(size(c) for c in line)
    long = max(sum(size(c) for c in lane) for lane in lanes)
    W = total + long + 2.2
    sc = anim.Scene(W, 5, scale=460 / W, margin=6)
    big = 460 / W * 1.05                                                                         # emoji size
    J = total + 0.3                                                                              # the junction
    sc.actor("road", [anim.poly([(0, 1.9), (J, 1.9), (J + 1, 0.3), (W, 0.3), (W, 1.5), (J + 1.7, 1.5), (J + 1.1, 2.5),
                                 (J + 1.7, 3.5), (W, 3.5), (W, 4.7), (J + 1, 4.7), (J, 3.1), (0, 3.1)], fill="#f4ecd9")])
    face = {"elephants": "🐘🐘", "cars": "🚚🚗"}.get(theme)

    def body(c):
        if numbers:
            return [anim.poly([(-0.55, -0.3), (0.55, -0.3), (0.55, 0.1), (0.3, 0.1), (0.15, 0.42), (-0.35, 0.42), (-0.55, 0.1)],
                              fill="#cfe3fa"), anim.text(-0.05, 0.02, c, big * 0.62)]
        return [anim.text(0, 0 if c == "B" else -0.12, face[c == "s"], big if c == "B" else big * 0.58, mirror=True)]
    slots = []                                            # the places in the picture, from the front
    for m, (lane, y) in enumerate(zip(lanes, (4.1, 0.9))):
        x, row_ = J + 1.75, []
        for i, c in enumerate(lane):
            row_.append((x + size(c) / 2, y))
            sc.actor(f"free{m}{i}", [anim.rect(-size(c) / 2 + 0.04, -0.5, size(c) - 0.08, 1, fill="#ffe27a", width=0)],
                     x=row_[-1][0], y=y, o=0)
            sc.actor(f"slot{m}{i}", body(c), x=row_[-1][0], y=y, o=0.3)
            x += size(c)
        slots.append(row_)
    x, start = 0.15, []
    for i, c in enumerate(line):
        start.append(x + size(c) / 2)
        x += size(c)
        sc.actor(f"e{i}", body(c), x=start[-1], y=2.5)
    way = send_off(line, lanes)
    n, left = len(line), [len(lanes[0]), len(lanes[1])]
    word = (lambda c: f"car {c}") if numbers else (lambda c: "big" if c == "B" else "small")
    sc.step("Nobody can overtake. So we send them off one by one from the front and look for a place for each in the picture "
            "(the pale ones).")
    for k, m in enumerate(way):
        i, left[m] = n - 1 - k, left[m] - 1
        say = (f"Car {line[i]} drives off next. It takes the next place in {'the upper' if m == 0 else 'the lower'} lane." if numbers else
               f"Number {k + 1} from the front is {word(line[i])}. There is a place for it.")
        px, py = slots[m][left[m]]
        sc.step(say, [anim.move(f"e{i}", x=J + 0.4, y=2.5)],
                [anim.move(f"e{i}", x=px, y=py), anim.move(f"slot{m}{left[m]}", o=0)], ms=600)
    if len(way) == n:
        sc.step("Everyone has a place. This picture can be!")
    else:
        i, nxt = n - 1 - len(way), [(m, left[m] - 1) for m in (0, 1) if left[m]]
        names = [word(lanes[m][j]) if numbers else f"a {word(lanes[m][j])} one" for m, j in nxt]
        here = names[0] if len(set(names)) == 1 else " and ".join(names)
        sc.step(f"{'Next is' if numbers else f'Number {len(way) + 1} from the front is'} {word(line[i])}. But the next free place"
                f"{'s are' if len(nxt) == 2 else ' is'} for {here}. Nobody can overtake, so this can never be.",
                [anim.move(f"e{i}", x=J + 0.4, y=2.5)], [anim.move([f"free{m}{j}" for m, j in nxt], o=1)])
    sc.ending(f"{line} {lanes}")
    return sc.data


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Nobody can overtake: in each lane, a car that was in front stays in front.")
def numbered_cars(rng, harder):
    """Cars with numbers: in each lane the numbers must stay in order."""
    n = 5 if not harder else 7
    nums = list(range(1, n + 1))

    def split():
        while True:
            a = [v for v in nums if rng.random() < 0.5]
            if 2 <= len(a) <= n - 2:
                return a, [v for v in nums if v not in a]
    show = lambda p: " and ".join("–".join(map(str, l)) for l in p)
    good = {}
    while len(good) < 4:
        p = split()
        good.setdefault(show(p), p)
    while True:
        a, b = split()
        lane = rng.choice([l for l in (a, b)])
        i = rng.randrange(len(lane) - 1)
        x, y = lane[i], lane[i + 1]
        lane[i], lane[i + 1] = y, x
        if show((a, b)) not in good:
            break
    right = show((a, b))
    wrong = [(s, "miss that both lanes are in order here: the smaller number is always in front") for s in good]
    choices, ai = text_choices(right, wrong, rng)
    w = 1.7
    f = Fig(w * n + 3, 3.4, scale=19, margin=3)
    L = w * n + 0.1
    f.poly([(0, 1.1), (L, 1.1), (L + 1, 0), (L + 2.8, 0), (L + 2.8, 0.75), (L + 1.4, 0.75), (L + 0.65, 1.5), (L + 1.4, 2.25),
            (L + 2.8, 2.25), (L + 2.8, 3), (L + 1, 3), (L, 1.9), (0, 1.9)], fill=ROAD, width=0.7)
    for i, v in enumerate(reversed(nums)):
        car(f, 0.15 + w * i, 1.3, 1.0, colors.white)
        f.text(0.15 + w * i + 0.7, 1.3 + 0.55, str(v), size=11)
    text = (f"{WORDS.get(n, 'Seven')} cars drive along a road, as shown. Car 1 is in front. The cars cannot overtake each other. "
            "At the junction, each car turns either to the left or to the right. Anna writes down the cars in each of the "
            "two lanes, always from front to back.\n\nWhat <b>cannot</b> be on her paper?")
    sol = (f"In each lane the cars stay in order, so the numbers must get bigger from front to back. In {right}, car {y} is in "
           f"front of car {x}. It cannot be: car {x} was in front.")
    ways = set()
    for t in product((0, 1), repeat=n):
        ways.add(show(([v for v, k in zip(nums, t) if k == 0], [v for v, k in zip(nums, t) if k == 1])))
    scene = animate_junction([str(v) for v in reversed(nums)], [[str(v) for v in reversed(l)] for l in (a, b)], "", numbers=True)
    return Question(text=text, animation=scene,
                    figure=f.drawing(), choices=choices, answer=ai, solution=sol,
                    check=lambda i: choices[i] not in ways)


@variant(difficulty=1, key_idea="Start with the one in front: it must be the first in one of the two lanes.")
def small_group(rng, harder):
    """A short line of elephants: which picture cannot be?"""
    return junction(rng, "elephants", 3, 2 if not harder else 3, 2, True)


@variant(difficulty=2, key_idea="Send them off one by one from the front, and cross them out in the picture.")
def small_can(rng, harder):
    """A short line: only one picture can be."""
    return junction(rng, rng.choice(["elephants", "cars"]), 3, 3 if not harder else 4, 2, False)


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="In each lane they keep their order: check from the front, one by one, if there is a place for each.")
def contest(rng, harder):
    """The contest question: 5 big and 4 small elephants."""
    return junction(rng, "elephants", 5, 4, 3, True)


@variant(difficulty=3, key_idea="They cannot overtake, so check each picture from the front: every vehicle needs a place in a lane.")
def trucks_cars(rng, harder):
    """The same with trucks and cars."""
    return junction(rng, "cars", 4, 5, 3, True)

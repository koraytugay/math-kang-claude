"""2025 Q10 (Ecolier, Grade 3-4) - two children running around a circle in opposite directions.

Original: Max draws a large circle in the sand. Lisa adds the letters A, B, C and D
(A at the top, then B, C, D clockwise, evenly spaced). Lisa and Max start at the same
time from point A. Lisa goes clockwise around the circle, Max runs anti-clockwise.
They meet for the first time at point B, then at C, at D and then again at point A.
How many times has Max run around the circle by then?
A 1-times  B 2-times  C 3-times  D 4-times  E 5-times.
Between two meetings the two of them together run exactly once around the circle.
Lisa only gets from one letter to the next (1/4 of the circle), so Max runs the other
3/4. Four meetings: Max runs 4 x 3 quarters = 3 times around.  Answer: C.

Core skill: "between two meetings, together they cover one whole lap". Children see
four meetings and answer 4, or think "Max ran past A only once". They have to turn
the picture into parts of the circle: the slow runner's part and the fast runner's part.
"""
from fractions import Fraction
from math import cos, gcd, lcm, pi, sin

from reportlab.lib import colors

from kangaroo.choices import Choices
from kangaroo import Fig, Question, anim, numeric_choices, value_check, variant, warmup

META = {
    "source": "set-01/by_level/Grade_03-04_Ecolier/2025 Q10",
    "skill": "Running towards each other around a circle: between two meetings they cover one whole lap together",
    "topics": ["logic", "arithmetic", "spatial"],
    "keywords": ["runners on a circle", "meeting on a circle"],
    "sticker": ("👟", "Track star"),   # earned when this skill is solid (website)
    "version": 7,
}

PAIRS = [("Lisa", "Max"), ("Mia", "Tom"), ("Anna", "Ben"), ("Sara", "Leo"), ("Emma", "Sam"), ("Zoe", "Jack")]
LET_A = "ABCDEFGH"
LET_P = "PQRSTUVW"
TIMES = ("time", "times")


# ------------------------------------------------------------------ brute-force check
def simulate(P, cw, acw, steps=None):
    """Brute force on a circle of P ticks: each step one child moves `cw` ticks clockwise and the
    other `acw` ticks anticlockwise. Stops when both are back at the start together (or after
    `steps` steps). Returns (meeting places in ticks clockwise from the start, laps cw, laps acw)."""
    assert P % (cw + acw) == 0          # then no meeting can fall between two steps
    a = b = t = 0
    meets = []
    while True:
        t += 1
        a += cw
        b += acw
        pa, pb = a % P, (-b) % P
        if pa == pb:
            meets.append(pa)
        if (steps is None and pa == 0 and pb == 0) or t == steps:
            return meets, Fraction(a, P), Fraction(b, P)


# ------------------------------------------------------------------ picture
def _arrow(f, cx, cy, r, a0, a1):
    """Arc from angle a0 to a1 (degrees) with an arrowhead at a1."""
    import math
    f.arc(cx, cy, r, a0, a1, width=1.0)
    t = math.radians(a1)
    sgn = 1 if a1 > a0 else -1               # anticlockwise if the angle grows
    tip = (cx + r * math.cos(t), cy + r * math.sin(t))
    d = (-math.sin(t) * sgn, math.cos(t) * sgn)
    n = (math.cos(t), math.sin(t))
    L, W = 0.17, 0.08
    base = (tip[0] - d[0] * L, tip[1] - d[1] * L)
    f.poly([tip, (base[0] + n[0] * W, base[1] + n[1] * W), (base[0] - n[0] * W, base[1] - n[1] * W)],
           fill=colors.black, width=0.6)


def circle_pic(labels, cw_name, acw_name, max_px=118):
    """Circle with points labelled clockwise from the top, and two arrows with names at the top."""
    import math
    R, cx, cy = 1.0, 1.75, 1.3
    f = Fig(3.5, 3.0, max_px=max_px, margin=6, font_size=10.5)
    f.arc(cx, cy, R, 0, 360, width=1.3)
    k = len(labels)
    for i, lab in enumerate(labels):
        a = math.radians(90 - 360 * i / k)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        f.circle(x, y, 0.055, fill=colors.black if i == 0 else colors.white, width=0.8)
        rr = 0.78 if len(lab) == 1 else 0.62
        f.text(cx + rr * R * math.cos(a), cy + rr * R * math.sin(a), lab, size=10)
    _arrow(f, cx, cy, 1.22, 80, 38)           # clockwise, right
    _arrow(f, cx, cy, 1.22, 100, 142)         # anticlockwise, left
    f.text(cx + 0.45, cy + 1.5, cw_name, anchor="start", size=10, italic=True)
    f.text(cx - 0.45, cy + 1.5, acw_name, anchor="end", size=10, italic=True)
    return f.drawing()


def _story(rng):
    a, b = rng.choice(PAIRS)
    return (a, b) if rng.random() < 0.5 else (b, a)


def _listing(letters):
    """'point B, then at C, at D and then again at point A' for the meeting places."""
    first, mid, last = letters[0], letters[1:-1], letters[-1]
    s = f"point {first}"
    if mid:
        s += ", then at " + ", at ".join(mid)
    return s + f" and then again at point {last}"


# ---------------------------------------------------------------- the animation (practice website)
def _ring(cx, cy, r1, r2, a0, a1):
    """The points of a piece of a ring, from a0 to a1 (degrees clockwise from the top)."""
    n = max(3, int((a1 - a0) / 6))
    at = [(a0 + (a1 - a0) * i / n) * pi / 180 for i in range(n + 1)]
    return [(cx + r2 * sin(a), cy + r2 * cos(a)) for a in at] + [(cx + r1 * sin(a), cy + r1 * cos(a)) for a in reversed(at)]


def _laps(n):
    return f"{n} lap{'s' if n > 1 else ''}"


def animate_run(k, cw_parts, acw_parts, n_meet, names, letters, begin, end):
    """The circle has k parts; between two meetings the runners go cw_parts + acw_parts = k of them, n_meet times.
    names: (clockwise, anticlockwise); letters: at the points, clockwise from the start, "" for none."""
    assert cw_parts + acw_parts == k
    sc = anim.Scene(9, 8, scale=36, margin=6)
    cx, cy, R, blue, red = 4.5, 4, 2.9, "#9cc7f5", "#f4a09a"
    one = 360 / k
    for i in range(k):
        mine = i < cw_parts
        r1, r2 = (R + 0.05, R + 0.4) if mine else (R - 0.4, R - 0.05)
        sc.actor(f"part{i}", [anim.poly(_ring(cx, cy, r1, r2, i * one + 1, (i + 1) * one - 1), fill=blue if mine else red, width=0)], o=0)
    sc.actor("circle", [anim.poly(_ring(cx, cy, R - 0.03, R + 0.03, 0, 360), fill="#222", width=0)]
             + [anim.poly(anim.disc(cx + R * sin(i * one * pi / 180), cy + R * cos(i * one * pi / 180), 0.11), fill="#fff") for i in range(k)]
             + [anim.text(cx + (R - 1.2) * sin(i * one * pi / 180), cy + (R - 1.2) * cos(i * one * pi / 180), s, 18)
                for i, s in enumerate(letters) if s])
    sc.actor("cw", [anim.poly(anim.disc(0, 0, 0.42), fill=blue), anim.text(0, 0, names[0][0], 17)], x=cx, y=cy + R + 0.45)
    sc.actor("acw", [anim.poly(anim.disc(0, 0, 0.42), fill=red), anim.text(0, 0, names[1][0], 17)], x=cx, y=cy + R - 0.45)
    parts = lambda v: f"{v} part{'s' if v > 1 else ''}"                                         # noqa: E731
    sc.step(begin)
    paint = [f"part{i}" for i in range(k)]
    for m in range(1, n_meet + 1):
        at = letters[m * cw_parts % k]
        where = (f" at {at}" if len(at) == 1 else " back at the start") if at else ""
        say = (f"Meeting 1{where}: {names[0]} ran {parts(cw_parts)} (blue) and {names[1]} ran {parts(acw_parts)} (red). Together "
               f"that is once around the circle." if m == 1 else f"Meeting {m}{where}: again they ran once around together.")
        sc.step(say, *([[anim.move(paint, o=0)]] if m == 2 else []),
                [anim.turn(["cw"], (cx, cy), cw_parts * one), anim.turn(["acw"], (cx, cy), -acw_parts * one)],
                *([[anim.move(paint, o=1)]] if m == 1 else []), ms=2200 if m == 1 else 1500)
    sc.step(end)
    return sc.data


# ------------------------------------------------------------------ variants
@variant(difficulty=1,
         key_idea="Between two meetings the two of them together run exactly once around the circle.")
def fast_laps(rng, harder):
    """The original: they meet at the next point each time; how many laps did the fast child run?"""
    k = rng.choice([5, 6]) if harder else 4
    cw, acw = _story(rng)
    slow_cw = rng.random() < 0.6
    slow, fast = (cw, acw) if slow_cw else (acw, cw)
    letters = LET_A[:k]
    idx = [(i if slow_cw else -i) % k for i in range(1, k + 1)]
    order = [letters[i] for i in idx]
    text = (f"{cw} and {acw} draw a big circle in the sand and write the letters "
            f"{', '.join(letters[:-1])} and {letters[-1]} on it. They start at the same time from point A. "
            f"{cw} runs clockwise and {acw} runs anticlockwise around the circle (see picture). "
            f"They meet for the first time at {_listing(order)}. "
            f"How many times has {fast} run around the circle by then?")
    ans = k - 1
    sol = (f"Between two meetings they run exactly once around the circle together. {slow} only gets "
           f"to the next letter (1 of {k} parts), so {fast} runs the other {k - 1} parts. "
           f"{k} meetings × {k - 1} parts = {k * (k - 1)} parts = {ans} times around.")
    # check: speeds read off the picture (slow 1 part, fast k-1 parts per meeting), then simulate
    meets, lc, la = simulate(k * k, 1 if slow_cw else k - 1, k - 1 if slow_cw else 1)
    assert [m // k for m in meets] == idx
    laps_fast = la if slow_cw else lc
    choices, ai = numeric_choices(ans, [(k, "count the meetings instead of the laps"),
                                        (1, "think the fast runner goes around only once"),
                                        (k + 1, "count the start as a meeting too"), k - 2,
                                        (2 * k, "count both runners' laps together")],
                                  rng, lo=1, unit=TIMES, order="asc")
    scene = animate_run(k, 1 if slow_cw else k - 1, k - 1 if slow_cw else 1, k, (cw, acw), letters,
                        f"{cw} (blue) runs clockwise, {acw} (red) runs the other way. Watch where they meet, and who runs how far.",
                        f"They met {k} times, and each time {fast} ran {k - 1} parts: {k} × {k - 1} = {k * (k - 1)} parts. {k} parts "
                        f"are one lap, so {fast} ran {ans} times around.")
    return Question(text=text, animation=scene,
                    figure=circle_pic(letters, cw, acw), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, int(laps_fast)))


@variant(difficulty=2,
         key_idea="Between two meetings they run one lap together: see how much of it each one runs, then count the stretches.")
def skip_points(rng, harder):
    """The first meeting is 2 or 3 points along, so they skip points and go round more than once."""
    k, s = rng.choice([(5, 2), (7, 2), (7, 3), (8, 3)]) if harder else rng.choice([(6, 2), (8, 2)])
    cw, acw = _story(rng)
    slow_cw = rng.random() < 0.6
    slow, fast = (cw, acw) if slow_cw else (acw, cw)
    letters = LET_A[:k]
    g = gcd(k, s)
    n_meet = k // g
    idx = [(i * s if slow_cw else -i * s) % k for i in range(1, n_meet + 1)]
    order = [letters[i] for i in idx]
    slow_laps, fast_laps_ = s // g, (k - s) // g
    meets, lc, la = simulate(k * k, s if slow_cw else k - s, k - s if slow_cw else s)
    assert [m // k for m in meets] == idx
    intro = (f"{cw} and {acw} start at the same time from point A of the circle. {cw} runs clockwise, "
             f"{acw} runs anticlockwise (see picture). ")
    ask_laps = rng.random() < 0.5
    if ask_laps:
        text = intro + (f"They meet for the first time at {_listing(order)}. "
                        f"How many times has {fast} run around the circle by then?")
        ans = fast_laps_
        sol = (f"Each time, {slow} runs {s} of the {k} parts and {fast} runs the other {k - s}. "
               f"They meet {n_meet} times, so {fast} runs {n_meet} × {k - s} = {n_meet * (k - s)} parts "
               f"= {ans} times around.")
        mistakes = [(n_meet, "count the meetings instead of the laps"),
                    (k - s, "count the parts of one stretch instead of the laps"),
                    (slow_laps, "count the slow runner's laps"), n_meet - 1, ans + 1]
        value = int(la if slow_cw else lc)
    else:
        text = intro + (f"They meet for the first time at point {order[0]} and keep on running. "
                        f"How many times do they meet until they are together at point A again? "
                        f"(Count the meeting at A, but not the start.)")
        ans = n_meet
        sol = (f"{slow} moves {s} letters on from one meeting to the next: "
               f"{', '.join(order)}. That is {ans} meetings.")
        mistakes = [(k, "think they meet at every letter"), k - 1,
                    (n_meet - 1, "forget to count the meeting at A"), (n_meet + 1, "count the start as a meeting too"),
                    (fast_laps_, "count the laps instead of the meetings"), k // s]
        value = len(meets)
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1, unit=TIMES if ask_laps else "",
                                  order="asc")
    scene = animate_run(k, s if slow_cw else k - s, k - s if slow_cw else s, n_meet, (cw, acw), letters,
                        f"{cw} (blue) runs clockwise, {acw} (red) runs the other way. Watch where they meet, and who runs how far.",
                        f"They met {n_meet} times, and each time {fast} ran {k - s} parts: {n_meet} × {k - s} = {n_meet * (k - s)} "
                        f"parts. {k} parts are one lap, so {fast} ran {ans} {'time' if ans == 1 else 'times'} around." if ask_laps else
                        f"Now they are together at the start again. They met {n_meet} times.")
    return Question(text=text, animation=scene,
                    figure=circle_pic(letters, cw, acw), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, value))


def _ratio_points(m):
    """Number of points on the circle so that the first meeting falls on a point."""
    return m + 1 if m + 1 >= 5 else 2 * (m + 1)


@variant(difficulty=2,
         key_idea="Until they meet they run one lap together, so share the circle the way their speeds are shared.")
def where_first(rng, harder):
    """Reverse: the speeds are given; at which point do they meet first?"""
    m = rng.choice([3, 5, 7]) if harder else rng.choice([2, 3, 4])
    k = _ratio_points(m)
    cw, acw = _story(rng)
    slow_cw = rng.random() < 0.5
    slow, fast = (cw, acw) if slow_cw else (acw, cw)
    letters = LET_P[:k]
    j = k // (m + 1)                       # points the slow child covers
    pos = j if slow_cw else k - j          # clockwise index of the meeting point
    text = (f"{cw} and {acw} start together at point P and run around the circle in opposite directions: "
            f"{cw} clockwise and {acw} anticlockwise (see picture). The points are evenly spaced. "
            f"{fast} runs {m} times as fast as {slow}. At which point do they meet for the first time?")
    sol = (f"Until they meet they run once around the circle together, and {fast} runs {m} times as far: "
           f"{slow} runs 1 part and {fast} {m} parts of {m + 1}. 1 part of {m + 1} is {j} "
           f"of the {k} gaps, so {slow} only gets to point {letters[pos]}.")
    mirror = (k - pos) % k
    at = lambda d: (d if slow_cw else k - d) % k            # the point d gaps along the slow runner's way
    why = {mirror: "go the wrong way around the circle"}
    for i, t in ((at(k // m) if k % m == 0 else pos, f"share the circle into {m} parts instead of {m + 1}"),
                 (at(m), f"move {m} points along, because {fast} is {m} times as fast"),
                 (at(k // 2), "think they meet halfway"), (at(1), "think the slow runner moves only one point"),
                 (0, "think they first meet back at the start")):
        if i != pos:
            why.setdefault(i, t)
    others = [i for i in range(k) if i != pos and i not in why]
    labelled = [i for i in why if i != pos]
    wrong = ([mirror] + rng.sample([i for i in labelled if i != mirror], min(3, len(labelled) - 1)))
    wrong += rng.sample(others, 4 - len(wrong))
    opts = sorted(wrong + [pos])
    meets, _, _ = simulate(k * (m + 1), 1 if slow_cw else m, m if slow_cw else 1)
    first = meets[0]
    scene = animate_run(k, j if slow_cw else k - j, k - j if slow_cw else j, 1, (cw, acw), letters,
                        f"{fast} is {m} times as fast as {slow}. So when {slow} runs 1 share, {fast} runs {m} shares: cut the circle "
                        f"into 1 + {m} = {m + 1} equal shares.",
                        f"{slow} ran 1 of the {m + 1} shares, {fast} ran {m}. They first meet at point {letters[pos]}.")
    return Question(text=text, animation=scene,
                    figure=circle_pic(letters, cw, acw),
                    choices=Choices([f"point {letters[i]}" for i in opts], {n: why[i] for n, i in enumerate(opts) if i in why}),
                    answer=opts.index(pos), solution=sol,
                    check=lambda i: opts[i] * (m + 1) == first)


@variant(difficulty=3,
         key_idea="Between two meetings they run one lap together, so the meetings are the laps of both runners added together.")
def count_meetings(rng, harder):
    """Reverse: the laps are given; how many meetings were there?"""
    a, b = (rng.choice([(2, 3), (2, 5), (3, 4), (3, 5)]) if harder
            else (1, rng.choice([2, 3, 4, 5])))
    cw, acw = _story(rng)
    slow_cw = rng.random() < 0.5
    slow, fast = (cw, acw) if slow_cw else (acw, cw)
    once = "once" if a == 1 else f"{a} times"
    text = (f"{cw} runs clockwise and {acw} runs anticlockwise around a circle. They start together at "
            f"point A. When they are together at point A again for the first time, {slow} has run around "
            f"the circle {once} and {fast} {b} times. How many times did they meet? "
            f"(Count the meeting at A, but not the start.)")
    ans = a + b
    sol = (f"Between two meetings they run exactly once around the circle together. Together they ran "
           f"{a} + {b} = {ans} times around, so they met {ans} times.")
    meets, lc, la = simulate(a + b, a if slow_cw else b, b if slow_cw else a)
    assert (lc, la) == ((a, b) if slow_cw else (b, a))
    mistakes = [(b, f"count only {fast}'s laps"), (a + b - 1, "forget the meeting at A"), (a * b, "multiply the laps instead of adding them"),
                (a + b + 1, "count the start as a meeting too"), (b - a, "take the laps away instead of adding them"),
                (b - 1, f"count {fast}'s laps and forget the meeting at A")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1, order="asc")
    scene = animate_run(a + b, a if slow_cw else b, b if slow_cw else a, a + b, (cw, acw), ["A"] + [""] * (a + b - 1),
                        f"{cw} (blue) runs clockwise, {acw} (red) runs the other way. Count the meetings!",
                        f"{slow} ran {a} and {fast} ran {b} times around: together {a} + {b} = {ans} laps. One lap together is one "
                        f"meeting, so they met {ans} times.")
    return Question(text=text, animation=scene,
                    figure=circle_pic(["A"], cw, acw, max_px=90), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, len(meets)))


@variant(difficulty=3,
         key_idea="Work out how many laps each one runs in that time; every lap they run together is one meeting.")
def minutes(rng, harder):
    """Lap times in minutes: how often do they meet?"""
    pairs = ([(6, 3), (12, 4), (12, 6), (20, 5), (15, 10), (10, 10), (30, 6), (8, 8)] if harder
             else [(6, 3), (12, 6), (12, 4), (6, 6), (10, 10)])
    L, M = rng.choice(pairs)
    base = lcm(L, M)
    T = base * rng.choice([n for n in range(1, 6) if base * n <= (60 if harder else 24)])
    cw, acw = _story(rng)
    slow_cw = rng.random() < 0.5
    slow, fast = (cw, acw) if slow_cw else (acw, cw)
    same = L == M
    text = (f"{cw} and {acw} start together at the same spot of a round track. {cw} runs clockwise and "
            f"{acw} runs anticlockwise. {slow} needs {L} minutes to run once around, "
            f"{fast} {'also' if same else 'only'} needs {M} minutes. After {T} minutes they stop "
            f"— both are back at the start together. How many times did they meet? "
            f"(Count the meeting at the end, but not the start.)")
    ls, lf = T // L, T // M
    ans = ls + lf
    sol = (f"Between two meetings they run once around the track together. In {T} minutes {slow} runs "
           f"{ls} and {fast} runs {lf} times around: {ls} + {lf} = {ans} laps together, so {ans} meetings.")
    mistakes = [(lf - ls, "take the laps away instead of adding them"), (lf, f"count only {fast}'s laps"),
                (ls, f"count only {slow}'s laps"), (ans - 1, "forget the meeting at the end"), (ans + 1, "count the start as a meeting too"),
                (T // (L + M) if T >= L + M else 0, "add the two lap times")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1, order="asc")
    meets, _, _ = simulate(L * M, M if slow_cw else L, L if slow_cw else M, steps=T)
    scene = animate_run(base // L + base // M, base // (L if slow_cw else M), base // (M if slow_cw else L), base // L + base // M,
                        (cw, acw), ["start"] + [""] * (base // L + base // M - 1),
                        f"In {base} minutes {slow} runs {_laps(base // L)} and {fast} runs {_laps(base // M)}. Watch these {base} "
                        "minutes and count the meetings.",
                        f"In {base} minutes they met {base // L + base // M} times"
                        + (f". {T} minutes are {T // base} times as long: {T // base} × {base // L + base // M} = {ans} meetings."
                           if T > base else "."))
    return Question(text=text, animation=scene,
                    figure=circle_pic(["start"], cw, acw, max_px=90), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, len(meets)))



# ------------------------------------------------------------------ teaching page
# Black-and-white printing: Lisa's path is black, Max's is light grey.
RED = colors.black
BLUE = colors.Color(0.62, 0.62, 0.62)


def _path(f, cx, cy, r, a0, a1, color, width=3.0):
    """A thick coloured arc from angle a0 to a1 (degrees), with an arrowhead at a1."""
    import math
    n = max(4, int(abs(a1 - a0) / 6))
    pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]):
        f.line(p, q, width=width, color=color)
    t = math.radians(a1)
    sgn = 1 if a1 > a0 else -1
    tip = pts[-1]
    d = (-math.sin(t) * sgn, math.cos(t) * sgn)
    nn = (math.cos(t), math.sin(t))
    base = (tip[0] - d[0] * 0.2, tip[1] - d[1] * 0.2)
    f.poly([tip, (base[0] + nn[0] * 0.1, base[1] + nn[1] * 0.1), (base[0] - nn[0] * 0.1, base[1] - nn[1] * 0.1)],
           fill=color, width=0.5)


def _teach_circle():
    """The original: Lisa's piece A->B (1 part, black, outside), Max's piece A->D->C->B (3 parts, grey, inside)."""
    import math
    cx, cy, R = 2.2, 1.7, 1.0
    f = Fig(4.4, 3.4, max_px=125, margin=4, font_size=11)
    f.arc(cx, cy, R, 0, 360, width=1.0)
    for i, lab in enumerate("ABCD"):
        a = math.radians(90 - 90 * i)
        f.circle(cx + R * math.cos(a), cy + R * math.sin(a), 0.05, fill=colors.white, width=0.8)
        f.text(cx + 0.8 * R * math.cos(a), cy + 0.8 * R * math.sin(a), lab, size=11)
    _path(f, cx, cy, 1.18, 88, 4, RED)                 # Lisa: A -> B clockwise, outside
    _path(f, cx, cy, 0.6, 92, 360 - 4, BLUE)           # Max: A -> D -> C -> B anticlockwise, inside
    f.text(cx + 1.05, cy + 1.25, "Lisa: 1 part", anchor="start", size=11)
    f.text(cx - 1.05, cy + 1.25, "Max: 3 parts", anchor="end", size=11)
    f.text(cx, 0.15, "First meeting at B: 1 part + 3 parts = the whole circle", size=10, italic=True)
    return f.drawing()


def _teach_line():
    """The circle cut open at A and laid flat."""
    f = Fig(8.4, 1.6, scale=30, margin=4, font_size=11)
    y = 0.6
    f.line((0.2, y), (8.2, y), width=1.2)
    for i, lab in enumerate("ABCDA"):
        x = 0.2 + 2 * i
        f.line((x, y - 0.12), (x, y + 0.12), width=1.2)
        f.text(x, y - 0.4, lab, size=11)
    f.line((0.2, y + 0.35), (2.2, y + 0.35), width=3, color=RED)
    f.line((2.2, y + 0.55), (8.2, y + 0.55), width=3, color=BLUE)
    f.text(1.2, y + 0.8, "Lisa →", size=10)
    f.text(5.2, y + 0.95, "← Max", size=10)
    return f.drawing()


def teach():
    rows = [["Meeting", "Where", "Lisa has run", "Max has run"]]
    for i, lab in enumerate("BCDA", 1):
        rows.append([str(i), lab, f"{i} part{'s' if i > 1 else ''}", f"{3 * i} parts"])
    return [
        ("h", "How to think about it: two runners going opposite ways round a circle"),
        "In these questions two children start at the same spot and run around a circle in <b>opposite "
        "directions</b>, so they keep meeting. You are asked where they meet, how often, or how many times one "
        "of them runs around.",
        ("tip", "<b>The big idea:</b> between two meetings, the two runners <b>together</b> run exactly "
                "<b>once around the circle</b>."),
        "Why? Right after a meeting they stand on the same spot. They run apart, and they meet again when the "
        "gap between them is closed — that is when Lisa's piece and Max's piece together make the whole circle.",
        _teach_circle(),
        ("h", "Step by step: the contest question"),
        ("-", "<b>1. Cut the circle into equal parts.</b> The letters A, B, C, D cut it into 4 equal parts."),
        ("-", "<b>2. Who runs how much until the first meeting?</b> They meet at B. Lisa ran A to B: "
              "<b>1 part</b>. Max ran A to D to C to B: <b>3 parts</b>. Together 4 parts = once around."),
        ("-", "<b>3. It is the same every time.</b> From one meeting to the next, Lisa runs 1 more part "
              "and Max 3 more parts."),
        ("-", "<b>4. Keep count in a table.</b>"),
        ("table", rows),
        ("-", "<b>5. Change parts into laps.</b> Max ran 12 parts, and 4 parts make one lap: "
              "12 ÷ 4 = <b>3 times around</b>."),
        ("h", "Another way to see it"),
        "Cut the circle open at A and lay it flat. Lisa starts at the left end, Max at the right end. "
        "They meet where their two pieces touch — the two pieces always fill the whole line.",
        _teach_line(),
        ("h", "Watch out"),
        ("-", "The number of <b>meetings</b> (4) is not the number of <b>laps</b> (3). Read what the question asks."),
        ("-", "Check your answer: Lisa's laps + Max's laps = number of meetings. Here 1 + 3 = 4."),
        ("-", "If they run equally fast, each runs half the circle: they meet exactly opposite the start."),
        ("tip", "<b>Try it yourself:</b> walk around a table with a friend or your brother, in opposite directions, one of "
                "you slowly and one fast. Stop every time you meet and count how many parts each of you walked."),
    ]


# ------------------------------------------------------------------ warm-ups (small steps)
@warmup
def w_equal_speed(rng, harder):
    """Equally fast: they meet opposite the start."""
    a, b = _story(rng)
    k = rng.choice([6, 8])
    letters = LET_P[:k]
    text = (f"{a} and {b} start together at point P and run around the circle in opposite directions. "
            f"They run <b>equally fast</b>. At which point do they meet for the first time?")
    meets, _, _ = simulate(2 * k, 1, 1)             # 2 ticks per gap
    pos = k // 2
    others = [i for i in range(k) if i != pos]
    opts = sorted([pos] + rng.sample(others, 4))
    sol = (f"Equally fast means each runs half of the circle. Half of {k} gaps is {k // 2} gaps: "
           f"point {letters[pos]}, right opposite P.")
    return Question(text=text, figure=circle_pic(letters, a, b), choices=[f"point {letters[i]}" for i in opts],
                    answer=opts.index(pos), solution=sol, check=lambda i: 2 * opts[i] == meets[0])


@warmup
def w_parts_first(rng, harder):
    """Until the first meeting: slow part + fast part = whole circle."""
    a, b = _story(rng)
    k, s = rng.choice([(4, 1), (5, 1), (6, 1), (6, 2), (8, 3)])
    text = (f"A circle is cut into {k} equal parts. {a} and {b} start together and run in opposite "
            f"directions. When they meet for the first time, {a} has run {s} part{'s' if s > 1 else ''}. "
            f"How many parts has {b} run?")
    ans = k - s
    sol = f"Together they ran once around, that is {k} parts. {k} − {s} = {ans}."
    _, lc, la = simulate(k, s, k - s, steps=1)
    choices, ai = numeric_choices(ans, [s, k, k + s, ans - 1, ans + 1], rng, lo=1, order="asc",
                                  unit=("part", "parts"))
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, int(la * k)))


@warmup
def w_next_meeting(rng, harder):
    """They meet at the next point; where is the second meeting?"""
    a, b = _story(rng)
    k = 5
    letters = LET_P[:k]
    text = (f"{a} runs clockwise and {b} anticlockwise (see picture). They start together at P and meet "
            f"for the first time at Q. They keep running just as fast. Where do they meet the second time?")
    meets, _, _ = simulate(k * k, 1, k - 1)
    sol = (f"Each time, {a} runs 1 part (one point further) and {b} the other {k - 1} parts. "
           f"So the second meeting is one point after Q: at R.")
    opts = list(range(k))
    return Question(text=text, figure=circle_pic(letters, a, b), choices=[f"point {c}" for c in letters],
                    answer=2, solution=sol, check=lambda i: opts[i] * k == meets[1])


@warmup
def w_total_parts(rng, harder):
    """The same piece every time: multiply."""
    a, b = _story(rng)
    k = rng.choice([4, 5, 6])
    text = (f"A circle is cut into {k} equal parts. Every time {a} and {b} meet, {b} has run "
            f"{k - 1} more parts. How many parts has {b} run after {k} meetings?")
    ans = k * (k - 1)
    sol = f"{k} meetings × {k - 1} parts = {ans} parts."
    _, _, la = simulate(k * k, 1, k - 1)              # k meetings = until both are back at the start
    choices, ai = numeric_choices(ans, [k + k - 1, k * k, ans - k, k - 1, ans + 1], rng, lo=1, order="asc",
                                  unit=("part", "parts"))
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, int(la * k)))


@warmup
def w_parts_to_laps(rng, harder):
    """From parts to laps: divide."""
    a, _ = _story(rng)
    k = rng.choice([4, 5, 6])
    laps = rng.choice([2, 3, 4])
    n = k * laps
    text = (f"A circle is cut into {k} equal parts. {a} runs {n} parts around the circle. "
            f"How many times has {a} run around the circle?")
    sol = f"One time around is {k} parts. {n} ÷ {k} = {laps}."
    value = sum(1 for t in range(1, n + 1) if t % k == 0)   # count the times a passes the start
    choices, ai = numeric_choices(laps, [n, k, laps + 1, laps - 1, n - k], rng, lo=1, order="asc", unit=TIMES)
    return Question(text=text, choices=choices, answer=ai, solution=sol, check=value_check(choices, value))

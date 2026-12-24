"""2020 Q23 (IKMC, Class 3-4 Ecolier) - which key can NOT be cut into three different figures of five squares?

Original: five keys, each drawn with 15 shaded squares (a head with a hole, a stem and some teeth).
Which key would it be impossible to cut into three different figures of five shaded squares?
Answer key (Ecolier row): B.
Every way to cut key B into three pieces of five squares gives two pieces that are the same figure
(4 ways to cut it, none with three different figures); each of the other keys has a cut whose three
figures are all different. (I re-solved all five keys by brute force: A, C, D, E can be cut, B cannot,
whether or not flipping a figure over counts as "the same".)

Core skill: cutting a shape into pieces of a given size and then comparing the pieces. Start where
the key can only be cut one way (the end of a long stem, a square that sticks out), cut there,
and see what is left. The trap: finding one cut and stopping - the pieces must also be all different,
and two pieces that are the same figure turned round (or flipped over) are NOT different.

The keys are made at random (a head ring of 8 squares, a stem and a few extra squares) and kept
only when the answer does not depend on whether flipping counts: a "possible" key has a cut with
all pieces different even when flipping is allowed; an "impossible" key has none even when it is not.
"""
from itertools import combinations

from kangaroo import Question, anim, numeric_choices, variant
from kangaroo.choices import Choices, number_in, text_choices
from kangaroo.polyomino import DARK, draw_shape, neighbours, normalize, orientations, random_shape, same_shape

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q23",
    "skill": "Cut where there is only one way (the end of the stem, a square that sticks out), then compare the "
             "pieces: a cut only works if no two pieces are the same figure, even turned round or flipped",
    "topics": ["spatial", "geometry", "logic"],
    "keywords": ["cutting keys", "different pieces", "splitting shapes"],
    "sticker": ("🔑", "Key cutter"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 4,
}

NUM = {2: "two", 3: "three", 4: "four"}
FIG_WORDS = {4: "four", 5: "five", 6: "six"}


# ------------------------------------------------------------------ shapes and cuts
def key_shape(rng, n):
    """A key of n squares: a 3x3 ring (head with a hole), a stem going down, a few extra squares."""
    H = 12
    cells = {(x, H + y) for x in range(3) for y in range(3)} - {(1, H + 1)}
    extra = 0
    while len(cells) < n:
        pool = sorted(cells, key=lambda c: c[1]) if rng.random() < 0.65 else sorted(cells)
        c = pool[0] if rng.random() < 0.7 else rng.choice(sorted(cells))
        nb = rng.choice(neighbours(c))
        if nb in cells or nb == (1, H + 1) or not -1 <= nb[0] <= 3:
            continue
        if nb[1] >= H:   # around the head: at most two extra squares there
            if nb[1] > H + 3 or extra >= 2 or (nb[1] == H + 3 and nb[0] not in (0, 1, 2)):
                continue
            if H <= nb[1] <= H + 2 and 0 <= nb[0] <= 2:
                continue
            extra += 1
        cells.add(nb)
    return normalize(cells)


def pieces_at(free, cell, k):
    """Every connected set of k squares inside `free` that has `cell` as its smallest square."""
    out, seen = set(), set()

    def grow(cur):
        if len(cur) == k:
            out.add(frozenset(cur))
            return
        for c in cur:
            for nb in neighbours(c):
                if nb in free and nb not in cur and nb > cell:
                    key = frozenset(cur | {nb})
                    if key not in seen:
                        seen.add(key)
                        grow(cur | {nb})
    grow({cell})
    return out


def cuts(cells, k):
    """Every way to cut the shape into connected pieces of k squares (each cut: a tuple of pieces)."""
    res = []

    def rec(free, acc):
        if not free:
            res.append(tuple(acc))
            return
        c = min(free)
        for p in pieces_at(free, c, k):
            rec(free - p, acc + [p])
    rec(frozenset(cells), [])
    return res


def canon(piece, flip=True):
    return min(tuple(sorted(o)) for o in orientations(piece, flip))


def all_different(cut, flip=True):
    return len({canon(p, flip) for p in cut}) == len(cut)


class Key:
    """A key with all its cuts sorted into the ones with all pieces different and the others."""
    def __init__(self, cells, k):
        self.cells = cells
        self.k = k
        self.cuts = cuts(cells, k)
        self.good = [c for c in self.cuts if all_different(c, True)]
        self.good_rot = [c for c in self.cuts if all_different(c, False)]

    @property
    def impossible(self):    # it can be cut into pieces, but never into different ones (flipping or not)
        return bool(self.cuts) and not self.good_rot

    @property
    def possible(self):
        return bool(self.good)


def sample(rng, n, k, want, tries=40000):
    """Draw random keys until `want(key)` is true for as many as asked: want = [(test, how many)]."""
    got = [[] for _ in want]
    for _ in range(tries):
        key = Key(key_shape(rng, n), k)
        for i, (test, cnt) in enumerate(want):
            if len(got[i]) < cnt and test(key) and all(key.cells != o.cells for g in got for o in g):
                got[i].append(key)
                break
        if all(len(g) >= cnt for g, (_, cnt) in zip(got, want)):
            return got
    raise RuntimeError("no keys found")


def brute_cuts(cells, k, parts):
    """The same cuts found differently (try every choice of squares for each piece): for the answer checks."""
    cells = sorted(cells)

    def connected(cs):
        cs = set(cs)
        stack = [next(iter(cs))]
        seen = {stack[0]}
        while stack:
            for nb in neighbours(stack.pop()):
                if nb in cs and nb not in seen:
                    seen.add(nb)
                    stack.append(nb)
        return len(seen) == len(cs)

    out = []

    def rec(left, acc):
        if len(acc) == parts - 1:
            if connected(left):
                out.append(acc + [frozenset(left)])
            return
        first, rest = left[0], left[1:]
        for sub in combinations(rest, k - 1):
            piece = (first,) + sub
            if connected(piece):
                rec([c for c in left if c not in piece], acc + [frozenset(piece)])
    rec(cells, [])
    return out


def different_cut_exists(cells, k, parts):
    """Independent check: is there a cut whose pieces are pairwise different (flipping counts as the same)?"""
    return any(all(not same_shape(a, b) for a, b in combinations(cut, 2)) for cut in brute_cuts(cells, k, parts))


# ------------------------------------------------------------------ drawing and wording
def pic(cells, hi=90):
    h = max(y for _, y in cells) + 1
    return draw_shape(cells, scale=min(11, hi / h), fill=DARK)


def question_line(parts, k):
    return f"{NUM[parts]} different figures of {FIG_WORDS[k]} shaded squares"


NOTE = "A figure turned round or flipped over is not a different figure."


# ------------------------------------------------------------------ the animation (practice website)
COLOURS = ["#f2a65a", "#6fa8ea", "#7cc47c", "#d49be0"]


def _size(piece):
    return max(x for x, _ in piece) - min(x for x, _ in piece) + 1, max(y for _, y in piece) - min(y for _, y in piece) + 1


def _mid(piece):
    return (min(x for x, _ in piece) + max(x for x, _ in piece) + 1) / 2, (min(y for _, y in piece) + max(y for _, y in piece) + 1) / 2


def _onto(a, b):
    """How to turn (degrees) and flip piece a so that it lies exactly on piece b, or None. No flip if possible."""
    (ax, ay), (bx, by) = _mid(a), _mid(b)
    goal = {(x + 0.5 - bx, y + 0.5 - by) for x, y in b}
    for flip in (1, -1):
        for deg, (c, s) in ((0, (1, 0)), (90, (0, 1)), (-90, (0, -1)), (180, (-1, 0))):     # clockwise, as on the screen
            if {(c * p * flip + s * q, -s * p * flip + c * q) for p, q in ((x + 0.5 - ax, y + 0.5 - ay) for x, y in a)} == goal:
                return deg, flip
    return None


def match(cut):
    """Two pieces of the cut that are the same figure: (i, j, turn, flip), or None. Not flipped if possible."""
    pairs = [(i, j, *w) for i, j in combinations(range(len(cut)), 2) for w in [_onto(cut[i], cut[j])] if w]
    return min(pairs, key=lambda p: (p[3] < 0, abs(p[2])), default=None)


class Cutter:
    """A key on the left; each cut lays its pieces out on the right."""

    def __init__(self, shows):
        """shows: [(cells, cut), ...]"""
        kw, kh = max(_size(c)[0] for c, _ in shows), max(_size(c)[1] for c, _ in shows)
        self.gap = 0.8
        self.x0 = kw + 1.6
        room = max(sum(_size(p)[0] + self.gap for p in cut) for _, cut in shows)
        W = self.x0 + room
        self.H = max(kh, 5)
        self.sc = anim.Scene(W, self.H, scale=min(30, 350 / W, 300 / self.H), margin=8)
        self.keys, self.shows = {}, shows
        for cells, _ in shows:
            if cells not in self.keys:
                self.keys[cells] = self.sc.actor(f"key{len(self.keys)}", [self.squares(cells, 0, 0, "#777")], o=0 if self.keys else 1)
        for n, (cells, cut) in enumerate(shows):
            m = match(cut)
            for i, p in sorted(enumerate(cut), key=lambda ip: bool(m) and ip[0] == m[0]):     # the one that moves is on top
                x, y = _mid(p)
                self.sc.actor(f"c{n}-{i}", [self.squares(p, x, y, COLOURS[i])], x=x, y=y, o=0)
        self.old = []

    @staticmethod
    def squares(cells, cx, cy, fill):
        return anim.poly(*[[(x - cx, y - cy), (x + 1 - cx, y - cy), (x + 1 - cx, y + 1 - cy), (x - cx, y + 1 - cy)]
                           for x, y in sorted(cells)], fill=fill, width=1.2)

    def show(self, n, say):
        """Cut number n: colour the pieces, take them apart, and lay two matching ones on each other."""
        cells, cut = self.shows[n]
        first = [anim.move(k, o=0.25 if c == cells else 0) for c, k in self.keys.items()]
        if self.old:
            first.append(anim.move(self.old, o=0))
        mine = [f"c{n}-{i}" for i in range(len(cut))]
        x, spots, out = self.x0, [], []
        for i, p in enumerate(cut):
            spots.append((x + _size(p)[0] / 2, self.H / 2))
            out.append(anim.move(mine[i], x=spots[i][0], y=spots[i][1]))
            x += _size(p)[0] + self.gap
        phases = [first + [anim.move(mine, o=1)], out]
        m = match(cut)
        if m:
            i, j, deg, flip = m
            phases.append([anim.move(mine[i], x=spots[j][0] + 0.2, y=spots[j][1] + 0.2, r=deg, sx=flip, o=0.85)])
        self.sc.step(say, *phases, ms=1200)
        self.old = mine


SAME = "Two pieces are the same figure: one fits exactly on the other."


def animate_impossible(imp, poss, parts):
    """First a key that works, then every cut (at most 5) of the key that does not."""
    cut = next(iter(poss.good))
    some = imp.cuts[:5]
    c = Cutter([(poss.cells, cut)] + [(imp.cells, x) for x in some])
    c.sc.step(f"Here is a key that can be cut into {NUM[parts]} different figures. Cut it and compare the pieces.")
    c.show(0, f"{'Both' if parts == 2 else f'All {NUM[parts]}'} figures are different, even when you turn or flip them. This key works.")
    for n, _ in enumerate(some, 1):
        c.show(n, (f"Another key. " if n == 1 else f"Cut number {n}. ") + SAME)
    left = len(imp.cuts) - len(some)
    c.sc.step(f"There is no other way to cut this key. So it can never give {NUM[parts]} different figures." if not left else
              f"The other {left} way{'s' if left > 1 else ''} to cut this key also give{'' if left > 1 else 's'} two matching pieces. So it never works.")
    c.sc.ending(sorted(imp.cells))
    return c.sc.data


def animate_figure(key, parts):
    bad = next(x for x in key.cuts if not all_different(x))
    c = Cutter([(key.cells, bad), (key.cells, key.good[0])])
    c.sc.step(f"Cut the key into {NUM[parts]} figures. They must all be different.")
    c.show(0, SAME + " So this cut is not the right one.")
    c.show(1, f"Try another cut: now all {NUM[parts]} figures are different. These are the pieces.")
    c.sc.ending(sorted(canon(p) for p in key.good[0]))
    return c.sc.data


def animate_count(key, parts):
    c = Cutter([(key.cells, x) for x in key.cuts])
    c.sc.step("Try every way to cut the key, and count only the cuts where all the figures are different.")
    good = 0
    for n, x in enumerate(key.cuts):
        if all_different(x):
            good += 1
            c.show(n, f"All {NUM[parts]} are different: this cut counts. That is number {good}.")
        else:
            c.show(n, SAME + " This cut does not count.")
    c.sc.step(f"These are all the ways to cut it. In {good} of them the figures are all different.")
    return c.sc.data


# ------------------------------------------------------------------ variants
def impossible_question(rng, n, k, parts, diff):
    imp, poss = sample(rng, n, k, [(lambda s: s.impossible, 1), (lambda s: s.possible, 4)])
    keys = imp + poss
    rng.shuffle(keys)
    ai = keys.index(imp[0])
    labels = {}
    for i, s in enumerate(keys):
        if i == ai:
            continue
        labels[i] = ("miss the one cut that works - the other cuts have two matching pieces" if len(s.good) == 1
                     else "stop after a cut with two matching pieces and think there is no other")
    imp_s = imp[0]
    letter = "ABCDE"[ai]
    how = (f"in {len(imp_s.cuts)} ways, and every time two of the pieces are the same figure"
           if len(imp_s.cuts) > 1 else "in only one way, and two of its pieces are the same figure")
    sol = (f"Key {letter} can be cut into pieces of {FIG_WORDS[k]} squares {how}. "
           f"Each of the other keys has a cut where all the figures are different.")
    choices = Choices([f"key {L}" for L in "ABCDE"], labels)
    cells_of = [s.cells for s in keys]

    def check(i):   # brute force: no cut of this key has pairwise different pieces
        return not different_cut_exists(cells_of[i], k, parts)
    text = f"{NOTE}\n\nWhich key would it be <b>impossible</b> to cut into {question_line(parts, k)}?"
    return Question(text=text, choices=choices, choice_figures=[pic(c) for c in cells_of], answer=ai,
                    solution=sol, difficulty=diff, check=check, animation=animate_impossible(imp_s, poss[0], parts))


@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Cut where there is only one way, like a square that sticks out, then check that no two pieces are the same, even turned or flipped.")
def impossible_key(rng, harder):
    """The contest question: five keys of 15 squares, which one can never be cut into 3 different figures of 5?"""
    return impossible_question(rng, 20 if harder else 15, 5, 4 if harder else 3, 1)


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Start at the end where there is only one way to cut, then check that the two pieces are different, even turned or flipped.")
def two_pieces(rng, harder):
    """Only two pieces: keys of 10 squares cut into two different figures of five (six squares each when harder)."""
    return impossible_question(rng, 12 if harder else 10, 6 if harder else 5, 2, 1)


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Start where there is only one way to cut, and see what shape that piece must have.")
def which_figure(rng, harder):
    """Turned round: the key is cut into different figures - which of these figures is one of them?"""
    n, k, parts = (20, 5, 4) if harder else (15, 5, 3)
    [key] = sample(rng, n, k, [(lambda s: len(s.good) == 1 and len(s.cuts) > 1, 1)])[0]
    cut = key.good[0]
    right = rng.choice(cut)
    in_good = {canon(p) for p in cut}
    wrong, seen = [], set(in_good)
    for c in key.cuts:                       # pieces of the cuts that do not work are tempting
        for p in c:
            if canon(p) not in seen and len(wrong) < 3:
                seen.add(canon(p))
                wrong.append((normalize(p), "pick a piece from a cut where two pieces match"))
    while len(wrong) < 4:
        s = random_shape(rng, k, 4, 4)
        if canon(s) not in seen:
            seen.add(canon(s))
            wrong.append((s, "pick a figure that does not fit into the key like that"))
    opts = [(normalize(right), None)] + wrong
    opts = [(rng.choice(orientations(sh)), t) for sh, t in opts]   # drawn turned, so they must be turned in your head
    rng.shuffle(opts)
    ai = next(i for i, (_, t) in enumerate(opts) if t is None)
    choices = Choices([f"figure {L}" for L in "ABCDE"], {i: t for i, (_, t) in enumerate(opts) if t})
    shapes = [s for s, _ in opts]
    letter = "ABCDE"[ai]
    sol = (f"Only one cut gives {NUM[parts]} different figures. The figure {letter} is one of its pieces. "
           f"The other figures come from cuts where two pieces match, or do not fit at all.")
    cells, kk = key.cells, k

    def check(i):   # some cut with all pieces different has a piece like this figure
        all_cuts = brute_cuts(cells, kk, parts)
        return any(all(not same_shape(a, b) for a, b in combinations(cut_, 2))
                   and any(same_shape(shapes[i], p) for p in cut_) for cut_ in all_cuts)
    text = (f"The key is cut into {question_line(parts, k)}. {NOTE}\n\nWhich of these figures is one of "
            f"the {NUM[parts]} pieces?")
    return Question(text=text, figure=pic(key.cells, 130), choices=choices, choice_figures=[pic(s, 40) for s in shapes],
                    answer=ai, solution=sol, difficulty=2, check=check, animation=animate_figure(key, parts))


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Start where the cut is forced and try every way from there, keeping only cuts where all pieces are different.")
def how_many_cuts(rng, harder):
    """In how many ways can the key be cut into different figures?"""
    n, k, parts = (20, 5, 4) if harder else (15, 5, 3)
    cap = 8 if harder else 6    # not too many cuts to count by hand
    [key] = sample(rng, n, k, [(lambda s: 2 <= len(s.good) <= 4 and len(s.good) < len(s.cuts) <= cap, 1)])[0]
    ans = len(key.good)
    choices, ai = numeric_choices(ans, [(len(key.cuts), "count the cuts where two pieces are the same figure too"),
                                        (1, "stop after the first cut that works")], rng, lo=1, order="asc")
    cells, kk = key.cells, k
    sol = (f"There are {len(key.cuts)} ways to cut the key into pieces of {FIG_WORDS[k]} squares. In {ans} of them "
           f"all {NUM[parts]} figures are different, the others have at least two figures that match.")

    def check(i):   # count the cuts again, written differently
        all_cuts = brute_cuts(cells, kk, parts)
        good = [c for c in all_cuts if all(not same_shape(a, b) for a, b in combinations(c, 2))]
        return number_in(choices[i]) == len(good)
    text = (f"The key can be cut into {NUM[parts]} figures of {FIG_WORDS[k]} shaded squares in several ways. "
            f"Cuts in the same places count as one way. {NOTE}"
            f"\n\nIn how many ways are the {NUM[parts]} figures all different?")
    return Question(text=text, figure=pic(key.cells, 130), choices=choices, answer=ai, solution=sol,
                    difficulty=3, check=check, animation=animate_count(key, parts))

"""2021 Q19 (Canada, Grade 5-6) - shade squares until the design has four lines of symmetry.

Original: What is the smallest number of shaded squares that can be added to the diagram to create a design of 6 x 6
with four lines of symmetry?  [6 x 6 grid; shaded: the 2nd and 3rd square of the top row, the 3rd square of row 2]
(A) 1 (B) 9 (C) 12 (D) 13 (E) 21
Answer (given by the parent): E. Each of the three squares needs 8 places (itself and 7 mirror images), 24 squares in
all, and 3 are already shaded: 21.

Core skill: mirror every shaded square in every line (left-right, up-down and both diagonals), and mirror the new
squares again. Then count the new squares only. Traps: forgetting the diagonals (9), counting the squares that were
already shaded (24).

`check` reflects the drawn squares again and again until nothing new comes, and counts the new ones.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
import math

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import numeric_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q19",
    "skill": "Mirror every shaded square in every line of symmetry, mirror the new ones too, and count only the new squares",
    "topics": ["symmetry", "geometry", "counting"],
    "keywords": ["lines of symmetry", "shading squares", "mirror images"],
    "sticker": ("🕸️", "Symmetry spinner"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

GREEN = colors.Color(0.35, 0.68, 0.35)
MIRROR = {"V": lambda r, c, n: (r, n - 1 - c), "H": lambda r, c, n: (n - 1 - r, c),
          "D": lambda r, c, n: (c, r), "E": lambda r, c, n: (n - 1 - c, n - 1 - r)}


def closure(cells, n, lines):
    """All squares that must be shaded: reflect until nothing new comes."""
    done, todo = set(cells), list(cells)
    while todo:
        r, c = todo.pop()
        for k in lines:
            q = MIRROR[k](r, c, n)
            if q not in done:
                done.add(q)
                todo.append(q)
    return done


def symmetric(cells, n, lines):
    return all(MIRROR[k](r, c, n) in cells for r, c in cells for k in lines)


def places(cell, n, lines):
    """The mirror places of one square, itself included: it and its images, then their images in turn."""
    r, c = cell
    m = n - 1
    out = {(r, c)}
    if "V" in lines:
        out |= {(a, m - b) for a, b in out}
    if "H" in lines:
        out |= {(m - a, b) for a, b in out}
    if "D" in lines:
        out |= {(b, a) for a, b in out}
    if lines == "E":
        out |= {(m - b, m - a) for a, b in out}
    return out


def grid(cells, n, lines=""):
    f = Fig(n, n, scale=17 if n > 4 else 21, margin=12)
    for r, c in cells:
        f.rect(c, n - 1 - r, 1, 1, fill=GREEN, width=0.4)
    for k in range(n + 1):
        f.line((k, 0), (k, n), width=0.8)
        f.line((0, k), (n, k), width=0.8)
    e = 0.45
    ends = {"V": ((n / 2, -e), (n / 2, n + e)), "H": ((-e, n / 2), (n + e, n / 2)),
            "D": ((-e, n + e), (n + e, -e)), "E": ((-e, -e), (n + e, n + e))}
    for k in lines:
        f.line(*ends[k], dash=True, width=1.6, color=colors.Color(0.8, 0.1, 0.1))
    return f.drawing()


# ---------------------------------------------------------------- the animation (practice website)
FOLD = {"V": ("the upright line", 90), "H": ("the line across the middle", 0),
        "D": ("the diagonal from the top left", -45), "E": ("the diagonal from the top right", 45)}


def animate(cells, n, lines):
    """Fold the shaded squares over one line after the other, then number the new ones."""
    sc = anim.Scene(n, n, scale=min(46, 270 / n), margin=30)
    mid = n / 2
    box = lambda r, c: [(c, n - 1 - r), (c + 1, n - 1 - r), (c + 1, n - r), (c, n - r)]          # noqa: E731
    sc.actor("grid", [anim.poly(*[box(r, c) for r in range(n) for c in range(n)], width=1)])
    sc.actor("old", [anim.poly(*[box(r, c) for r, c in sorted(cells)], fill="#59ad59", width=1)])
    cur, plan = set(cells), []
    for k in lines:
        new = {MIRROR[k](r, c, n) for r, c in cur} - cur
        plan.append((k, set(cur), new))
        cur |= new
    for k, before, new in plan:
        if new:
            sc.actor(f"new{k}", [anim.poly(*[box(r, c) for r, c in sorted(new)], fill="#ffd27a", width=1)], o=0)
    for k, before, new in plan:         # the copy that folds over, drawn as if the line lay flat, and turned back by r
        a = math.radians(-FOLD[k][1])
        flat = [[((x - mid) * math.cos(a) - (y - mid) * math.sin(a), (x - mid) * math.sin(a) + (y - mid) * math.cos(a))
                 for x, y in box(r, c)] for r, c in sorted(before)]
        sc.actor(f"copy{k}", [anim.poly(*flat, fill="#f0a030", width=1)], x=mid, y=mid, r=-FOLD[k][1], o=0)
        sc.actor(f"line{k}", [anim.poly(anim.bar((-mid * (1 if k in "VH" else 1.35) - 0.4, 0),
                                                 (mid * (1 if k in "VH" else 1.35) + 0.4, 0), 0.08), fill="#cc1a1a", width=0)],
                 x=mid, y=mid, r=-FOLD[k][1], o=0.35)
    sc.step("The green squares are already shaded. " + ("Fold them over the red line." if len(lines) == 1 else
                                                        "Fold them over every red line, one after the other."))
    for k, before, new in plan:
        found = (f"{len(new)} new square{'s' if len(new) > 1 else ''}." if new else
                 "every square lands on one that is already there, nothing new.")
        sc.step(f"Fold everything over {FOLD[k][0]}: {found}",
                [anim.move(f"line{k}", o=1), anim.move(f"copy{k}", o=0.75)], [anim.move(f"copy{k}", sy=-1)],
                [anim.move(f"copy{k}", o=0), anim.move(f"line{k}", o=0.35)] + ([anim.move(f"new{k}", o=1)] if new else []),
                ms=1100)
    fresh = sorted(cur - set(cells))
    sc.actor("count", [anim.text(c + 0.5, n - r - 0.5, i, 15) for i, (r, c) in enumerate(fresh, 1)], o=0)
    sc.step(f"Count only the new squares: {len(fresh)}. The green ones were there before.", [anim.move("count", o=1)])
    return sc.data


def ask(rng, make, n, lines, text, show):
    while True:
        cells = make()
        full = closure(cells, n, lines)
        k, right = len(cells), len(full) - len(cells)
        mist = [(len(full), "count the squares that are already shaded too")]
        if lines == "VHDE":
            mist += [(len(closure(cells, n, "VH")) - k, "forget the two diagonal lines"),
                     (len(closure(cells, n, "V")) - k, "use only one line of symmetry"),
                     (len(closure(cells, n, "DE")) - k, "use only the two diagonal lines"),
                     (len(closure(cells, n, "VH")), "forget the diagonal lines and count the shaded squares too"),
                     (8 * k - k, "count 8 places for every square, but squares on a line have fewer")]
        elif lines == "VH":
            mist += [(len(closure(cells, n, "V")) - k, "mirror only left and right"),
                     (len(closure(cells, n, "H")) - k, "mirror only up and down"),
                     (2 * k, "mirror each square in both lines, but not mirror the new squares again"),
                     (4 * k, "count 4 new squares for every shaded one"),
                     (right + 1, "count one square too many"), (right - 1, "miss one square")]
        else:
            mist += [(k, "add one square for every shaded one, but some already have their mirror image"),
                     (n * n // 2 - k, "shade one half completely"), (right + 1, "count one square too many"),
                     (right - 1, "miss one square"), (2 * k, "double all the shaded squares")]
        mist = [(v, t) for v, t in mist if v > 0 and v != right]
        if len({v for v, _ in mist}) >= 4 and right:
            break
    choices, ai = numeric_choices(right, mist, rng)
    if len(lines) == 1:
        sol = (f"Every shaded square needs a partner on the other side of the line, equally far from it. With all the partners "
               f"there are {len(full)} squares; {k} are already shaded, so {len(full)} − {k} = {right} are added.")
    else:
        sizes = [len(closure([c], n, lines)) for c in sorted(cells)]
        what = "the two lines" if lines == "VH" else "the four lines (left-right, up-down and both diagonals)"
        sol = (f"Mirror every square in {what}, and mirror the new squares too. With its mirror images, each shaded square "
               f"makes {' + '.join(map(str, sizes))}" + (f" = {sum(sizes)}" if len(sizes) > 1 else "")
               + f" squares. {k} {'is' if k == 1 else 'are'} already shaded: {len(full)} − {k} = {right}.")
    true = len(set().union(*(places(c, n, lines) for c in cells)) - set(cells))
    assert symmetric(full, n, lines)
    return Question(text=text, figure=grid(cells, n, lines if show else ""), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, true), animation=animate(cells, n, lines))


def corner(rng, n, k):
    """k squares near the top left with different sets of mirror images (as in the contest)."""
    h = (n + 1) // 2
    while True:
        cells = rng.sample([(r, c) for r in range(h) for c in range(h)], k)
        if len({frozenset(closure([c], n, "VHDE")) for c in cells}) == k:
            return cells


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Every square needs a partner on the other side of the line, just as far away.")
def one_line(rng, harder):
    """One line of symmetry, drawn."""
    line, k = rng.choice("VH") if not harder else rng.choice("VHDE"), rng.randint(5, 7) if not harder else rng.randint(6, 9)
    n = 4 if not harder else 6

    def make():
        while True:
            cells = rng.sample([(r, c) for r in range(n) for c in range(n)], k)
            if 0 < sum(MIRROR[line](r, c, n) in cells for r, c in cells) <= 4:
                return cells
    text = ("The dashed line should be a line of symmetry of the design.\n\nWhat is the smallest number of squares that "
            "must be added to the shaded ones to get this?")
    return ask(rng, make, n, line, text, True)


@variant(difficulty=1, key_idea="Mirror to the other side first, then mirror everything up or down.")
def two_lines(rng, harder):
    """Two lines of symmetry, drawn."""
    n = 4 if not harder else 6
    k = 2 if not harder else 3

    def make():
        while True:
            cells = rng.sample([(r, c) for r in range(n) for c in range(n)], k)
            if len({frozenset(closure([c], n, "VH")) for c in cells}) == k:
                return cells
    text = ("Both dashed lines should be lines of symmetry of the design.\n\nWhat is the smallest number of squares that "
            "must be added to the shaded ones to get this?")
    return ask(rng, make, n, "VH", text, True)


@variant(difficulty=2, key_idea="Mirror left-right and up-down first, and then in the diagonals; count only the new squares.")
def four_lines_small(rng, harder):
    """Four lines of symmetry, drawn, with one or two squares."""
    n = 4 if not harder else 6
    text = ("All four dashed lines should be lines of symmetry of the design.\n\nWhat is the smallest number of squares that "
            "must be added to the shaded ones to get this?")
    return ask(rng, lambda: corner(rng, n, 2), n, "VHDE", text, True)


# ---------------------------------------------------------------- aligned variants
CONTEST = ("What is the smallest number of shaded squares that can be added to the diagram to create a design of "
           "{n} × {n} with four lines of symmetry?")


@variant(difficulty=3, key_idea="A square design has four lines of symmetry: also mirror in the two diagonals, and count only the new squares.")
def contest(rng, harder):
    """The contest question: three squares in a 6 x 6 grid."""
    return ask(rng, lambda: corner(rng, 6, 3), 6, "VHDE", CONTEST.format(n=6), False)


@variant(difficulty=3, key_idea="Mirror each square in all four lines; a square that lies on a line has fewer mirror images.")
def five_by_five(rng, harder):
    """Three squares in a 5 x 5 grid: some can lie on a line of symmetry."""
    return ask(rng, lambda: corner(rng, 5, 3), 5, "VHDE", CONTEST.format(n=5), False)

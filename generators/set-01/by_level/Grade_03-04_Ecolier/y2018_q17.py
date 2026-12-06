"""2018 Q17 (Ecolier, Grade 3-4) - a rectangle made of squares, starting from the smallest ones.

Original: The big rectangle consists of various squares of different sizes. Each of the three
smallest squares has area 1. How big is the area of the big rectangle?
(A) 65  (B) 71  (C) 77  (D) 87  (E) 98.
Figure: three 1x1 squares in a row at the bottom left, a 3x3 square on top of them, a 4x4 square
to their right (3 + 1 = 4), and a 7x7 square on top of everything (3 + 4 = 7).
The rectangle is 7 wide and 1 + 3 + 7 = 11 high: 7 x 11 = 77.  Answer: C (answer key).

Core skill: nothing is measured except the smallest squares. The side of every other square is
found from the squares it lies along (side = the sides next to it added up), one square at a time
from the small ones outwards; only then multiply width by height. Children guess sizes from the
picture, forget the row of small squares when adding a side, or give a perimeter.
"""
from kangaroo import Fig, Question, numeric_choices, value_check, variant

META = {
    "source": "set-01/by_level/Grade_03-04_Ecolier/2018 Q17",
    "skill": "Squares in a rectangle: start at the smallest squares, find each next square's side "
             "from the sides it lies along, then multiply width by height",
    "topics": ["geometry", "area"],
    "keywords": ["rectangle of squares", "square sides", "area"],
    "sticker": ("🔲", "Square stacker"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),
    "version": 1,
}


def build(rng, n, steps):
    """Squares (x, y, side) in units of the smallest side: a row of n unit squares, then `steps`
    times a square laid along a long side of the rectangle so far (so it covers that whole side)."""
    sq = [(i, 0, 1) for i in range(n)]
    x0, y0, w, h = 0, 0, n, 1
    for _ in range(steps):
        if w >= h:                      # lay a w-square above or below
            if rng.random() < 0.5:
                sq.append((x0, y0 + h, w))
            else:
                y0 -= w
                sq.append((x0, y0, w))
            h += w
        else:                           # lay an h-square left or right
            if rng.random() < 0.5:
                sq.append((x0 + w, y0, h))
            else:
                x0 -= h
                sq.append((x0, y0, h))
            w += h
    sq = [(x - x0, y - y0, s) for x, y, s in sq]
    if rng.random() < 0.5:              # sometimes start with a column of small squares
        sq = [(y, x, s) for x, y, s in sq]
        w, h = h, w
    return sq, w, h


def cells(sq):
    """Unit cells covered by the squares; asserts they do not overlap."""
    out = set()
    for x, y, s in sq:
        c = {(x + i, y + j) for i in range(s) for j in range(s)}
        assert not (c & out), "squares overlap"
        out |= c
    return out


def measure(sq):
    """(width, height, area, perimeter) in units, worked out by counting cells, not from the build."""
    c = cells(sq)
    w = max(x for x, _ in c) + 1
    h = max(y for _, y in c) + 1
    assert len(c) == w * h, "squares do not fill the rectangle"
    edges = sum((x + dx, y + dy) not in c for x, y in c for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    return w, h, len(c), edges


def draw(sq, w, h, label=None):
    scale = max(115 / max(w, h), 12)
    f = Fig(w, h, scale=scale)
    for x, y, s in sq:
        f.rect(x, y, s, s)
        if s == 1 and label:
            f.text(x + 0.5, y + 0.5, label, size=min(9, scale * 0.7))
    return f.drawing()


def sides(sq):
    return sorted({s for _, _, s in sq})


def path_text(sq, u=1):
    """'1, 3, 4, 7' - the sides found one after the other."""
    return ", ".join(str(s * u) for s in sides(sq))


def area_mistakes(sq, w, h, n, u=1):
    big = sides(sq)
    return [(2 * (w + h) * u, "work out the perimeter, not the area"),
            ((w + h) * u, "add width and height instead of multiplying them"),
            ((big[-1] * u) ** 2, "give only the area of the biggest square"),
            ((big[-1] ** 2 + big[-2] ** 2) * u * u, "add only the two biggest squares"),
            ((w * h - n) * u * u, "forget the small squares"),
            (w * (h - 1) * u * u if h > w else (w - 1) * h * u * u,
             "forget the small squares when you add up the long side")]


@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Start at the smallest squares: the side of each next square is the sides it lies along added up; then multiply width by height.")
def area_from_ones(rng, harder):
    """The original question: the small squares have area 1, find the area of the rectangle."""
    n = rng.randint(2, 4)
    sq, w, h = build(rng, n, 4 if harder else 3)
    W, H, A, _ = measure(sq)
    text = (f"The big rectangle is made of squares. Each of the {n} smallest squares has area 1.")
    ask = "How big is the area of the big rectangle?"
    sol = (f"Go from the small squares outwards: the sides are {path_text(sq)}. "
           f"The rectangle is {w} by {h}, so its area is {w} × {h} = {w * h}.")
    choices, a = numeric_choices(w * h, area_mistakes(sq, w, h, n), rng, lo=1)
    return Question(text=text, figure=draw(sq, w, h, "1"), after_figure=ask, choices=choices,
                    answer=a, solution=sol, check=value_check(choices, A))


@variant(difficulty=1, rungs=("easier", "aligned"),
         key_idea="Start at the smallest squares: the side of each next square is the sides it lies along added up; then multiply width by height.")
def fewer_squares(rng, harder):
    """Fewer squares to work out (2 instead of 3)."""
    n = rng.randint(2, 4)
    sq, w, h = build(rng, n, 3 if harder else 2)
    W, H, A, _ = measure(sq)
    text = (f"Lena builds a rectangle from square tiles. Each of the {n} smallest tiles has area 1.")
    ask = "What is the area of Lena's rectangle?"
    sol = (f"Start at the small tiles: the sides are {path_text(sq)}. "
           f"The rectangle is {w} by {h}: {w} × {h} = {w * h}.")
    choices, a = numeric_choices(w * h, area_mistakes(sq, w, h, n), rng, lo=1)
    return Question(text=text, figure=draw(sq, w, h, "1"), after_figure=ask, choices=choices,
                    answer=a, solution=sol, check=value_check(choices, A))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Start at the smallest squares and find every side; the perimeter is width + height + width + height.")
def perimeter(rng, harder):
    """Same squares, but the question asks for the perimeter."""
    n = rng.randint(2, 4)
    u = rng.randint(1, 3)
    sq, w, h = build(rng, n, 4 if harder else 3)
    W, H, _, P = measure(sq)
    text = (f"A big rectangle is made of squares. Each of the {n} smallest squares has a side of "
            f"{u} cm.")
    ask = "How long is the perimeter of the big rectangle?"
    ans = 2 * (w + h) * u
    sol = (f"The sides of the squares are {path_text(sq, u)} cm. The rectangle is {w * u} cm by {h * u} cm, "
           f"so the perimeter is {w * u} + {h * u} + {w * u} + {h * u} = {ans} cm.")
    big = sides(sq)
    mistakes = [((w + h) * u, "add only one width and one height"),
                (w * h * u * u, "work out the area, not the perimeter"),
                (4 * big[-1] * u, "give the perimeter of the biggest square"),
                ((2 * min(w, h) + max(w, h)) * u, "count the long side only once"),
                ((2 * max(w, h) + min(w, h)) * u, "count the short side only once"),
                ((2 * (w + h) - 2) * u, "forget the small squares when you add up a side")]
    choices, a = numeric_choices(ans, mistakes, rng, unit="cm", lo=1)
    return Question(text=text, figure=draw(sq, w, h, f"{u}"), after_figure=ask, choices=choices,
                    answer=a, solution=sol, check=value_check(choices, P * u))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Start at the smallest squares: the side of each next square is the sides it lies along added up; then multiply width by height.")
def bigger_small_squares(rng, harder):
    """The small squares are not 1: their side is 2 or 3 cm."""
    n = rng.randint(2, 4)
    u = rng.randint(2, 3)
    sq, w, h = build(rng, n, 4 if harder else 3)
    _, _, A, _ = measure(sq)
    text = (f"A big rectangle is made of squares. Each of the {n} smallest squares has a side of "
            f"{u} cm.")
    ask = "What is the area of the big rectangle in cm²?"
    ans = w * h * u * u
    sol = (f"The sides of the squares are {path_text(sq, u)} cm. The rectangle is {w * u} cm by {h * u} cm: "
           f"{w * u} × {h * u} = {ans} cm².")
    mistakes = area_mistakes(sq, w, h, n, u) + [(w * h, "count every small square side as 1 cm"),
                                                 (w * h * u, "multiply by the small side only once")]
    choices, a = numeric_choices(ans, mistakes, rng, unit="cm²", lo=1)
    return Question(text=text, figure=draw(sq, w, h, f"{u}"), after_figure=ask, choices=choices,
                    answer=a, solution=sol, check=value_check(choices, A * u * u))


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Count every side in small sides first; the biggest square tells you how long one small side is, then multiply width by height.")
def from_the_biggest(rng, harder):
    """Reversed: only the biggest square is measured; find the small side first, then the area."""
    n = rng.randint(2, 4)
    sq, w, h = build(rng, n, 4 if harder else 3)
    _, _, A, _ = measure(sq)
    m = sides(sq)[-1]
    u = rng.randint(2, 3)
    B = m * u
    text = (f"A big rectangle is made of squares. The {n} smallest squares are equal. "
            f"The biggest square has a side of {B} cm.")
    ask = "What is the area of the big rectangle in cm²?"
    ans = w * h * u * u
    sol = (f"Counted in small sides, the squares are {path_text(sq)} long. The biggest is {m} small sides, "
           f"so one small side is {B} ÷ {m} = {u} cm. The rectangle is {w * u} cm by {h * u} cm: "
           f"{w * u} × {h * u} = {ans} cm².")
    mistakes = area_mistakes(sq, w, h, n, u) + [(w * h, "take the small squares as 1 cm long"),
                                                 (w * h * u, "multiply by the small side only once")]
    choices, a = numeric_choices(ans, mistakes, rng, unit="cm²", lo=1)
    # independent check: try every small side until the biggest square comes out at B
    k = next(k for k in range(1, B + 1) if max(s for _, _, s in sq) * k == B)
    return Question(text=text, figure=draw(sq, w, h), after_figure=ask, choices=choices,
                    answer=a, solution=sol, check=value_check(choices, A * k * k))

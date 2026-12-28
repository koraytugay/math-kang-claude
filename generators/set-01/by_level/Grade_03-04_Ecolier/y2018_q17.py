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
from kangaroo import Question, numeric_choices, value_check, variant
from kangaroo.squarerect import animate, area_mistakes, build, draw, measure, path_text, sides

META = {
    "source": "set-01/by_level/Grade_03-04_Ecolier/2018 Q17",
    "skill": "Squares in a rectangle: start at the smallest squares, find each next square's side "
             "from the sides it lies along, then multiply width by height",
    "topics": ["geometry", "area"],
    "keywords": ["rectangle of squares", "square sides", "area"],
    "sticker": ("🔲", "Square stacker"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),
    "version": 3,
}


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
                    animation=animate(sq, w, h, f"The whole rectangle is {w} wide and {h} high. Its area is {w} × {h} = {w * h}."),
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
                    animation=animate(sq, w, h, f"The whole rectangle is {w} wide and {h} high. Its area is {w} × {h} = {w * h}."),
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
    return Question(text=text, figure=draw(sq, w, h, side=f"{u} cm"), after_figure=ask, choices=choices,
                    animation=animate(sq, w, h, f"The rectangle is {w * u} cm wide and {h * u} cm high. Once around it: {w * u} + "
                                      f"{h * u} + {w * u} + {h * u} = {ans} cm.", u, " cm"),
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
    return Question(text=text, figure=draw(sq, w, h, side=f"{u} cm"), after_figure=ask, choices=choices,
                    animation=animate(sq, w, h, f"The rectangle is {w * u} cm wide and {h * u} cm high. Its area is {w * u} × "
                                      f"{h * u} = {ans} cm².", u, " cm"),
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
                    animation=animate(sq, w, h, f"The rectangle is {w} × {u} = {w * u} cm wide and {h} × {u} = {h * u} cm high. Its "
                                      f"area is {w * u} × {h * u} = {ans} cm².",
                                      between=f"The biggest square is as long as {m} small sides, and that is {B} cm. So one small "
                                              f"side is {B} ÷ {m} = {u} cm."),
                    answer=a, solution=sol, check=value_check(choices, A * k * k))

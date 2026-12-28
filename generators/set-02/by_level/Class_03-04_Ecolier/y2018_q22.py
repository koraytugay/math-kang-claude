"""2018 Q22 (IKMC, Class 3-4 Ecolier) - a rectangle made of growing squares, area of the whole.

Original: The large rectangle is made up of a number of squares of various sizes. The 3 small squares each
have an area of 1. What is the area of the large rectangle?
(A) 165  (B) 176  (C) 187  (D) 198  (E) 200.
Figure: three 1x1 squares in a row at the bottom left, a 3x3 square on top of them, a 4x4 square to their
right (3 + 1), a 7x7 square on top of these (3 + 4) and an 11x11 square on the right (7 + 4 = 1 + 3 + 7).
The rectangle is 7 + 11 = 18 wide and 11 high: 18 x 11 = 198.  Answer: D (given by the parent, re-solved).

Core skill: nothing is measured except the smallest squares; every other side is the sides it lies along
added up. One square more than 2018 Q17 of the Austrian contest (same drawing without the 11x11 square), so
the building code is shared (kangaroo/squarerect.py). This generator adds a different angle: working INWARDS
from the big squares (a side is the difference of two others), the length of one square, and small squares
whose area is given but is not 1 (the trap: area 4 means side 2).
"""
from reportlab.lib import colors

from kangaroo import Question, anim, numeric_choices, value_check, variant
from kangaroo.squarerect import animate, area_mistakes, build, draw, measure, path_text, sides

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2018 Q22",
    "skill": "Go from square to square: a side is as long as the sides it lies along together, and what is left "
             "over is found by taking away. Multiply width by height only at the end",
    "topics": ["geometry", "area"],
    "keywords": ["growing squares", "find the sides", "area"],
    "sticker": ("🟥", "Square grower"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "aligned", "harder"),
    "version": 1,
}

FILLS = [colors.Color(1, 0.95, 0.6), colors.Color(0.72, 0.88, 0.68), colors.Color(0.68, 0.83, 0.96),
         colors.Color(0.97, 0.72, 0.68), colors.Color(0.85, 0.85, 0.78), colors.Color(0.85, 0.78, 0.94)]
OUTWARDS = ("Start at the smallest squares and go outwards: each new square is as long as the sides it lies "
            "along together.")


def area_question(rng, n, steps):
    sq, w, h = build(rng, n, steps)
    _, _, area, _ = measure(sq)
    text = (f"The large rectangle is made up of a number of squares of various sizes. The {n} small squares "
            "each have an area of 1.")
    sol = (f"Go from the small squares outwards. Each new square is as long as the sides it lies along: "
           f"{path_text(sq)}. The rectangle is {w} wide and {h} high, so its area is {w} × {h} = {w * h}.")
    choices, a = numeric_choices(w * h, area_mistakes(sq, w, h, n), rng, lo=1)
    return Question(text=text, figure=draw(sq, w, h, "1", fills=FILLS), choices=choices, answer=a, solution=sol,
                    after_figure="What is the area of the large rectangle?",
                    animation=animate(sq, w, h, f"The whole rectangle is {w} wide and {h} high. Its area is "
                                                f"{w} × {h} = {w * h}."),
                    check=value_check(choices, area))


@variant(difficulty=1, rungs=("easier", "aligned"), key_idea=OUTWARDS)
def biggest_side(rng, harder):
    """Only the side of the biggest square: no width x height at the end."""
    n = rng.randint(2, 4)
    u = rng.randint(2, 3) if harder else 1
    sq, w, h = build(rng, n, 4 if harder else 3)
    s = sides(sq)
    big, second = s[-1] * u, s[-2] * u
    small = [n, n]                                      # the sides when the row of small squares is forgotten
    while len(small) < len(s) - 1:
        small.append(small[-1] + small[-2])
    text = (f"A large rectangle is made of squares. The {n} smallest squares each have a side of {u} cm.")
    sol = (f"Go from the small squares outwards. Each new square is as long as the sides it lies along: "
           f"{path_text(sq, u)} cm. So the biggest square has a side of {big} cm.")
    mistakes = [(second, "stop at the second biggest square"), (2 * second, "double the side of the second biggest square"),
                (small[-1] * u, "forget the row of small squares when you add up a side"),
                (big * 4, "go all the way round the biggest square"),
                ((w + h) * u, "add the width and the height of the whole rectangle")]
    choices, a = numeric_choices(big, mistakes, rng, unit="cm", lo=1)
    true = max(t for _, _, t in sq) * u
    return Question(text=text, figure=draw(sq, w, h, side=f"{u} cm", fills=FILLS), choices=choices, answer=a, solution=sol,
                    after_figure="How long is a side of the biggest square?",
                    animation=animate(sq, w, h, f"The biggest square has a side of {big} cm.", u, " cm"),
                    check=value_check(choices, true))


@variant(difficulty=1, rungs=("easier", "easier"), key_idea=OUTWARDS + " Then multiply width by height.")
def two_or_three_squares(rng, harder):
    """The contest question with fewer squares."""
    return area_question(rng, rng.randint(2, 5) if not harder else rng.randint(2, 4), 3 if harder else 2)


@variant(difficulty=2, rungs=("aligned", "harder"), key_idea=OUTWARDS + " Then multiply width by height.")
def contest(rng, harder):
    """The original question: four squares to find, then the area."""
    return area_question(rng, rng.randint(2, 3) if harder else rng.randint(2, 4), 5 if harder else 4)


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="First find the side of a small square: which number times itself gives its area? Then go outwards.")
def small_area_given(rng, harder):
    """The small squares have area 4 or 9: their side is 2 or 3, not 4 or 9."""
    n = rng.randint(2, 3)
    u = rng.randint(2, 3)
    sq, w, h = build(rng, n, 4 if harder else 3)
    _, _, area, _ = measure(sq)
    ans = w * h * u * u
    text = (f"A large rectangle is made of squares. The {n} smallest squares each have an area of {u * u} cm².")
    sol = (f"{u} × {u} = {u * u}, so a small square has a side of {u} cm. Outwards the sides are {path_text(sq, u)} cm. "
           f"The rectangle is {w * u} cm by {h * u} cm: {w * u} × {h * u} = {ans} cm².")
    mistakes = [(w * h, "take the small squares as 1 cm long"),
                (w * h * u, "multiply by the side of a small square only once"),
                (w * h * u ** 4, f"take {u * u} cm as the side of a small square"),
                ((sides(sq)[-1] * u) ** 2, "give only the area of the biggest square"),
                ((w * h - n) * u * u, "forget the small squares"),
                (2 * (w + h) * u, "work out the perimeter, not the area")]
    choices, a = numeric_choices(ans, mistakes, rng, unit="cm²", lo=1)
    return Question(text=text, figure=draw(sq, w, h, fills=FILLS), choices=choices, answer=a, solution=sol,
                    after_figure="What is the area of the large rectangle?",
                    animation=animate(sq, w, h, f"The rectangle is {w * u} cm wide and {h * u} cm high. Its area is "
                                                f"{w * u} × {h * u} = {ans} cm².", u, " cm"),
                    check=value_check(choices, area * u * u))


def animate_inwards(sq, w, h, n, u):
    """The two biggest sides are known; each smaller square is the difference of the two before it."""
    scale = 300 / max(w, h)
    sc = anim.Scene(w, h, scale=scale)
    big = sorted((q for q in sq if q[2] > 1), key=lambda q: -q[2])
    for i, (x, y, s) in enumerate(big + [q for q in sq if q[2] == 1]):
        sc.actor(f"q{i}", [anim.rect(0, 0, s, s, fill="#fff")], x=x, y=y, f="#ffffff")
    for i, (x, y, s) in enumerate(big):
        size = min(20, max(11, s * scale * 0.3))
        sc.actor(f"t{i}", [anim.text(s / 2, s / 2, f"{s * u}{' cm' if s * scale > 60 else ''}", size)], x=x, y=y, o=0)
    tint = ["#d9d9c8", "#f7b9ae", "#b0d4f5", "#b8e0ae", "#d9c4ef", "#f7d9a3"]
    sc.step(f"Two sides are known: {big[0][2] * u} cm and {big[1][2] * u} cm. The numbers show how long a side is.",
            [anim.move(f"q{i}", f=tint[i]) for i in (0, 1)] + [anim.move(["t0", "t1"], o=1)])
    for i in range(2, len(big)):
        a, b, c = (big[j][2] * u for j in (i - 2, i - 1, i))
        sc.step(f"The side of {a} cm is as long as the side of {b} cm and the next square together: {a} − {b} = {c} cm.",
                [anim.move(f"q{i}", f=tint[i]), anim.move(f"t{i}", o=1)])
    sc.step(f"The {n} small squares are together as long as the side of {n * u} cm: {n * u} ÷ {n} = {u} cm each. "
            f"The area of one is {u} × {u} = {u * u} cm².",
            [anim.move([f"q{i}" for i in range(len(big), len(sq))], f="#ffe27a")])
    return sc.data


@variant(difficulty=3, rungs=("aligned", "harder"),
         key_idea="Go inwards: a big side is two smaller sides together, so take the one you know away to get the other. Find the area only at the end.")
def inwards(rng, harder):
    """Reversed: the two biggest squares are known, find a small one by taking away."""
    n = rng.randint(2, 4)
    u = rng.choice([k for k in range(2, 7) if k not in (n, n + 1)])
    sq, w, h = build(rng, n, 5 if harder else 4)
    s = [t * u for t in sides(sq)][::-1]                 # big ones first; the last one is u
    text = (f"A large rectangle is made of squares. The {n} smallest squares are equal. The biggest square has a "
            f"side of {s[0]} cm, the second biggest square has a side of {s[1]} cm.")
    chain = ", ".join(f"{s[i]} − {s[i + 1]} = {s[i + 2]}" for i in range(len(s) - 3))
    sol = (f"Each big side is as long as the next two smaller sides together, so take away: {chain}. "
           f"The {n} small squares together are {s[-2]} cm long, so each one is {s[-2]} ÷ {n} = {u} cm long. Its area is {u} × {u} = {u * u} cm².")
    mistakes = [(u, "give the side of a small square, not its area"),
                (4 * u, "go round a small square instead of working out its area"),
                (2 * u, f"work out {u} + {u} instead of {u} × {u}"),
                (n * u * u, f"give the area of all {n} small squares together"),
                (s[-2], f"forget to share the last side among the {n} small squares"),
                (s[-2] ** 2, "give the area of the next bigger square")]
    choices, a = numeric_choices(u * u, mistakes, rng, unit="cm²", lo=1)
    unit = min(t for _, _, t in sq)
    k = next(k for k in range(1, s[0] + 1)               # try every length of a small side
             if sorted((t * k for _, _, t in sq), reverse=True)[:2] == s[:2])
    return Question(text=text, figure=draw(sq, w, h, fills=FILLS), choices=choices, answer=a, solution=sol,
                    after_figure="What is the area of one of the smallest squares?",
                    animation=animate_inwards(sq, w, h, n, u), check=value_check(choices, (unit * k) ** 2))

"""2021 Q11 (Canada, Grade 5-6) - a pyramid of ten balls seen from three sides.

Original: A triangular pyramid is built with ten identical balls, as shown. Each ball has one of the letters A, B,
C, D and E on it. There are two balls marked with each letter. The picture shows three side views of the pyramid.
[Views, top to bottom: A / B C / D ? E,  A / E B / D B D,  A / C E / E C D]
What is the letter on the ball with the question mark?   (A) A (B) B (C) C (D) D (E) E
Answer (given by the parent): A. The ten balls are A (top), B, C, E (middle), D, E, D (corners), ?, B, C (middle of
the bottom edges). B, C, D and E are there twice, so ? is the second A.

Core skill: a ball on an edge of the pyramid is seen in two pictures (the top ball in all three), but it is only one
ball. Match the edges of the pictures, count every ball once, and see which letter is missing.
Traps: counting the same ball twice (three A's are seen, but it is one ball), not seeing that the pictures belong
together at the edges.

`check` rebuilds the ten balls from the three pictures: it tries both ways to put the pictures around the pyramid
and keeps those where the shared edges agree.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
import math
from collections import Counter

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices, numeric_choices, value_check
from kangaroo.figures import row

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q11",
    "skill": "A ball on an edge is seen in two pictures, but it is one ball: match the edges and count every ball once",
    "topics": ["spatial", "logic", "counting"],
    "keywords": ["letter pyramid", "side views", "same ball seen twice"],
    "sticker": ("🛕", "Pyramid turner"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

GREY = colors.Color(0.84, 0.84, 0.84)
# balls: 0 top; 1 2 3 middle layer; 4 5 6 corners; 7 8 9 middle of the bottom edges
# a view: (top, middle left, middle right, corner left, edge, corner right)
VIEWS = [(0, 1, 2, 4, 7, 5), (0, 2, 3, 5, 8, 6), (0, 3, 1, 6, 9, 4)]
SPOTS = [(2, 2), (1, 1), (3, 1), (0, 0), (2, 0), (4, 0)]


def view(marks, number=None):
    low = 1.1 if number else 0
    f = Fig(6, 5.2 + low, scale=11, margin=3)
    for (x, y), m in zip(SPOTS, marks):
        f.circle(1 + x, low + 1 + y * 1.6, 0.98, fill=colors.white if m == "?" else GREY, width=0.8)
        f.text(1 + x, low + 1 + y * 1.6, m, size=11)
    if number:
        f.text(3, 0.3, f"picture {number}", size=9)
    return f.drawing()


def pyramid():
    f = Fig(6.4, 6, scale=9.5, margin=3)
    r3 = 3 ** 0.5
    balls = [(2 * i + j, r3 * j, 0) for j in range(3) for i in range(3 - j)]
    balls += [(1 + 2 * i + j, r3 / 3 + r3 * j, 1) for j in range(2) for i in range(2 - j)] + [(2, 2 * r3 / 3, 2)]
    # turned a little and seen from a little above, so that you look at an edge and not flat at one side
    turn, tilt = math.radians(38), math.radians(24)
    seen = []
    for x, y, z in balls:
        x, y, z = x - 2, y - 2 * r3 / 3, z * 1.633
        u, v = x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)
        seen.append((v * math.cos(tilt) - z * math.sin(tilt), u, z * math.cos(tilt) + v * math.sin(tilt)))
    for _, u, h in sorted(seen, reverse=True):           # far balls first
        f.circle(3.2 + u, 1.95 + h, 0.98, fill=GREY, width=0.8)
    return f.drawing()


def shown(marks, order=(0, 1, 2), numbered=False):
    """The pyramid and its three side views; marks = what is written on balls 0..9."""
    vs = [[marks[b] for b in VIEWS[k]] for k in order]
    return vs, row([pyramid()] + [view(v, i + 1 if numbered else None) for i, v in enumerate(vs)], 6)


def rebuild(vs):
    """All ways to read the ten balls from the pictures: lists of ten marks."""
    out = []
    for order in ((0, 1, 2), (0, 2, 1)):
        a = [vs[k] for k in order]
        if len({v[0] for v in a}) == 1 and all(a[i][2] == a[(i + 1) % 3][1] and a[i][5] == a[(i + 1) % 3][3]
                                               for i in range(3)):
            out.append([a[0][0]] + [v[1] for v in a] + [v[3] for v in a] + [v[4] for v in a])
    return out


TURN = ("The pyramid is turned to its next side each time: the right edge of picture 1 is the left edge of picture 2, "
        "the right edge of picture 2 is the left edge of picture 3, and the right edge of picture 3 is the left edge "
        "of picture 1.")


# ---------------------------------------------------------------- the animation (practice website)
EDGE = {1: "#ffc98a", 4: "#ffc98a", 2: "#b9d7fa", 5: "#b9d7fa", 3: "#bfe5b5", 6: "#bfe5b5", 0: "#ffe98a"}    # one colour per edge


class Sides:
    """The three side pictures; every ball knows where else it can be seen."""

    def __init__(self, marks, order, ask=None):
        """ask: (picture, ball) that shows a question mark there only."""
        self.sc = sc = anim.Scene(19, 5.2, scale=440 / 19, margin=8)
        self.see = {}
        for place, k in enumerate(order):
            for (x, y), b in zip(SPOTS, VIEWS[k]):
                sc.actor(f"b{place}_{b}", [anim.poly(anim.disc(0, 0, 0.97), width=1.3), anim.text(0, 0, "?" if (place, b) == ask else marks[b], 17)], x=6.5 * place + 1 + x, y=1 + 1.6 * y)
                self.see.setdefault(b, []).append(f"b{place}_{b}")

    def paint(self, balls, colour=None):
        return [anim.move(self.see[b], f=colour or EDGE.get(b, "#ffffff")) for b in balls]

    def once(self):
        """Look at every ball only once: the doubles fade."""
        self.sc.step("The top ball is in all three pictures (yellow). It is one ball!", self.paint([0]))
        self.sc.step("Two pictures always share an edge: the balls of the same colour are the same balls, seen from two sides.", *[self.paint([m, m + 3]) for m in (1, 2, 3)])
        self.sc.step("So count every ball only once. The pale ones are the doubles. Ten balls are left.", [anim.move([a for v in self.see.values() for a in v[1:]], o=0.18)])

    def solve(self, ball, mark):
        """Write the answer on the ball with the question mark."""
        a = self.see[ball][0]
        at = next(x for x in self.sc.data["actors"] if x["id"] == a)["at"]
        self.sc.actor("answer", [anim.poly(anim.disc(0, 0, 0.97), fill="#8fd694", width=1.3), anim.text(0, 0, mark, 19)], o=0)
        self.sc.data["actors"][-1]["at"].update(x=at["x"], y=at["y"])
        return [anim.move("answer", o=1)]


def animate_same_ball(marks, k, ball, other, side, back):
    s = Sides(marks, (0, 1, 2), ask=(k, ball))
    s.see[ball].sort(key=lambda a: a != f"b{k}_{ball}")
    s.sc.step(f"The ball with the question mark is on the {side} edge of picture {k + 1}.", [anim.move([a for a in s.see[b] if a.startswith(f"b{k}_")], f=EDGE[ball]) for b in {ball, (ball - 1) % 3 + 1, (ball - 1) % 3 + 4}])
    s.sc.step(f"That edge is also the {back} edge of picture {other + 1}: the same balls, seen from the other side.", s.paint({ball, (ball - 1) % 3 + 1, (ball - 1) % 3 + 4}))
    s.sc.step(f"Look in the same row there: the letter is {marks[ball]}.", s.solve(ball, marks[ball]))
    s.sc.ending(f"{marks} {ball}")
    return s.sc.data


def animate_count_letter(marks):
    s = Sides(marks, (0, 1, 2))
    s.once()
    a = [b for b in range(10) if marks[b] == "A"]
    s.sc.step(f"Now count the balls with an A (red): {len(a)}.", *[s.paint([b], "#f0776a") for b in a])
    return s.sc.data


def animate_missing_letter(marks, order, hide, right):
    s = Sides(marks, order)
    s.once()
    pairs = [c for c in "ABCDE" if c != right]
    s.sc.step(f"Every letter must be there twice. {', '.join(pairs[:-1])} and {pairs[-1]} already are (grey).", *[s.paint([b for b in range(10) if marks[b] == c], "#c4c4c4") for c in pairs])
    s.sc.step(f"Only {right} is there just once. So the ball with the question mark has the second {right}.", s.solve(hide, right))
    return s.sc.data


def animate_missing_number(marks, order, hide, right, total):
    s = Sides(marks, order)
    s.once()
    rest = [int(m) for i, m in enumerate(marks) if i != hide]
    s.sc.step(f"Add the nine numbers you know: {' + '.join(map(str, rest))} = {sum(rest)}.", s.paint([b for b in range(10) if b != hide], "#c4c4c4"))
    s.sc.step(f"All ten together make {total}: {total} - {sum(rest)} = {right}.", s.solve(hide, right))
    return s.sc.data


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Find the same ball in the next picture: a right edge there is a left edge here.")
def same_ball(rng, harder):
    """The ball with the question mark is on an edge, so another picture shows its letter."""
    letters = list("ABCDE")
    while True:
        marks = [rng.choice(letters) for _ in range(10)]
        k, spot = rng.randrange(3), rng.choice([1, 2, 3, 5])
        ball = VIEWS[k][spot]
        other = next(j for j in range(3) if j != k and ball in VIEWS[j])
        twin = {1: 2, 2: 1, 3: 5, 5: 3}[spot]
        right, same_side = marks[ball], marks[VIEWS[other][spot]]
        if right != same_side:
            break
    vs = [[marks[b] for b in v] for v in VIEWS]
    vs[k][spot] = "?"
    fig = row([pyramid()] + [view(v, i + 1) for i, v in enumerate(vs)], 6)
    ai = letters.index(right)
    side, back = ("left", "right") if spot in (1, 3) else ("right", "left")
    lab = {i: (f"look at the {side} edge of picture {other + 1}, not at its {back} edge" if c == same_side
               else "look at a different ball of the pyramid") for i, c in enumerate(letters) if i != ai}
    text = ("A pyramid is built with ten balls, as shown. Each ball has a letter on it. The three pictures show the "
            f"three sides of the pyramid. {TURN}\n\nWhat is the letter on the ball with the question mark?")
    sol = (f"The ball is on the {side} edge of picture {k + 1}. That is the same edge as the {back} edge of picture "
           f"{other + 1}. In the same row there you see the letter {right}.")
    scene = animate_same_ball(marks, k, ball, other, side, back)
    return Question(animation=scene, text=text, figure=fig, choices=Choices(letters, lab), answer=ai, solution=sol,
                    check=lambda i: letters[i] == vs[other][twin])


@variant(difficulty=1, key_idea="The top ball is in all three pictures and an edge ball in two: count each of them only once.")
def count_letter(rng, harder):
    """How many balls have the letter A?"""
    while True:
        marks = [rng.choice("AABC" if harder else "ABC") for _ in range(10)]
        n = marks.count("A")
        vs, fig = shown(marks, numbered=True)
        naive = sum(v.count("A") for v in vs)
        mist = [(naive, "count every A in the pictures, also when it is the same ball"),
                (naive - 1, "count a ball that is in two pictures twice"),
                (naive - 2, "count two of the balls more than once"),
                (vs[0].count("A"), "count only the first picture"),
                (n - 1, "miss one ball"), (n + 1, "count one ball twice")]
        if marks[0] == "A" and 2 <= n <= 6 and len({v for v, _ in mist if v > 0} - {n}) >= 4:
            break
    choices, ai = numeric_choices(n, [(v, t) for v, t in mist if v > 0], rng)
    text = ("A pyramid is built with ten balls, as shown. Each ball has a letter on it. The three pictures show the "
            f"three sides of the pyramid. {TURN}\n\nHow many <b>balls</b> have the letter A?")
    t, m, c, e = 1, marks[1:4].count("A"), marks[4:7].count("A"), marks[7:].count("A")
    sol = (f"Count each ball once. With an A: the top ball {t}, middle row {m}, corners at the bottom {c}, bottom row "
           f"between the corners {e}. Together {n}. (In the pictures you see {naive}, because some balls are in two "
           "or three pictures.)")
    scene = animate_count_letter(marks)
    return Question(animation=scene, text=text, figure=fig, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, rebuild(vs)[0].count("A")))


def two_each(rng, order, numbered):
    marks = list("AABBCCDDEE")
    rng.shuffle(marks)
    hide = rng.choice([7, 8, 9])
    right = marks[hide]
    marks[hide] = "?"
    vs, fig = shown(marks, order, numbered)
    letters = list("ABCDE")
    ai = letters.index(right)
    lab = {i: f"miss that two different balls already have the letter {c}" for i, c in enumerate(letters) if i != ai}

    def check(i):
        ways = rebuild(vs)
        return bool(ways) and all(Counter(letters[i] if m == "?" else m for m in w) == Counter("AABBCCDDEE")
                                  for w in ways)

    one = {0: "the top ball", 1: "a ball in the middle row", 2: "a ball in the middle row", 3: "a ball in the middle row",
           4: "a corner ball", 5: "a corner ball", 6: "a corner ball"}
    sol = (f"Count each ball once: top {marks[0]}; middle row {', '.join(marks[1:4])}; corners {', '.join(marks[4:7])}; "
           f"between the corners {', '.join(m for m in marks[7:] if m != '?')}. Only {right} is there just once "
           f"({one.get(marks.index(right), 'a ball between two corners')}), so the ball with the question mark has "
           f"the second {right}.")
    return fig, Choices(letters, lab), ai, sol, check, animate_missing_letter(marks, order, hide, right)


@variant(difficulty=2, key_idea="Write down each of the ten balls once; the letter you have only once is the missing one.")
def with_help(rng, harder):
    """The contest question, but the text says which edges belong together."""
    fig, choices, ai, sol, check, film = two_each(rng, (0, 1, 2), True)
    text = ("A pyramid is built with ten balls, as shown. Each ball has one of the letters A, B, C, D and E on it. There "
            f"are two balls with each letter. The three pictures show the three sides of the pyramid. {TURN}\n\nWhat is "
            "the letter on the ball with the question mark?")
    scene = film
    return Question(animation=scene, text=text, figure=fig, choices=choices, answer=ai, solution=sol, check=check)


# ---------------------------------------------------------------- aligned variants
def any_order(rng):
    order = [0, 1, 2]
    rng.shuffle(order)
    return order


@variant(difficulty=3, key_idea="Balls on the edges are in two pictures: match the edges and count every ball only once.")
def contest(rng, harder):
    """The contest question."""
    fig, choices, ai, sol, check, film = two_each(rng, any_order(rng), False)
    text = ("A triangular pyramid is built with ten identical balls, as shown. Each ball has one of the letters A, B, C, D "
            "and E on it. There are two balls marked with each letter. The picture shows three side views of the "
            "pyramid.\n\nWhat is the letter on the ball with the question mark?")
    scene = film
    return Question(animation=scene, text=text, figure=fig, choices=choices, answer=ai, solution=sol, check=check)


@variant(difficulty=3, key_idea="Add the numbers of the nine other balls, each ball only once, and compare with the total.")
def number_balls(rng, harder):
    """Numbers instead of letters: the sum of the ten balls is given."""
    while True:
        marks = [rng.randint(1, 6) for _ in range(10)]
        hide = rng.choice([7, 8, 9])
        right, total = marks[hide], sum(marks)
        mist = [(right + marks[0], "forget to add the top ball"), (right - marks[0], "count the top ball twice"),
                (right + marks[4], "forget one of the corner balls"), (right - marks[4], "count a corner ball twice"),
                (right - marks[1], "count a ball of the middle row twice"),
                (right + marks[2], "forget one ball of the middle row")]
        if len({v for v, _ in mist if v > 0} - {right}) >= 4 and right > 1:
            break
    shown_marks = [str(m) for m in marks]
    shown_marks[hide] = "?"
    shuffled = any_order(rng)
    vs, fig = shown(shown_marks, shuffled)
    choices, ai = numeric_choices(right, [(v, t) for v, t in mist if v > 0], rng, lo=1)
    text = ("A triangular pyramid is built with ten identical balls, as shown. Each ball has a number on it. The sum of "
            f"the numbers on the ten balls is {total}. The picture shows three side views of the pyramid.\n\nWhat is the "
            "number on the ball with the question mark?")
    rest = [m for i, m in enumerate(marks) if i != hide]
    sol = (f"Count each ball once: top {marks[0]}; middle row {' + '.join(map(str, marks[1:4]))}; corners "
           f"{' + '.join(map(str, marks[4:7]))}; between the corners {' + '.join(m for m in shown_marks[7:] if m != '?')}. "
           f"Together {sum(rest)}, so the last ball has {total} − {sum(rest)} = {right}.")

    def check(i):
        ways = rebuild(vs)
        return bool(ways) and all(sum(int(choices[i]) if m == "?" else int(m) for m in w) == total for w in ways)

    scene = animate_missing_number(shown_marks, shuffled, hide, right, total)
    return Question(animation=scene, text=text, figure=fig, choices=choices, answer=ai, solution=sol, check=check)

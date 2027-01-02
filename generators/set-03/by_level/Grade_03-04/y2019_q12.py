"""2019 Q12 (Canada, Grade 3-4) - woven strips seen from the back.

Original: Six strips are woven into a pattern as shown: [3 blue strips from top to bottom, 3 yellow strips across].
What does the pattern look like from the back?   (5 pictures)      Answer key: C.

Core skill: from the back two things change at the same time. Left and right change places, and at every crossing the
strip that was on top is now underneath. Traps: changing only one of the two, or picking the front again.

A weave is a grid of crossings: True where the strip that runs from top to bottom is on top.
Answer checks lay every strip at its own height, look at the cloth from the other side and compare crossing by crossing.
"""
from reportlab.graphics.shapes import Rect
from reportlab.lib import colors

from kangaroo import Fig, Question, anim, numeric_choices, value_check, variant
from kangaroo.choices import Choices

META = {
    "source": "set-03/by_level/Grade_03-04/2019 Q12",
    "skill": "From the back two things change: left and right change places, and the strip that was on top at a crossing is "
             "now underneath",
    "topics": ["spatial", "geometry", "visual"],
    "keywords": ["woven strips", "seen from the back", "over and under"],
    "sticker": ("🧶", "Weaving wizard"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "harder", "harder"),
    "version": 1,
}

NAMES = ["Anna", "Ben", "Lina", "Omar", "Ella", "Max", "Zoe", "Tom"]
BLUE, YELLOW, WHITE = "#6fb1e4", "#ffe27a", "#ffffff"
MANY = {"red": "#e5766d", "green": "#7fbf6c", "blue": "#6fb1e4", "purple": "#b58ad6", "orange": "#f2a654"}
BACK = "From the back, left and right change places, and at every crossing the other strip is on top."
HALF = 0.33                                             # half the width of a strip (a crossing is 1 wide)


# ------------------------------------------------------------------ weaves
def mirror(w):
    return tuple(row[::-1] for row in w)


def swap(w):
    return tuple(tuple(not v for v in row) for row in w)


def back(w):
    return swap(mirror(w))


def upside_down(w):
    """The same side, the cloth turned half round."""
    return mirror(w)[::-1]


def one_changed(rng, w, avoid):
    """w with one crossing the other way round."""
    spots = [(r, c) for r in range(len(w)) for c in range(len(w[0]))]
    rng.shuffle(spots)
    for r, c in spots:
        x = tuple(tuple(v != ((i, j) == (r, c)) for j, v in enumerate(row)) for i, row in enumerate(w))
        if x not in avoid:
            return x
    raise RuntimeError("no other weave")


def new_weave(rng, rows, cols):
    """A random weave whose front, back, mirror image and swapped picture all look different,
    also when one of them is turned upside down."""
    for _ in range(3000):
        w = tuple(tuple(rng.random() < 0.5 for _ in range(cols)) for _ in range(rows))
        flat = [v for row in w for v in row]
        looks = {w, mirror(w), swap(w), back(w)}
        turned = {upside_down(x) for x in looks}
        if len(looks) == 4 and 0.2 <= sum(flat) / len(flat) <= 0.8 and (rows == 1 or not looks & turned) \
                and (rows == 1 or len(set(w)) > 1):
            return w
    raise RuntimeError("no weave found")


def seen_from_back(w, order=None):
    """Answer checks: every crossing has a strip at height 1 and one at height 0. Stand behind the cloth: the nearest
    strip is the lowest one, and the first column you meet on the left is the last one."""
    rows, cols = len(w), len(w[0])
    height = {(r, c, s): (1 if w[r][c] == (s == "down") else 0) for r in range(rows) for c in range(cols) for s in ("down", "across")}
    look = tuple(tuple(min(("down", "across"), key=lambda s: height[r, cols - 1 - k, s]) == "down" for k in range(cols)) for r in range(rows))
    return (tuple(order[cols - 1 - k] for k in range(cols)), look) if order else look


# ------------------------------------------------------------------ drawing
def parts(w, down=None, across=YELLOW):
    """The picture as ("fill", x, y, w, h, colour) and ("edge", a, b); y up, every crossing is 1 x 1."""
    rows, cols = len(w), len(w[0])
    down = down or [BLUE] * cols
    out = []

    def strip(x0, y0, x1, y1, colour, closed=True):
        """closed: with its short ends, else only the two long edges (a piece of a strip that runs across)."""
        out.append(("fill", x0, y0, x1 - x0, y1 - y0, colour))
        ends = [((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))] if closed else []
        out.extend(("edge", *e) for e in [((x0, y0), (x1, y0)), ((x0, y1), (x1, y1))] + ends)
    for r in range(rows):
        y = rows - 1 - r + 0.5
        strip(-0.2, y - HALF, cols + 0.2, y + HALF, across)
    for c in range(cols):
        strip(c + 0.5 - HALF, -0.2, c + 0.5 + HALF, rows + 0.2, down[c])
    for r in range(rows):
        for c in range(cols):
            if not w[r][c]:
                y = rows - 1 - r + 0.5
                strip(c + 0.03, y - HALF, c + 0.97, y + HALF, across, False)
    return out


def draw(w, down=None, across=YELLOW, scale=19):
    rows, cols = len(w), len(w[0])
    f = Fig(cols + 0.4, rows + 0.4, scale=scale, margin=3)
    for p in parts(w, down, across):
        if p[0] == "fill":
            x, y = f.p(p[1] + 0.2, p[2] + 0.2)
            f.d.add(Rect(x, y, p[3] * f.scale, p[4] * f.scale, fillColor=colors.HexColor(p[5]), strokeColor=None))
        else:
            f.line((p[1][0] + 0.2, p[1][1] + 0.2), (p[2][0] + 0.2, p[2][1] + 0.2), width=0.9)
    return f.drawing()


def shapes(w, down=None, across=YELLOW):
    """The picture for an actor whose origin is the middle of the cloth."""
    mx, my = len(w[0]) / 2, len(w) / 2
    out = []
    for p in parts(w, down, across):
        if p[0] == "fill":
            out.append(anim.rect(p[1] - mx, p[2] - my, p[3], p[4], fill=p[5], width=0))
        else:
            out.append(anim.poly(anim.bar((p[1][0] - mx, p[1][1] - my), (p[2][0] - mx, p[2][1] - my), 0.045), fill="#222", width=0))
    return out


def animate(w, say_end, down=None, across=YELLOW):
    """The cloth is turned over like a page, next to a copy of the front."""
    rows, cols = len(w), len(w[0])
    gap = 1.2
    sc = anim.Scene(2 * cols + gap + 1, rows + 1, scale=min(62, 440 / (2 * cols + gap + 1), 260 / (rows + 1)), margin=10)
    left, right, mid = cols / 2 + 0.5, cols * 1.5 + gap + 0.5, rows / 2 + 0.5
    sc.actor("front", shapes(w, down, across), x=left, y=mid)
    sc.actor("copy", shapes(w, down, across), x=left, y=mid, o=0)
    b = back(w)
    sc.actor("back", shapes(b, down[::-1] if down else None, across), x=right, y=mid, sx=0.02, o=0)
    sc.step("This is one side of the woven cloth.")
    sc.step("Turn a copy over like the page of a book: what was on the left comes to the right.",
            [anim.move("copy", o=1)], [anim.move("copy", x=right)], [anim.move("copy", sx=0.02)],
            [anim.move("copy", o=0), anim.move("back", o=1)], [anim.move("back", sx=1)], ms=600)
    sc.step("Look at one crossing: the strip that was on top is now underneath, so the other strip is on top.")
    sc.step(say_end)
    sc.ending(f"{b} {down}")
    return sc.data


# ------------------------------------------------------------------ questions
def picture_question(rng, good, wrong, show, **kw):
    """good: the right content, wrong: [(content, mistake)]; show(content) -> drawing."""
    opts = [(good, None)] + wrong
    rng.shuffle(opts)
    ai = next(i for i, (_, m) in enumerate(opts) if m is None)
    content = [c for c, _ in opts]
    return content, Question(choices=Choices([f"picture {x}" for x in "ABCDE"], {i: m for i, (_, m) in enumerate(opts) if m}),
                             answer=ai, choice_figures=[show(c) for c in content], **kw)


FRONT_AGAIN = "choose the side you already see"
ONLY_MIRROR = "change left and right, but forget that the other strip is on top now"
ONLY_SWAP = "change over and under, but forget that left and right change places"
ONE_OFF = "overlook one crossing"


def from_the_back(rng, rows, cols, text, ask, sol, say_end):
    w = new_weave(rng, rows, cols)
    b = back(w)
    avoid = {w, b, mirror(w), swap(w), upside_down(b)}
    wrong = [(w, FRONT_AGAIN), (mirror(w), ONLY_MIRROR), (swap(w), ONLY_SWAP), (one_changed(rng, b, avoid), ONE_OFF)]
    content, q = picture_question(rng, b, wrong, lambda c: draw(c, scale=min(17, 68 / (cols + 0.4))), text=text, figure=draw(w, scale=23),
                                  after_figure=ask, solution=sol, animation=animate(w, say_end))
    truth = seen_from_back(w)
    q.check = lambda i: content[i] == truth
    return q


EXPLAIN = ("Two things change. Left and right change places, so read every row backwards. And at every crossing the strip that "
           "was on top is underneath now, so blue and yellow change places there.")


@variant(difficulty=1, rungs=("easier", "easier"), key_idea=BACK)
def one_strip(rng, harder):
    """Easier: only one yellow strip across the blue ones."""
    name, n = rng.choice(NAMES), 6 if harder else 5
    return from_the_back(rng, 1, n, f"{name} weaves one yellow strip over and under {n} blue strips, as shown.",
                         "What does it look like from the back?",
                         "From the back you read the row backwards, and where blue was on top, yellow is on top now (and the other way round).",
                         "This is what the strips look like from the back.")


@variant(difficulty=2, rungs=("aligned", "harder"), key_idea=BACK)
def the_back(rng, harder):
    """The contest question: 3 x 3 strips (harder: 4 x 4)."""
    name, n = rng.choice(NAMES), 4 if harder else 3
    return from_the_back(rng, n, n, f"{name} has woven {n} blue and {n} yellow strips into a pattern, as shown.",
                         "What does the pattern look like from the back?", EXPLAIN, "This is what the pattern looks like from the back.")


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Going from the back to the front is the same as from the front to the back: left and right change places, and so do over and under.")
def find_the_front(rng, harder):
    """Turned round: the back is shown, which picture is the front?"""
    name, n = rng.choice(NAMES), 4 if harder else 3
    return from_the_back(rng, n, n, f"{name} has woven a small mat. The picture shows the <b>back</b> of the mat.",
                         "What does the front of the mat look like?", EXPLAIN.replace("underneath now", "underneath on the other side"),
                         "This is what the other side looks like.")


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="First write down the order of the coloured strips from the back, then check at each crossing which strip is on top.")
def coloured_strips(rng, harder):
    """Every strip that runs down has its own colour: the order of the colours turns round too."""
    name, cols, rows = rng.choice(NAMES), 4 if harder else 3, 3 if harder else 2
    w = new_weave(rng, rows, cols)
    order = tuple(rng.sample(sorted(MANY), cols))
    b = back(w)
    wrong = [((order, w), FRONT_AGAIN), ((order[::-1], mirror(w)), ONLY_MIRROR), ((order, swap(w)), ONLY_SWAP),
             ((order[::-1], swap(w)), "turn the order of the colours round, but not the crossings in the white strips")]
    show = lambda c: draw(c[1], [MANY[x] for x in c[0]], WHITE, scale=15)                                    # noqa: E731
    content, q = picture_question(
        rng, (order[::-1], b), wrong, show,
        text=f"{name} weaves {rows} white strips through {cols} coloured strips, as shown.", figure=draw(w, [MANY[x] for x in order], WHITE, scale=23),
        after_figure="What does it look like from the back?",
        solution=f"From the back the colours come in the order {', '.join(order[::-1])}. At every crossing the strip that was on top is "
                 "underneath now: where you saw a colour in front, you see white.",
        animation=animate(w, "The colours come in the opposite order, and white and colour have changed places at every crossing.",
                          [MANY[x] for x in order], WHITE))
    truth = seen_from_back(w, order)
    q.check = lambda i: content[i] == truth
    return q


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="At every crossing, the strip you see on top in front is hidden at the back, and the other one shows.")
def how_many_on_top(rng, harder):
    """Easier: no picture to choose, only count the crossings where one colour is on top at the back."""
    rows, cols = rng.choice([(4, 4), (4, 5)] if harder else [(3, 3), (3, 4)])
    for _ in range(200):
        w = new_weave(rng, rows, cols)
        blue = sum(map(sum, w))
        yellow = rows * cols - blue
        if blue != yellow:
            break
    colour = rng.choice(["blue", "yellow"])
    ans, front = (yellow, blue) if colour == "blue" else (blue, yellow)
    name = rng.choice(NAMES)
    mistakes = [(front, "count the crossings on the front"), (rows * cols, "count all the crossings"), (rows + cols, "count the strips"),
                (abs(blue - yellow), "take one colour away from the other"), (cols if colour == "blue" else rows, f"count the {colour} strips")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    text = f"{name} has woven {cols} blue and {rows} yellow strips, as shown. Then {name} turns the cloth over and looks at the back."
    other = "yellow" if colour == "blue" else "blue"
    sol = (f"At the back, {colour} is on top wherever {other} is on top in front. In the picture {other} is on top at {ans} of the "
           f"{rows * cols} crossings.")
    behind = seen_from_back(w)
    return Question(text=text, figure=draw(w, scale=21), after_figure=f"At how many crossings is the {colour} strip on top at the back?",
                    choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, sum(v == (colour == "blue") for row in behind for v in row)))


@variant(difficulty=3,
         key_idea="Imagine the cloth from the back and upside down, and compare each picture with it crossing by crossing.")
def another_cloth(rng, harder):
    """Twist: the cloth may be turned over and turned upside down; one picture shows another cloth."""
    name, n = rng.choice(NAMES), 4 if harder else 3
    for _ in range(500):
        w = new_weave(rng, n, n)
        same = [w, back(w), upside_down(w), upside_down(back(w))]
        if len(set(same)) == 4:
            break
    other = one_changed(rng, rng.choice(same[1:]), set(same))
    wrong = [(same[0], "overlook that this is exactly the same picture"), (same[1], "forget that you can look at the cloth from the back"),
             (same[2], "forget that the cloth can be turned upside down"), (same[3], "forget that the cloth can be turned over and upside down")]
    content, q = picture_question(
        rng, other, wrong, lambda c: draw(c, scale=15 if n > 3 else 17),
        text=f"{name} has woven this cloth. Then {name} takes photos of it: from the front, from the back, and with the cloth turned upside down. "
             "One of these pictures shows <b>another</b> cloth.",
        figure=draw(w, scale=23), after_figure="Which picture does <b>not</b> show this cloth?",
        solution="One picture is the front as shown and one is the back (rows read backwards, blue and yellow changed at the crossings). "
                 "Turning those two upside down gives two more. The picture that is left differs from the cloth at one crossing.")
    seen = [w, seen_from_back(w)]
    seen += [tuple(tuple(x[n - 1 - r][n - 1 - c] for c in range(n)) for r in range(n)) for x in seen]
    q.check = lambda i: content[i] not in seen
    return q

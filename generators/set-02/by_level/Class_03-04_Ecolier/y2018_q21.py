"""2018 Q21 (IKMC, Class 3-4 Ecolier) - a glass tile is flipped over its edges, again and again.

Original: The colourful glass tile is flipped. One of the flips is shown. What does the glass tile look like at
the far right? Figure: a hexagon with an animal in each of its 6 triangles; it is flipped over the thick edge to the
upper right (this result is shown), then to the lower right, then to the upper right again (both empty).
Answer: B (given by the parent, re-solved): the three flips together turn the tile upside down like a mirror lying
flat: the squirrel goes from the top to the bottom, the butterfly and the ant change places, ladybird and cat too.

Core skill: a flip over an edge is a mirror image in that edge: what is at the edge stays at the edge, what is far
from it goes far on the other side. Children slide the tile, or turn it, or lose track after the first flip.

The tile: N triangles (6 in the hexagon, 4 in the square), number i lies towards edge i. A way the tile can lie is
(s, r): the picture that started in triangle i is now in triangle r + s*i (s = -1: seen from the back). The pictures
always point outwards and are symmetric, so the way they are drawn gives nothing away.
"""
import math

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, text_choices, variant
from kangaroo.choices import Choices

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2018 Q21",
    "skill": "A flip over an edge is a mirror image: the picture at the thick edge stays at that edge, the picture "
             "furthest from it goes to the far side. Do one flip at a time and draw it",
    "topics": ["spatial", "geometry"],
    "keywords": ["flipping a tile", "mirror images", "over the edge"],
    "sticker": ("🐞", "Tile flipper"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "harder", "harder"),
    "version": 1,
}

R = {6: 1.0, 4: 1.06}                       # middle to corner
OFFSET = {6: 30, 4: 0}                      # direction of edge 0, in degrees


def _star():
    return [(0.24 * (1 if i % 2 == 0 else 0.42) * math.sin(math.pi * i / 5),
             0.24 * (1 if i % 2 == 0 else 0.42) * math.cos(math.pi * i / 5)) for i in range(10)]


def _heart():
    t = [2 * math.pi * i / 30 for i in range(30)]
    return [(0.0128 * 16 * math.sin(a) ** 3, 0.0128 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a)
                                                     - math.cos(4 * a)) + 0.02) for a in t]


def _moon():
    """A crescent, open towards the outside."""
    big = [(0.22 * math.cos(math.radians(a)), 0.22 * math.sin(math.radians(a))) for a in range(140, 401, 13)]
    small = [(0.19 * math.cos(math.radians(a)), 0.12 + 0.19 * math.sin(math.radians(a))) for a in range(360, 179, -12)]
    return big + small


# name: (outline around (0, 0), outside of the tile = up; colour). All are symmetric left to right.
PICTURES = {
    "ball": (anim.disc(0, 0, 0.18), "#e0453a"),
    "star": (_star(), "#f5c518"),
    "heart": (_heart(), "#f291b5"),
    "moon": (_moon(), "#4a90d9"),
    "diamond": ([(0, 0.22), (0.15, 0), (0, -0.22), (-0.15, 0)], "#4caf6e"),
    "cross": ([(x * 0.065, y * 0.065) for x, y in [(1, 3), (1, 1), (3, 1), (3, -1), (1, -1), (1, -3), (-1, -3), (-1, -1),
                                                   (-3, -1), (-3, 1), (-1, 1), (-1, 3)]], "#f08a24"),
    "arrow": ([(0, 0.22), (0.19, 0), (0.075, 0), (0.075, -0.2), (-0.075, -0.2), (-0.075, 0), (-0.19, 0)], "#8e5cc4"),
}


# ------------------------------------------------------------------ the tile
START = (1, 0)


def flip(state, k, n):
    """Flip over edge k: triangle j goes to triangle 2k + n/2 - j."""
    s, r = state
    return -s, (2 * k + n // 2 - r) % n


def after(path, n, state=START):
    for k in path:
        state = flip(state, k, n)
    return state


def lies(tile, state):
    """Which picture is in triangle 0, 1, 2, ..."""
    n, (s, r) = len(tile), state
    out = [None] * n
    for i, name in enumerate(tile):
        out[(r + s * i) % n] = name
    return tuple(out)


def direction(k, n):
    a = math.radians(OFFSET[n] + 360 / n * k)
    return math.cos(a), math.sin(a)


def apothem(n):
    return R[n] * math.cos(math.pi / n)


def centres(path, n):
    out = [(0.0, 0.0)]
    for k in path:
        dx, dy = direction(k, n)
        out.append((out[-1][0] + 2 * apothem(n) * dx, out[-1][1] + 2 * apothem(n) * dy))
    return out


def corners(n):
    a = [math.radians(OFFSET[n] - 180 / n + 360 / n * i) for i in range(n)]
    return [(R[n] * math.cos(t), R[n] * math.sin(t)) for t in a]


def place(n, k):
    """Where the picture of triangle k is (the middle of the circle that fits in the triangle)."""
    side = 2 * R[n] * math.sin(math.pi / n)
    inside = side * apothem(n) / (side + 2 * R[n])
    dx, dy = direction(k, n)
    return (apothem(n) - inside) * dx, (apothem(n) - inside) * dy


def outline(name, n, k):
    """The outline of a picture in triangle k, pointing outwards."""
    (ox, oy), (dx, dy) = place(n, k), direction(k, n)
    return [(ox + x * dy + y * dx, oy - x * dx + y * dy) for x, y in PICTURES[name][0]]


def fold_check(path, n):
    """Independent of `flip`: mirror the points of the plane in each thick edge. {start triangle: end triangle}."""
    pts = [place(n, i) for i in range(n)]
    c = (0.0, 0.0)
    for k in path:
        dx, dy = direction(k, n)
        ex, ey = c[0] + apothem(n) * dx, c[1] + apothem(n) * dy            # a point of the edge
        mirror = lambda p: (p[0] - 2 * ((p[0] - ex) * dx + (p[1] - ey) * dy) * dx,                 # noqa: E731
                            p[1] - 2 * ((p[0] - ex) * dx + (p[1] - ey) * dy) * dy)
        pts, c = [mirror(p) for p in pts], mirror(c)
    where = [(x - c[0], y - c[1]) for x, y in pts]
    return {i: min(range(n), key=lambda j: math.dist(where[i], place(n, j))) for i in range(n)}


def matches(path, tile, content):
    """content (pictures by triangle) is really what the tile looks like after the path."""
    return all(content[j] == tile[i] for i, j in fold_check(path, len(tile)).items())


# ------------------------------------------------------------------ drawing
def put_tile(f, x, y, n, content=None, mark=None, asked=None):
    pts = [(x + a, y + b) for a, b in corners(n)]
    f.poly(pts, fill=colors.white, width=0.9)
    if content or asked is not None:
        for i in range(n if n % 2 else n // 2):
            f.line(pts[i], pts[i + n // 2], width=0.6)
    if content:
        for k, name in enumerate(content):
            f.poly([(x + a, y + b) for a, b in outline(name, n, k)], fill=colors.HexColor(PICTURES[name][1]), width=0.6)
    if mark:
        f.text(x, y, mark, size=18)
    if asked is not None:
        px, py = place(n, asked)
        f.text(x + px, y + py, "?", size=13)


def picture(content, scale=27):
    f = Fig(2 * R[len(content)], 2 * R[len(content)], scale=scale, margin=2)
    put_tile(f, R[len(content)], R[len(content)], len(content), content)
    return f.drawing()


def draw(path, n, shown, asked=None, mark=None, dots=False):
    """The way of the tile. shown: {place number: pictures}; mark: the place with the big question mark;
    asked: the triangle of the last place that has the question mark instead."""
    cs = centres(path, n)
    x0, y0 = min(x for x, _ in cs) - R[n], min(y for _, y in cs) - R[n]
    left = 1.1                                                             # room for "start"
    w, h = max(x for x, _ in cs) + R[n] - x0 + left + (0.8 if dots else 0), max(y for _, y in cs) + R[n] - y0
    f = Fig(w, h, scale=min(31, 330 / w), margin=4)
    at = [(x - x0 + left, y - y0) for x, y in cs]
    for i, (x, y) in enumerate(at):
        put_tile(f, x, y, n, shown.get(i), "?" if i == mark else None, asked if i == len(path) else None)
    for (x, y), k in zip(at, path):                                        # the thick edges
        c = corners(n)
        a, b = c[k], c[(k + 1) % n]
        f.line((x + a[0], y + a[1]), (x + b[0], y + b[1]), width=3.2)
    f.text(at[0][0] - R[n] - 0.12, at[0][1], "start", anchor="end", size=10)
    if dots:
        f.text(at[-1][0] + R[n] + 0.1, at[-1][1], ". . .", anchor="start", size=14)
    return f.drawing()


# ------------------------------------------------------------------ the animation (practice website)
def animate(tile, path, begin, end, first=START, stop=None):
    """The tile is flipped over one edge after the other; every place keeps its picture."""
    n = len(tile)
    path = path[:stop]
    cs = centres(path, n)
    x0, y0 = min(x for x, _ in cs) - R[n], min(y for _, y in cs) - R[n]
    w, h = max(x for x, _ in cs) + R[n] - x0, max(y for _, y in cs) + R[n] - y0
    sc = anim.Scene(w, h, scale=min(62, 460 / w, 300 / h))
    at = [(x - x0, y - y0) for x, y in cs]

    def shapes(state, k):
        """The tile, drawn around the middle of edge k and turned so that this edge stands upright on the right."""
        dx, dy = direction(k, n)
        local = lambda p: (p[0] * dx + p[1] * dy - apothem(n), -p[0] * dy + p[1] * dx)            # noqa: E731
        c = corners(n)
        out = [anim.poly([local(p) for p in c], fill="#ffffff", width=1.2)]
        out += [anim.poly([local(c[i]), local(c[i + n // 2])], width=0.8) for i in range(n // 2)]
        for j, name in enumerate(lies(tile, state)):
            out.append(anim.poly([local(p) for p in outline(name, n, j)], fill=PICTURES[name][1], width=0.8))
        return out

    for i, (x, y) in enumerate(at):
        sc.actor(f"place{i}", [anim.poly(corners(n), fill="#f4f1ea", width=1)], x=x, y=y)
    states = [first]
    for k in path:
        states.append(flip(states[-1], k, n))
    turned = lambda k: -(OFFSET[n] + 360 / n * k)                                                # noqa: E731
    for i in [0] + list(range(len(path))):                                 # the first one twice: it stays at the start
        name = f"fly{i}" if f"stay{i}" in {a["id"] for a in sc.data["actors"]} else f"stay{i}"
        k = path[i]
        dx, dy = direction(k, n)
        sc.actor(name, shapes(states[i], k), x=at[i][0] + apothem(n) * dx, y=at[i][1] + apothem(n) * dy, r=turned(k),
                 o=1 if i == 0 else 0)
    c = corners(n)
    for i, k in enumerate(path):
        (x, y), a, b = at[i], c[k], c[(k + 1) % n]
        sc.actor(f"edge{i}", [anim.poly(anim.bar((x + a[0], y + a[1]), (x + b[0], y + b[1]), 0.09), fill="#d62828", width=0)],
                 x=0, y=0, o=0)
    sc.step(begin)
    for i, k in enumerate(path):
        near = lies(tile, states[i])[k]
        far = lies(tile, states[i])[(k + n // 2) % n]
        me = "fly0" if i == 0 else f"stay{i}"
        show = [anim.move(f"edge{i}", o=1)] + ([anim.move(me, o=1)] if i else [])
        sc.step(f"Flip over the red edge. The {near} is at this edge and stays at it. The {far} is furthest away and goes to "
                "the far side.", show, [anim.move(me, sx=-1)], ms=900)
    sc.step(end)
    sc.ending(f"{lies(tile, states[-1])} {end}")
    return sc.data


# ------------------------------------------------------------------ wrong ideas
def wrong_ways(path, n, shown, rng):
    """[(state, what you did)]: wrong ways the tile could lie at the end, the most likely mistakes first."""
    good = after(path, n)
    half = lambda st: (st[0], (st[1] + n // 2) % n)                                              # noqa: E731
    state = after(path[:shown], n)
    for _ in path[shown:]:
        state = half(state)
    before = after(path[:-1], n)
    out = [(before, "stop one flip too early")] if len(path) > 1 else []
    out += [(state, "turn the tile instead of flipping it"), (half(before), "turn the tile in the last step instead of flipping it"),
            (START, "just slide the tile without flipping it")]
    if shown and len(path) > 2:
        out.append((after(path[:1], n), "copy the tile after the first flip"))
    edges = [k for k in range(n) if (k - path[-1]) % (n // 2)]
    rng.shuffle(edges)
    out += [(flip(before, k, n), "flip over the wrong edge in the last step") for k in edges]
    # these ways are left for the square, where many of the mistakes above end up the same
    out += [((s, r), "lose track of one of the pictures") for s in (1, -1) for r in range(n)]
    if len(path) == 1:
        out = [(st, text.replace(" in the last step", "")) for st, text in out]
    seen, keep = {good}, []
    for st, text in out:
        if st not in seen:
            seen.add(st)
            keep.append((st, text))
    return keep


def picture_question(rng, tile, path, shown, given=START, **kw):
    """Five pictures of the tile; `given` is how it lies at the start of the path."""
    n = len(tile)
    now = lies(tile, given)
    good = after(path, n)
    opts = [(good, "")] + wrong_ways(path, n, shown, rng)[:4]
    rng.shuffle(opts)
    content = [lies(now, st) for st, _ in opts]
    a = [st for st, _ in opts].index(good)
    choices = Choices([f"picture {c}" for c in "ABCDE"], {i: t for i, (_, t) in enumerate(opts) if i != a})
    return Question(choices=choices, answer=a, choice_figures=[picture(c) for c in content],
                    check=lambda i: matches(path, now, content[i]), **kw)


def new_tile(rng, n):
    return tuple(rng.sample(list(PICTURES), n))


def new_path(rng, n, length, steps, plain=False):
    """Edges to flip over, going to the right, never onto a place that was used. The tile must not end up as at the
    start or as after the first flip (that would be no work), unless plain."""
    while True:
        path = [rng.choice(steps) for _ in range(length)]
        cs = centres(path, n)
        if any(math.dist(cs[i], cs[j]) < 0.5 for i in range(len(cs)) for j in range(i)):
            continue
        if plain or after(path, n) not in (START, after(path[:1], n)):
            return path


def story(n):
    return (f"A glass tile has {'six' if n == 6 else 'four'} pictures. You can see them from both sides of the glass. The tile is "
            "flipped over the thick edge, ")


def explain(tile, path):
    """One sentence per flip."""
    n, state, out = len(tile), START, []
    for i, k in enumerate(path):
        c = lies(tile, state)
        out.append(f"{f'Flip {i + 1}: the' if len(path) > 1 else 'The'} {c[k]} stays at the thick edge, the {c[(k + n // 2) % n]} goes to the far side.")
        state = flip(state, k, n)
    return " ".join(out)


MIRROR = ("Each flip is like a mirror at the thick edge: what is at the edge stays at the edge, and what is far from it "
          "goes to the far side.")
BEGIN = "The tile will be flipped over one edge after the other. Every flip is like a mirror at that edge."
END = "This is how the tile lies after the last flip."


# ------------------------------------------------------------------ variants
@variant(difficulty=1, rungs=("easier", "easier"), key_idea=MIRROR)
def first_flips(rng, harder):
    """One flip (harder: two, the first one shown)."""
    tile = new_tile(rng, 6)
    path = new_path(rng, 6, 2 if harder else 1, [0, 5, 1, 4], plain=not harder)
    shown = {0: tile, **({1: lies(tile, after(path[:1], 6))} if harder else {})}
    text = story(6) + ("and then over the next thick edge. The first flip is shown. What does the tile look like at the place with "
                       "the question mark?" if harder else "like turning a page. What does the tile look like after the flip?")
    return picture_question(rng, tile, path, int(harder), text=text, figure=draw(path, 6, shown, mark=len(path)),
                            solution=explain(tile, path) + " The other pictures are mirrored in the same way.",
                            animation=animate(tile, path, BEGIN if harder else "The tile is flipped over one edge. A flip is like "
                                              "a mirror at that edge.", END if harder else "This is how the tile lies after the flip."))


@variant(difficulty=1, rungs=("easier", "aligned"), key_idea=MIRROR)
def square_tile(rng, harder):
    """A square tile with four pictures: right, up and down."""
    tile = new_tile(rng, 4)
    path = new_path(rng, 4, 5 if harder else 3, [0, 0, 1, 3])
    text = story(4) + ("then over the next thick edge, and so on. The first flip is shown. What does the tile look like at the place "
                       "with the question mark?")
    return picture_question(rng, tile, path, 1, text=text,
                            figure=draw(path, 4, {0: tile, 1: lies(tile, after(path[:1], 4))}, mark=len(path)),
                            solution=explain(tile, path), animation=animate(tile, path, BEGIN, END))


@variant(difficulty=2, rungs=("aligned", "harder"), key_idea=MIRROR)
def contest(rng, harder):
    """The original question: a hexagon, three flips, the first one is shown."""
    tile = new_tile(rng, 6)
    path = new_path(rng, 6, 5, [0, 5, 0, 5, 1, 4]) if harder else new_path(rng, 6, 3, [0, 5])
    text = story(6) + ("then over the next thick edge, and so on. The first flip is shown. What does the tile look like at the "
                       "place with the question mark?")
    return picture_question(rng, tile, path, 1, text=text,
                            figure=draw(path, 6, {0: tile, 1: lies(tile, after(path[:1], 6))}, mark=len(path)),
                            solution=explain(tile, path) + " The other pictures are mirrored in the same way.",
                            animation=animate(tile, path, BEGIN, END))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Go back from the question mark: find the triangle it came from, one flip at a time, with the thick edge as a mirror.")
def one_triangle(rng, harder):
    """No flip is shown, but only one triangle is asked: it can be followed backwards."""
    tile = new_tile(rng, 6)
    path = new_path(rng, 6, 4 if harder else 3, [0, 5, 0, 5, 1, 4])
    end = lies(tile, after(path, 6))
    asked = rng.randrange(6)
    labels = {}
    for st, t in wrong_ways(path, 6, 0, rng):
        labels.setdefault(lies(tile, st)[asked], t)
    wrong = [(f"the {p}", t) for p, t in labels.items() if p != end[asked]]
    choices, a = text_choices(f"the {end[asked]}", wrong[:4], rng)
    text = story(6) + ("then over the next thick edge, and so on. Which picture lands in the triangle with the question mark?")
    back, spots = asked, [asked]
    for k in reversed(path):
        back = (2 * k + 3 - back) % 6
        spots.append(back)
    sol = (explain(tile, path) + f" Do the same with the other pictures, or follow the triangle with the question mark back flip by "
           f"flip: it is the {end[asked]}.")
    found = fold_check(path, 6)
    return Question(text=text, figure=draw(path, 6, {0: tile}, asked=asked), choices=choices, answer=a, solution=sol,
                    animation=animate(tile, path, BEGIN, END),
                    check=lambda i: choices[i] == f"the {tile[next(s for s, e in found.items() if e == asked)]}")


@variant(difficulty=3, rungs=("easier", "harder"),
         key_idea="Look for a pattern: after how many flips does the tile look the same as at the start?")
def many_flips(rng, harder):
    """Many flips: always to the right (every second one is as at the start); harder: right, up, right, up, ..."""
    tile = new_tile(rng, 4)
    if harder:
        m = rng.choice([6, 7, 9, 10, 11])
        path = [0 if i % 2 == 0 else 1 for i in range(m)]
        text = (story(4) + f"first to the right, then up, then to the right again, then up again, and so on. The first flip is shown. "
                f"What does the tile look like after {m} flips?")
        look = {0: "as at the start", 1: "as after 1 flip", 2: "as after 2 flips", 3: "as after 3 flips"}[m % 4]
        sol = (f"A flip to the right swaps left and right, a flip up swaps top and bottom. After 4 flips both are swapped "
               f"back, so the tile looks as at the start. {m} = {m // 4} × 4 + {m % 4}, so it looks {look}.")
        end = (f"After 4 flips the tile looks as at the start, and it all begins again. So after {m} flips it looks {look}.")
        fig = draw(path[:4], 4, {0: tile, 1: lies(tile, after([0], 4))}, dots=True)
        scene = animate(tile, path, "The tile is flipped to the right, up, to the right, up, and so on. Watch when it looks as "
                        "at the start again.", end, stop=4)
    else:
        m = rng.randint(7, 20)
        path = [0] * m
        text = (story(4) + f"then over the next one, always to the right. The first flip is shown. What does the tile look like after "
                f"{m} flips?")
        look = "as at the start" if m % 2 == 0 else "as after the first flip"
        sol = (f"The second flip undoes the first one: after 2, 4, 6, ... flips the tile looks as at the start. {m} is "
               f"{'even' if m % 2 == 0 else 'odd'}, so it looks {look}.")
        end = f"After every second flip the tile looks as at the start. {m} is {'even' if m % 2 == 0 else 'odd'}, so it looks {look}."
        fig = draw(path[:3], 4, {0: tile, 1: lies(tile, after([0], 4))}, dots=True)
        scene = animate(tile, path, "The tile is flipped to the right again and again. Watch when it looks as at the start again.",
                        end, stop=4)
    q = picture_question(rng, tile, path, 1, text=text, figure=fig, solution=sol, animation=scene)
    q.animation["end"] = f"{lies(tile, after(path, 4))}"
    return q


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Flipping back over the same edge undoes a flip: start at the tile you know and go back edge by edge.")
def backwards(rng, harder):
    """Reversed: the last place is known, how did the tile lie at the start?"""
    tile = new_tile(rng, 6)                                               # how it lies at the end
    path = new_path(rng, 6, 4 if harder else 3, [0, 5, 0, 5, 1, 4])
    back = [(k + 3) % 6 for k in reversed(path)]
    text = story(6) + ("then over the next thick edge, and so on. The picture shows how it lies at the <b>end</b>. What did the tile "
                       "look like at the <b>start</b>?")
    return picture_question(rng, tile, back, 0, text=text, figure=draw(path, 6, {len(path): tile}, mark=0),
                            solution="Flip back from the end to the start, over the same edges. " + explain(tile, back),
                            animation=animate(tile, back, "We know how the tile lies at the end, so we flip it back, edge by edge. "
                                              "Every flip is like a mirror at that edge.",
                                              "This is how the tile lay at the start."))

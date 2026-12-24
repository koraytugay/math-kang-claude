"""2021 Q8 (Canada, Grade 5-6) - a ball bouncing on a table with four holes.

Original: A green ball rolls on a table with edges and in the direction as the arrows show. Which hole will the
ball fall into if it continues to roll in the same way?  (A) A  (B) B  (C) C  (D) D  (E) None of these four holes
[Picture: a grid 7 wide and 6 tall, holes A, B, C, D in the corners (A bottom left, then counter-clockwise). The
ball starts at (2, 2) and rolls to (4, 0), (7, 3), (4, 6).]
Answer (answer key): A. It goes on to (0, 2), (2, 0), (7, 5), (6, 6) and then into the corner (0, 0).

Core skill: draw the path carefully: always along the diagonals of the squares, and at an edge the ball turns
and goes on along the other diagonal. Traps: picking the hole that looks near, sending the ball back the way it
came, landing one square off, giving up ("none") before the ball reaches a corner.

`check` does not follow the bounces: it unfolds the table (the ball goes straight on through mirrored tables)
and finds the first corner on that straight line.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices, numeric_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q8",
    "skill": "Draw the ball's way square by square along the diagonals; at every edge it turns and goes on along "
             "the other diagonal",
    "topics": ["geometry", "spatial", "patterns"],
    "keywords": ["bouncing ball", "holes in the corners", "diagonal path"],
    "sticker": ("🎱", "Bounce master"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

BLUE = colors.Color(0.27, 0.45, 0.77)
GREEN = colors.Color(0.1, 0.65, 0.3)
GRID = colors.Color(0.6, 0.6, 0.6)
NONE = "None of these four holes"


# ---------------------------------------------------------------- the path, square by square
def corner(W, H, x, y):
    return {(0, 0): "A", (W, 0): "B", (W, H): "C", (0, H): "D"}.get((x, y))


def turn(W, H, x, y, dx, dy):
    """The direction after a bounce at (x, y)."""
    if x + dx < 0 or x + dx > W:
        dx = -dx
    if y + dy < 0 or y + dy > H:
        dy = -dy
    return dx, dy


def roll(W, H, x, y, dx, dy):
    """(points where the ball hits an edge, hole or None if it goes round for ever)."""
    hits, seen = [], set()
    while True:
        dx, dy = turn(W, H, x, y, dx, dy)
        if (x, y, dx, dy) in seen:
            return hits, None
        seen.add((x, y, dx, dy))
        x, y = x + dx, y + dy
        c = corner(W, H, x, y)
        if c:
            return hits, c
        if x in (0, W) or y in (0, H):
            hits.append((x, y))


def unfolded(W, H, x, y, dx, dy):
    """The same without bounces: (number of edges crossed, hole or None) on the straight line."""
    edges = 0
    for t in range(1, 2 * W * H + 1):
        X, Y = x + dx * t, y + dy * t
        a, b = X % W == 0, Y % H == 0
        if a and b:
            return edges, {(0, 0): "A", (1, 0): "B", (1, 1): "C", (0, 1): "D"}[(X // W % 2, Y // H % 2)]
        edges += a or b
    return None, None


def slips(W, H, start, hits, drawn):
    """{hole: mistake} for the wrong holes a child reaches with one slip after the drawn part."""
    out = {}
    x, y = hits[drawn - 1]
    near = min(((abs(cx - x) + abs(cy - y), corner(W, H, cx, cy)) for cx in (0, W) for cy in (0, H)))
    ways = [near[0]]
    if sum(abs(cx - x) + abs(cy - y) == ways[0] for cx in (0, W) for cy in (0, H)) == 1:
        out[near[1]] = "pick the hole nearest to the last arrow"
    pts = [start[:2]] + hits
    for k in range(drawn, len(pts)):
        x, y = pts[k]
        px, py = pts[k - 1]
        dx, dy = (1 if x > px else -1), (1 if y > py else -1)
        _, h = roll(W, H, x, y, -dx, -dy)
        if h:
            out.setdefault(h, "send the ball back the way it came")
        if k == drawn:
            continue                  # this point is drawn in the picture
        for s in (-1, 1, -2, 2):
            X, Y = (x + s, y) if y in (0, H) else (x, y + s)
            if not (0 <= X <= W and 0 <= Y <= H) or corner(W, H, X, Y):
                continue
            _, h = roll(W, H, X, Y, *turn(W, H, X, Y, dx, dy))
            if h:
                out.setdefault(h, f"draw one of the lines {'one square' if abs(s) == 1 else 'two squares'} off")
    for h in "ABCD":                  # no single slip leads there
        out.setdefault(h, "guess the hole before you draw the whole way")
    return out


# ---------------------------------------------------------------- picture
def table(W, H, pts, ball, points=None):
    """Arrows along pts, the ball at `ball`; points: {(x, y): letter} marked on the edges."""
    f = Fig(W, H, scale=17, margin=24)
    for x in range(W + 1):
        f.line((x, 0), (x, H), width=1.3 if x in (0, W) else 0.5, color=colors.black if x in (0, W) else GRID)
    for y in range(H + 1):
        f.line((0, y), (W, y), width=1.3 if y in (0, H) else 0.5, color=colors.black if y in (0, H) else GRID)
    for a, b in zip(pts, pts[1:]):
        ux, uy = (1 if b[0] > a[0] else -1), (1 if b[1] > a[1] else -1)
        f.line(a, (b[0] - 0.2 * ux, b[1] - 0.2 * uy), dash=True, width=1.1, color=BLUE)
        f.poly([b, (b[0] - 0.5 * ux + 0.17 * uy, b[1] - 0.5 * uy - 0.17 * ux),
                (b[0] - 0.5 * ux - 0.17 * uy, b[1] - 0.5 * uy + 0.17 * ux)], fill=BLUE, width=0.3)
    for x in (0, W):
        for y in (0, H):
            f.circle(x, y, 0.36, fill=BLUE, width=0.6)
            if points:                # the points have letters here, the holes do not matter
                continue
            f.text(x + (-0.75 if x == 0 else 0.75), y + (-0.6 if y == 0 else 0.6), corner(W, H, x, y))
    f.circle(*ball, 0.26, fill=GREEN, width=0.6)
    for (x, y), s in (points or {}).items():
        f.circle(x, y, 0.13, fill=colors.black, width=0.4)
        f.text(x + (-0.55 if x == 0 else 0.55 if x == W else 0), y + (-0.6 if y == 0 else 0.6 if y == H else 0), s)
    return f.drawing()


def new_path(rng, sizes, more, drawn):
    """A start inside the table, whose ball hits an edge `more` more times after the drawn part."""
    while True:
        W, H = rng.choice(sizes), rng.choice(sizes)
        if abs(W - H) > 3 or W < H - 1:
            continue
        start = (rng.randint(1, W - 1), rng.randint(1, H - 1), rng.choice([-1, 1]), rng.choice([-1, 1]))
        hits, hole = roll(W, H, *start)
        if hole and len(hits) - drawn in more:
            return W, H, start, hits, hole


def loop_path(rng, sizes, drawn):
    while True:
        W, H = rng.choice(sizes), rng.choice(sizes)
        start = (rng.randint(1, W - 1), rng.randint(1, H - 1), rng.choice([-1, 1]), rng.choice([-1, 1]))
        hits, hole = roll(W, H, *start)
        if W >= H and hole is None and drawn + 1 <= len(set(hits)) <= 6:
            return W, H, start, hits, hole


def where(W, H, p):
    """A point on an edge in words."""
    x, y = p
    if y in (0, H):
        return f"the {'bottom' if y == 0 else 'top'} edge"
    return f"the {'left' if x == 0 else 'right'} edge"


def way(W, H, hits):
    return ", then ".join(where(W, H, p) for p in hits)


# ---------------------------------------------------------------- the animation (practice website)
def animate(W, H, pts, drawn, last, count=False, first="First the way that the arrows show.", names=None):
    """The ball rolls along pts; its first `drawn` lines are the arrows of the picture. last: the last caption."""
    sc = anim.Scene(W, H, scale=min(40, 300 / max(W, H)), margin=36)
    sc.actor("table", [anim.poly(*[[(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)] for x in range(W) for y in range(H)],
                                 width=0.5), anim.rect(0, 0, W, H, fill="none", width=2.4)])
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        sc.actor(f"way{i}", [anim.poly(anim.bar((0, 0), (b[0] - a[0], b[1] - a[1]), 0.09),
                                       fill="#4573c4" if i < drawn else "#e07b1a", width=0)], x=a[0], y=a[1], sx=0, sy=0)
    holes = []
    for x in (0, W):
        for y in (0, H):
            holes.append(anim.poly(anim.disc(x, y, 0.3), fill="#4573c4", width=1))
            if not names:
                holes.append(anim.text(x + (-0.6 if x == 0 else 0.6), y + (-0.5 if y == 0 else 0.5), corner(W, H, x, y), 18))
    out = lambda x, y, d: (x + (-d if x == 0 else d if x == W else 0), y + (-d if y == 0 else d if y == H else 0))  # noqa: E731
    for p, s in (names or {}).items():
        holes += [anim.poly(anim.disc(*p, 0.12), fill="#222", width=0), anim.text(*out(*p, 0.55), s, 18)]
    sc.actor("holes", holes)
    if count:
        for i, p in enumerate(pts[1:-1], 1):
            sc.actor(f"hit{i}", [anim.poly(anim.disc(*out(*p, 0.55), 0.3), fill="#ffe27a", width=1),
                                 anim.text(*out(*p, 0.55), i, 15)], o=0)
    sc.actor("ball", [anim.poly(anim.disc(0, 0, 0.26), fill="#1aa64d", width=1.2)], x=pts[0][0], y=pts[0][1])

    def go(i):
        ph = [[anim.move("ball", x=pts[i + 1][0], y=pts[i + 1][1]), anim.move(f"way{i}", sx=1, sy=1)]]
        return ph + ([[anim.move(f"hit{i + 1}", o=1)]] if count and i + 2 < len(pts) else [])
    sc.step(first, *[p for i in range(drawn) for p in go(i)], ms=800)
    for i in range(drawn, len(pts) - 1):
        edge = where(W, H, pts[i])
        end = i == len(pts) - 2
        say = last if end else (f"It bounces off {edge} and turns: now along the other diagonal." if i == drawn else
                                f"Bounce off {edge}, turn, and roll on.")
        if count and not end:
            say = f"It turns and rolls on. Hit number {i + 1}: {where(W, H, pts[i + 1])}."
        sc.step(say, *go(i), ms=1100)
    return sc.data


def hole_question(rng, sizes, more, drawn, text, loops=0.0, last=NONE, backwards=False):
    W, H, start, hits, hole = loop_path(rng, sizes, drawn) if rng.random() < loops else \
        new_path(rng, sizes, more, drawn)
    lab = slips(W, H, start, hits, drawn)
    if backwards:
        lab = {h: why.replace("the last arrow", "the first arrow").replace(
            "send the ball back the way it came", "follow the ball forwards, not backwards") for h, why in lab.items()}
    lab = {i: lab[h] for i, h in enumerate("ABCD") if h != hole}
    pts = [start[:2]] + hits[:drawn]
    if hole is None:
        ai = 4
        sol = (f"After the arrows the ball hits {way(W, H, list(dict.fromkeys(hits))[drawn:] or hits[:1])}. Then it is "
               "back on its own path and goes round and round for ever: it never reaches a corner.")
    else:
        ai = "ABCD".index(hole)
        lab[4] = "stop drawing before the ball reaches a corner"
        rest = hits[drawn:]
        if backwards:
            sol = f"Follow the way backwards from the first arrow: {way(W, H, rest)}, then hole {hole}."
        else:
            sol = f"After the arrows the ball hits {way(W, H, rest)}, and then it rolls into hole {hole}."
    figure = table(W, H, pts[::-1] if backwards else pts, start[:2])
    if hole is None:
        way_, end = pts[:1] + hits + pts[:1], ("Now it is back on its own way. It goes round and round for ever and never "
                                               "reaches a corner.")
    else:
        way_ = pts[:1] + hits + [{"A": (0, 0), "B": (W, 0), "C": (W, H), "D": (0, H)}[hole]]
        end = (f"The way back ends in a corner: the ball came out of hole {hole}." if backwards else
               f"Now it reaches a corner: it falls into hole {hole}.")
    anim_ = animate(W, H, way_, drawn, end,
                    first="Go back along the arrows, from the ball to where they begin." if backwards else
                    "First the way that the arrows show.")
    return Question(text=text, figure=figure, choices=Choices(["A", "B", "C", "D", last], lab), answer=ai,
                    solution=sol, animation=anim_, check=lambda i: ("ABCD"[i] if i < 4 else None) == unfolded(W, H, *start)[1])


LEAD = "A green ball rolls on a table with edges and in the direction as the {} show{}."


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="At an edge the ball turns and goes on along the other diagonal of the squares.")
def next_point(rng, harder):
    """One bounce: where does the ball hit the next edge?"""
    sizes = [5, 6] if not harder else [6, 7, 8]
    while True:
        W, H, start, hits, _ = new_path(rng, sizes, range(1, 9), 1)
        first, right = hits[0], hits[1]
        lab = {}

        def add(p, why):
            x, y = p
            if 0 <= x <= W and 0 <= y <= H and (x in (0, W) or y in (0, H)) and not corner(W, H, x, y) \
                    and p not in (right, first):
                lab.setdefault(p, why)
        back = (-1 if start[2] > 0 else 1, -1 if start[3] > 0 else 1)
        bh, _ = roll(W, H, *start[:2], *back)
        if bh:
            add(bh[0], "send the ball back the way it came")
        add((first[0], H - first[1]) if first[1] in (0, H) else (W - first[0], first[1]),
            "send the ball straight across the table, not along a diagonal")
        for s in (-1, 1):
            for p in ((right[0] + s, right[1]), (right[0], right[1] + s)):
                add(p, "draw the line one square off")
        if len(lab) >= 4:
            break
    wrong = rng.sample(sorted(lab), 4)
    pts = wrong + [right]
    rng.shuffle(pts)
    names = dict(zip(pts, "PQRST"))
    ai = pts.index(right)
    end = min((t for t in range(1, 20) if (first[0] + t * turn(W, H, *first, start[2], start[3])[0]) in (0, W) or
               (first[1] + t * turn(W, H, *first, start[2], start[3])[1]) in (0, H)))
    d = turn(W, H, *first, start[2], start[3])
    target = (first[0] + end * d[0], first[1] + end * d[1])
    text = (LEAD.format("arrow", "s") + " At the edge it bounces and rolls on.\n\nAt which point will the ball hit an "
            "edge next?")
    sol = (f"The ball bounces off {where(W, H, first)} and rolls on along the other diagonal of the squares, "
           f"{end} square{'s' if end > 1 else ''} far. It gets to point {names[right]}.")
    return Question(text=text, figure=table(W, H, [start[:2], first], start[:2], names),
                    choices=Choices(list("PQRST"), {i: lab[p] for i, p in enumerate(pts) if i != ai}), answer=ai,
                    solution=sol, check=lambda i: pts[i] == target,
                    animation=animate(W, H, [start[:2], first, right], 1, names=names, first="First the way that the arrow shows.",
                                      last=f"It turns and rolls on along the other diagonal. Next it hits {where(W, H, right)}, at "
                                           f"point {names[right]}."))


@variant(difficulty=1, key_idea="Follow the squares' diagonals with your finger, and turn at every edge.")
def few_bounces(rng, harder):
    """One or two more bounces, then a hole."""
    return hole_question(rng, [4, 5, 6] if not harder else [5, 6, 7], (1, 2), 2, LEAD.format("arrows", "") +
                         "\n\nWhich hole will the ball fall into if it continues to roll in the same way?")


def count_question(rng, sizes, more, drawn):
    while True:
        W, H, start, hits, hole = new_path(rng, sizes, more, drawn)
        n = len(hits)
        flat = sum(y in (0, H) for _, y in hits)
        mist = [(n + 1, "count the hole as a hit too"),
                (n - drawn, "count only the hits after the arrows in the picture"),
                (flat, "count only the hits on the top and bottom edges"),
                (n - flat, "count only the hits on the left and right edges"),
                (n - 1, "miss the last hit, just before the hole"),
                (n + 2, "count the start and the hole as hits too"),
                (2 * n + 2, "count both ends of every line")]
        if len({v for v, _ in mist} - {n, 0}) >= 4:
            break
    choices, ai = numeric_choices(n, [(v, l) for v, l in mist if v > 0], rng, lo=1)
    shown = "the hit that is" if drawn == 1 else f"the {drawn} hits that are"
    text = (LEAD.format("arrow" if drawn == 1 else "arrows", "s" if drawn == 1 else "") +
            f" It continues to roll in the same way until it falls into a hole.\n\nHow many times does the ball hit "
            f"an edge, counting {shown} shown in the picture?")
    sol = f"The ball hits {way(W, H, hits)}. Then it falls into hole {hole}: {n} hits."
    return Question(text=text, figure=table(W, H, [start[:2]] + hits[:drawn], start[:2]), choices=choices,
                    answer=ai, solution=sol, check=value_check(choices, unfolded(W, H, *start)[0]),
                    animation=animate(W, H, [start[:2]] + hits + [{"A": (0, 0), "B": (W, 0), "C": (W, H), "D": (0, H)}[hole]],
                                      drawn, f"Now it falls into hole {hole}. That makes {n} hits.", count=True))


@variant(difficulty=2, key_idea="Draw the whole way to the hole first, then count the places where the ball touches an edge.")
def count_few(rng, harder):
    """How many times does the ball hit an edge? (short way)"""
    return count_question(rng, [4, 5, 6], (2, 3), 1)


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="Draw one line after the other along the diagonals, and do not stop before the ball reaches a corner or its own path.")
def contest(rng, harder):
    """The contest question."""
    return hole_question(rng, [5, 6, 7] if not harder else [6, 7, 8], (3, 4), 3, LEAD.format("arrows", "") +
                         "\n\nWhich hole will the ball fall into if it continues to roll in the same way?", loops=0.15)


@variant(difficulty=3, key_idea="Draw the whole way to the hole first, then count the places where the ball touches an edge.")
def count_hits(rng, harder):
    """How many times does the ball hit an edge? (contest-size way)"""
    return count_question(rng, [5, 6, 7] if not harder else [6, 7, 8], (3, 4), 2)


@variant(difficulty=3, key_idea="Follow the way backwards: it uses the same diagonals and turns at the edges in the same way.")
def where_from(rng, harder):
    """Backwards: out of which hole did the ball come?"""
    return hole_question(rng, [5, 6, 7] if not harder else [6, 7, 8], (2, 3), 2,
                         "A green ball rolled out of one of the four holes. It bounced off the edges of the table and "
                         "stopped where you see it now. The arrows show only the last part of its way.\n\nOut of which "
                         "hole did the ball come?", last="It is not possible to know", backwards=True)

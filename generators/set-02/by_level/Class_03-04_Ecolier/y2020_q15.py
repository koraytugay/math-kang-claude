"""2020 Q15 (IKMC, Class 3-4 Ecolier) - a crown of 10 pentagon tokens: matching numbers on shared sides.

Original: Amelie wants to build a crown using 10 copies of this token [a pentagon cut into 5
triangles, numbered 4 (top), 3, 2, 1, 5 going clockwise]. When two tokens share a side, the
corresponding numbers match. Four tokens have already been placed. Which number goes in the triangle
marked with an X?
(A) 1  (B) 2  (C) 3  (D) 4  (E) 5      Answer key (Ecolier row): D.
Figure: 10 pentagons around a ten-sided hole; four neighbouring tokens at the bottom are filled in,
X is in a triangle of an empty token at the top left.

Solution: every token touches the hole with one side and its two neighbours with the two sides next to
it. Go round the crown token by token: the number on the shared side is copied to the next token,
which fixes how that token is turned, and so gives the number on its other shared side. Doing this
until the X token gives 4.

Core skill: one known number on a token fixes the whole token (the numbers always come in the same
order around it). Copy the number across each shared side and work round the crown one token at a
time. Traps: copying the number in the same place as on the last token (as if every token were
turned the same way), going round the token the wrong way, losing count of the tokens.

Answer checks find the shared sides from the drawing (sides of two tokens that lie on top of each
other) and try every way to turn every token.
"""
import math

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices
from kangaroo.figures import row

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q15",
    "skill": "One known number fixes the whole token (the numbers always go round in the same order). Copy the "
             "number across each shared side and work round one token at a time",
    "topics": ["spatial", "logic", "patterns"],
    "keywords": ["crown tokens", "matching sides", "turning tokens"],
    "sticker": ("🔷", "Token turner"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 5,
}

NAMES = ["Amelie", "Mia", "Leo", "Anna", "Tom", "Sara", "Ben", "Zoe"]
CONTEST = [4, 5, 1, 2, 3]          # the contest token, going anticlockwise from the top side
SHADE = {1: 0.86, 2: 0.74, 3: 1.0, 4: 0.55, 5: 0.66}
N = 10

S = 1.0                                         # side of a pentagon
R_IN = S / (2 * math.tan(math.radians(36)))     # pentagon: centre to side
R_OUT = S / (2 * math.sin(math.radians(36)))    # pentagon: centre to corner
HOLE = S / (2 * math.tan(math.radians(18)))     # the ten-sided hole: centre to side


# ------------------------------------------------------------------ geometry
def token_centre(j):
    a = math.radians(-90 + 36 * j)
    d = HOLE + R_IN
    return d * math.cos(a), d * math.sin(a)


def side_normal(j, m):
    """Direction (degrees) of side m of token j: m = 0 is the side on the hole, then anticlockwise."""
    return 90 + 36 * j + 72 * m


def triangle(j, m):
    cx, cy = token_centre(j)
    n = side_normal(j, m)
    pts = [(cx + R_OUT * math.cos(math.radians(n + d)), cy + R_OUT * math.sin(math.radians(n + d)))
           for d in (-36, 36)]
    return [(cx, cy)] + pts


def side_mid(j, m):
    _, a, b = triangle(j, m)
    return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2


def shared_sides():
    """Pairs ((j, m), (j2, m2)) of token sides that lie on top of each other, found from the drawing."""
    out = []
    for j in range(N):
        for m in range(5):
            for j2 in range(j + 1, N):
                for m2 in range(5):
                    (x1, y1), (x2, y2) = side_mid(j, m), side_mid(j2, m2)
                    if abs(x1 - x2) + abs(y1 - y2) < 1e-6:
                        out.append(((j, m), (j2, m2)))
    return out


def value(t, turn, m):
    """The number on side m of a token turned by `turn` (t = the token's numbers anticlockwise)."""
    return t[(m + turn) % 5]


# ------------------------------------------------------------------ the pictures
def token_pic(t):
    f = Fig(2 * R_OUT, 2 * R_OUT, max_px=66, margin=3)
    c = (R_OUT, R_OUT)
    for k in range(5):
        n = 90 + 72 * k
        pts = [c] + [(c[0] + R_OUT * math.cos(math.radians(n + d)), c[1] + R_OUT * math.sin(math.radians(n + d)))
                     for d in (-36, 36)]
        g = SHADE[t[k]]
        f.poly(pts, fill=colors.Color(g, g, g), width=0.7)
        f.text(c[0] + 0.62 * R_IN * math.cos(math.radians(n)), c[1] + 0.62 * R_IN * math.sin(math.radians(n)),
               str(t[k]), size=10)
    return f.drawing()


def crown_pic(t, turns, marks):
    """turns = {token: turn} for the placed tokens; marks = {(token, side): text} for single triangles."""
    big = HOLE + R_IN + R_OUT
    f = Fig(2 * big, 2 * big, max_px=230, margin=4)

    def at(p):
        return p[0] + big, p[1] + big
    for j in range(N):
        for m in range(5):
            pts = [at(p) for p in triangle(j, m)]
            if j in turns:
                v = value(t, turns[j], m)
                g = SHADE[v]
                f.poly(pts, fill=colors.Color(g, g, g), width=0.7)
            else:
                f.poly(pts, fill=colors.white, width=0.7)
                v = marks.get((j, m))
            if v is not None:
                cx = sum(p[0] for p in pts) / 3
                cy = sum(p[1] for p in pts) / 3
                f.text(cx, cy, str(v), size=9, italic=isinstance(v, str))
    for j in range(N):                       # each token's outline a bit thicker
        f.poly([at(triangle(j, m)[1]) for m in range(5)], fill=None, width=1.5)
    return f.drawing()


# ------------------------------------------------------------------ answer check (try every turn)
def solve(t, fixed_turns, fixed_values):
    """Every way to turn all 10 tokens so that shared sides match; fixed_values = {(j, m): number}."""
    pairs = shared_sides()
    sols = []

    def ok(turns):
        for (j, m), (j2, m2) in pairs:
            if j in turns and j2 in turns and value(t, turns[j], m) != value(t, turns[j2], m2):
                return False
        return all(value(t, turns[j], m) == v for (j, m), v in fixed_values.items() if j in turns)

    def rec(j, turns):
        if j == N:
            sols.append(dict(turns))
            return
        for r in ([fixed_turns[j]] if j in fixed_turns else range(5)):
            turns[j] = r
            if ok(turns):
                rec(j + 1, turns)
            del turns[j]
    rec(0, {})
    return sols


def fixed_options(answer, wrong):
    """Options 1..5 like the contest; wrong = {number: what you did}."""
    labels = [str(v) for v in range(1, 6)]
    return Choices(labels, {v - 1: txt for v, txt in wrong.items() if v != answer}), answer - 1


# ------------------------------------------------------------------ building a puzzle
def make(rng, t, placed, dist, known_only=False):
    """`placed` neighbouring tokens filled in (or, known_only, a single number on one token), X on a token
    `dist` steps from the nearest one."""
    start = rng.randrange(N)
    turn0 = rng.randrange(5)
    turns_all = {j: (turn0 + 3 * ((j - start) % N)) % 5 for j in range(N)}   # each next token is turned 3 more
    group = [(start + i) % N for i in range(placed)]
    if rng.random() < 0.5:
        xj = (group[-1] + dist) % N
        near = group[-1]
    else:
        xj = (group[0] - dist) % N
        near = group[0]
    xm = rng.randrange(5)
    ans = value(t, turns_all[xj], xm)
    same_place = value(t, turns_all[near], xm)
    back = {j: (turn0 - 3 * ((j - start) % N)) % 5 for j in range(N)}           # turned the wrong way round
    wrong_way = value(t, back[xj], xm) if not known_only else None
    wrong = {}
    if wrong_way is not None:
        wrong[wrong_way] = "go round each token the wrong way"
    wrong[same_place] = ("copy the number from the same place on the token with the written number" if known_only else
                         "copy the number from the same place on the nearest filled-in token")
    return dict(start=start, turns_all=turns_all, group=group, xj=xj, xm=xm, ans=ans, wrong=wrong, near=near)


def places(k):
    """k places anticlockwise in words (the shorter way round)."""
    if k == 0:
        return "the same triangle"
    if k <= 2:
        return f"{k} {'place' if k == 1 else 'places'} anticlockwise"
    return f"{5 - k} {'place' if 5 - k == 1 else 'places'} clockwise"


def solution(p, t, intro):
    """The chain of numbers on the shared sides from the nearest filled-in token to the X token."""
    near, xj, turns = p["near"], p["xj"], p["turns_all"]
    step = 1 if (xj - near) % N <= N // 2 else -1
    chain, j = [], near
    while j != xj:
        chain.append(value(t, turns[j], 4 if step == 1 else 1))
        j = (j + step) % N
    ms = 1 if step == 1 else 4                       # the X token's side that touches the token before it
    k = (p["xm"] - ms) % 5
    if len(chain) == 5:
        return (f"{intro} Each token is turned the same amount more than the one before it, so the tokens repeat: "
                f"the token 5 places round the crown looks exactly like the filled-in one, in the same position "
                f"against the hole. X is where that token has {p['ans']}. (Going token by token, the shared sides "
                f"have {', '.join(map(str, chain))} - the same answer.)").strip()
    return (f"{intro} Each token touches its neighbours with the two sides next to the side on the hole. Copy each "
            f"shared number to the next token and turn that token to fit. Going towards X, the "
            f"{'shared side has' if len(chain) == 1 else 'shared sides have'} {', '.join(map(str, chain))}. "
            + (f"X is on that last shared side: {p['ans']}." if k == 0 else
               f"On the X token the shared side has {chain[-1]}; on the token, {places(k)} from {chain[-1]} is "
               f"{p['ans']}, so X is {p['ans']}."))


def crown_question(rng, t, placed, dist, diff):
    p = make(rng, t, placed, dist)
    name = rng.choice(NAMES)
    turns = {j: p["turns_all"][j] for j in p["group"]}
    fig = row([token_pic(t), crown_pic(t, turns, {(p["xj"], p["xm"]): "X"})], gap=14)
    words = {1: "One token has", 2: "Two tokens have", 3: "Three tokens have", 4: "Four tokens have"}[placed]
    text = (f"{name} wants to build a crown using 10 copies of the token on the left. When two tokens share a "
            f"side, the numbers on that side match. {words} already been placed."
            f"\n\nWhich number goes in the triangle marked with an X?")
    choices, ai = fixed_options(p["ans"], p["wrong"])
    sol = solution(p, t, "")
    sols = solve(t, turns, {})
    got = {value(t, s[p["xj"]], p["xm"]) for s in sols}
    scene = animate_crown(t, p)
    return Question(animation=scene, text=text, figure=fig, choices=choices, answer=ai, solution=sol.strip(), difficulty=diff,
                    check=lambda i: got == {i + 1})


# ---------------------------------------------------------------- the animation (practice website)
TINT = {1: "#ffd2cc", 2: "#cfe3fb", 3: "#fff0b3", 4: "#cdeccb", 5: "#e6d4f5"}


def animate_crown(t, p, known=None):
    """Put the tokens in one after the other, from the nearest one that is known to the one with the X.
    known: the side with the only number written (no token is placed yet)."""
    big = HOLE + R_IN + R_OUT
    sc = anim.Scene(2 * big, 2 * big, scale=58, margin=8)
    turns, near, xj, xm = p["turns_all"], p["near"], p["xj"], p["xm"]
    step = 1 if (xj - near) % N <= N // 2 else -1
    local = lambda j, m: [(x - token_centre(j)[0], y - token_centre(j)[1]) for x, y in triangle(j, m)]                 # noqa: E731

    def numbers(j, m, s, size=17):
        pts = local(j, m)
        return anim.text(sum(q[0] for q in pts) / 3 * 1.05, sum(q[1] for q in pts) / 3 * 1.05, s, size)
    for j in range(N):
        cx, cy = token_centre(j)
        marks = ([numbers(j, xm, "X")] if j == xj else []) + ([numbers(j, known, value(t, turns[j], known))] if known is not None and j == near else [])
        sc.actor(f"e{j}", [anim.poly(local(j, m), width=0.7) for m in range(5)] + marks, x=big + cx, y=big + cy)
    path = [near]
    while path[-1] != xj:
        path.append((path[-1] + step) % N)
    placed = [j for j in p["group"] if known is None]
    for j in dict.fromkeys(placed + path):
        cx, cy = token_centre(j)
        shapes = [s for m in range(5) for s in (anim.poly(local(j, m), fill=TINT[value(t, turns[j], m)], width=0.9), numbers(j, m, value(t, turns[j], m)))]
        there = j in placed
        sc.actor(f"t{j}", shapes, **(dict(x=big + cx, y=big + cy) if there else dict(x=big, y=big, o=0, r=144 * step)))

    def side(name, j, m, colour):
        a, b = local(j, m)[1:]
        cx, cy = token_centre(j)
        sc.actor(name, [anim.poly(anim.bar(a, b, 0.11), fill=colour, width=0)], x=big + cx, y=big + cy, o=0)
    out, into = (4, 1) if step == 1 else (1, 4)
    for i, j in enumerate(path[:-1]):
        side(f"s{i}", j, out, "#e0402f")
    a, b, c = local(xj, xm)
    cx, cy = token_centre(xj)
    sc.actor("x", [anim.poly(anim.bar(a, b, 0.09), anim.bar(b, c, 0.09), anim.bar(c, a, 0.09), fill="#1f7a33", width=0)], x=big + cx, y=big + cy, o=0)

    def put(j):
        cx, cy = token_centre(j)
        return [[anim.move(f"t{j}", o=1)], [anim.move(f"t{j}", x=big + cx, y=big + cy, r=0)]]
    if known is None:
        sc.step("Start at the token that is nearest to the X. Go from token to token, towards the X.")
    else:
        sc.step(f"Only the {value(t, turns[near], known)} is written. It shows how the first token must be turned. Put it there.", *put(near))
    for i, j in enumerate(path[1:]):
        v = value(t, turns[j], into)
        sc.step(f"The {'red' if i == 0 else 'next red'} side has a {v}. Turn a new token until its {v} is on that side too.",
                [anim.move(f"s{i}", o=1)], *put(j), [anim.move(f"s{i}", o=1)])
    last = f"Now read the number in the place of the X (green): it is {p['ans']}."
    if len(path) == 6:
        last += " This token, 5 places further, is turned just like the first one!"
    sc.step(last, [anim.move("x", o=1)])
    return sc.data


# ------------------------------------------------------------------ questions
@variant(difficulty=1, rungs=("aligned", "aligned"),
         key_idea="One known number fixes a whole token; copy the number across each shared side and work round one token at a time.")
def contest_crown(rng, harder):
    """The contest question: the contest token, four (three) tokens placed, X a few tokens away."""
    return crown_question(rng, CONTEST, 3 if harder else 4, rng.choice([4, 5]) if harder else rng.choice([3, 4]), 1)


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Copy the number across the shared side, then turn the next token until that number is in the right place.")
def next_token(rng, harder):
    """Easier: X is on the token right next to the placed ones (two tokens away when harder)."""
    return crown_question(rng, CONTEST, rng.choice([3, 4]), 2 if harder else 1, 1)


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="The numbers always go round in the same order on every token, so one known number fixes the whole token.")
def other_token(rng, harder):
    """Another token, with the numbers in a mixed-up order: the same method."""
    t = [1] + rng.sample([2, 3, 4, 5], 4)
    while t in ([1, 2, 3, 4, 5], [1, 5, 4, 3, 2]):
        t = [1] + rng.sample([2, 3, 4, 5], 4)
    k = rng.randrange(5)
    t = t[k:] + t[:k]
    return crown_question(rng, t, 2 if harder else 3, rng.choice([4, 5]) if harder else rng.choice([3, 4]), 2)


@variant(difficulty=3,
         key_idea="Start from the one known number: it fixes its token, then copy numbers across the shared sides token by token.")
def one_number_known(rng, harder):
    """Turned round: no whole token is placed - only one number is written in one triangle."""
    if harder:
        t = [1] + rng.sample([2, 3, 4, 5], 4)
    else:
        t = CONTEST
    p = make(rng, t, 1, rng.choice([3, 4, 5]) if harder else rng.choice([2, 3]), known_only=True)
    km = rng.randrange(5)
    kj = p["group"][0]
    kv = value(t, p["turns_all"][kj], km)
    name = rng.choice(NAMES)
    fig = row([token_pic(t), crown_pic(t, {}, {(kj, km): kv, (p["xj"], p["xm"]): "X"})], gap=14)
    text = (f"{name} wants to build a crown using 10 copies of the token on the left. When two tokens share a "
            f"side, the numbers on that side match. No tokens are placed yet. One number, {kv}, is already written "
            f"in the crown.\n\nWhich number goes in the triangle marked with an X?")
    choices, ai = fixed_options(p["ans"], p["wrong"])
    sol = solution(p, t, f"The {kv} fixes how its token is turned, so every number on that token is known.")
    sols = solve(t, {}, {(kj, km): kv})
    got = {value(t, s[p["xj"]], p["xm"]) for s in sols}
    scene = animate_crown(t, p, known=km)
    return Question(animation=scene, text=text, figure=fig, choices=choices, answer=ai, solution=sol, difficulty=3,
                    check=lambda i: got == {i + 1})


@variant(difficulty=2, rungs=("aligned", "aligned"),
         key_idea="Work round the crown token by token and watch how each one is turned: the turns repeat.")
def five_apart(rng, harder):
    """The shortcut: the token 5 places round the crown is turned exactly like the filled-in one."""
    t = CONTEST if not harder else [1] + rng.sample([2, 3, 4, 5], 4)
    p = make(rng, t, 1, 5)                       # one placed token: the shortcut is clearest
    name = rng.choice(NAMES)
    turns = {j: p["turns_all"][j] for j in p["group"]}
    fig = row([token_pic(t), crown_pic(t, turns, {(p["xj"], p["xm"]): "X"})], gap=14)
    words = "One token has"
    text = (f"{name} wants to build a crown using 10 copies of the token on the left. When two tokens share a "
            f"side, the numbers on that side match. {words} already been placed."
            f"\n\nWhich number goes in the triangle marked with an X?")
    step = 1 if (p["xj"] - p["near"]) % N <= N // 2 else -1
    wrong = {value(t, p["turns_all"][(p["xj"] - step) % N], p["xm"]): "count 4 tokens round instead of 5",
             value(t, p["turns_all"][(p["xj"] + step) % N], p["xm"]): "count 6 tokens round instead of 5"}
    choices, ai = fixed_options(p["ans"], wrong)
    sol = solution(p, t, "")
    sols = solve(t, turns, {})
    got = {value(t, s[p["xj"]], p["xm"]) for s in sols}
    scene = animate_crown(t, p)
    return Question(animation=scene, text=text, figure=fig, choices=choices, answer=ai, solution=sol, difficulty=2,
                    check=lambda i: got == {i + 1})

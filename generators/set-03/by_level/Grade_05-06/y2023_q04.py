"""2023 Q4 (Canada, Grade 5-6) - which cube can you fold from this net?

Original: Rosalinde folds the net shown below to form a cube. Which of the following five cubes can she
get from this net?
Net: a row of four squares (yellow with a kangaroo, then three green), one yellow square with a kangaroo
above the first green square and one blue square with a kangaroo below it. Options: five cubes showing
three faces each. The kangaroos on the two yellow squares lie on their side, the one on the blue square
stands upright.  Answer: B (green on top, the yellow left square with its kangaroo upside down, blue on
the right with its kangaroo upright). Answer B is from the answer key; the parent confirmed it.

Core skill: picture a net folded up. Two traps: faces that are opposite each other (one square apart in a
straight row) can never be seen together, and a picture keeps pointing at the same neighbour when its
square folds up, so it can look turned round on the cube. Kids check the colours and forget the pictures,
or they turn the pictures the wrong way.

Our nets use colours and arrows (an arrow shows which way a picture points). The answer is found by
turning the folded cube every way it can turn; `check` re-solves each option by rolling a die along the
net (kangaroo.cubenet.possible).

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from kangaroo import Question, anim, variant
from kangaroo import cubenet as cn
from kangaroo.choices import Choices, text_choices

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q4",
    "skill": "Fold the net in your head: find the faces that are opposite each other, then check that each "
             "arrow still points at the same neighbour as in the net",
    "topics": ["spatial", "geometry"],
    "keywords": ["cube net", "folding a cube", "opposite faces"],
    "sticker": ("🥡", "Net folder"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "aligned", "aligned"),
    "version": 2,
}

NAMES = ["Rosalinde", "Mia", "Tom", "Ella", "Sam", "Nina", "Omar", "Leo", "Zoe", "Ben"]
SIX = list(cn.COLOURS)                  # six different colours
POS = {cn.TOP: "at the top", cn.LEFT: "on the left", cn.RIGHT: "on the right"}
LETTERS = "ABCDE"


# ---------------------------------------------------------------- the animation (practice website)
FOLDED = dict(x=2.5, y=2.0, fold=1)
LOOK = dict(az=45, el=35.26)                    # from where draw_cube looks


def _scene():
    return anim.Scene(5, 4, scale=76, margin=14)


def animate_opposite(net, start, col, other):
    """The asked face stays on top; the one that ends up at the bottom is the answer."""
    sc = _scene()
    half = ((1, 0, 0), (0, -1, 0), (0, 0, -1))          # upside down
    fr = cn.frames(list(net))[start]
    top = tuple(fr[k] for k in (1, 2, 0))               # turns the cube so that the asked face is on top
    n = cn.animated(sc, net, root=start, views=[cn._matmul(half, top)])
    sc.step(f"Keep the {col} face on top and fold all the others down.")
    sc.step("The squares around it become the sides, and the last one closes the bottom.",
            [anim.move(n, **LOOK)], [anim.move(n, **FOLDED)], ms=1900)
    sc.step(f"The {col} face is on top. What is on the bottom? Turn the cube upside down.", [anim.move(n, turn=1)], ms=1900)
    sc.step(f"The {other} face is opposite the {col} face.")
    return sc.data


def _pairs(net):
    opp, done, out = cn.opposite_cells(net), set(), []
    for c in net:
        if c not in done:
            done |= {c, opp[c]}
            out.append(f"{net[c][0]} and {net[opp[c]][0]}")
    return ", ".join(out)


def animate_views(net, ms, end):
    """Fold the net and turn the cube so that it looks like the pictures ms (rotations), one after the other."""
    sc = _scene()
    n = cn.animated(sc, net, views=ms)
    arrows = any(a for _, a in net.values())
    sc.step(f"Opposite faces are never seen together. Here they are: {_pairs(net)}.")
    sc.step("Fold the net up." + (" Watch where every arrow points: it keeps pointing at the same neighbour." if arrows else ""),
            [anim.move(n, **LOOK)], [anim.move(n, **FOLDED)], ms=1900)
    for k in range(len(ms)):
        sc.step("Turn the cube to look at other faces." if k == 0 else "Turn it again: the same cube from another side.",
                [anim.move(n, turn=k + 1)], ms=1700)
    sc.step(end)
    return sc.data


# ---------------------------------------------------------------- building nets
def shape(rng, harder):
    """1-4-1 nets (like the contest) normally; with harder=True any of the 11 nets."""
    return list(rng.choice(cn.NETS if harder else cn.ROW_NETS))


def six_colour_net(rng, harder, arrows=0):
    cells = shape(rng, harder)
    cols = rng.sample(SIX, 6)
    marked = set(rng.sample(range(6), arrows))
    return {c: (cols[k], rng.choice(cn.DIRS) if k in marked else None) for k, c in enumerate(cells)}


def contest_net(rng, harder):
    """Like the contest: three plain faces of one colour, two marked faces of a second colour and one marked
    face of a third colour."""
    cells = shape(rng, harder)
    plain, two, one = rng.sample(["green", "yellow", "blue", "red"], 3)
    faces = [(plain, None)] * 3 + [(two, rng.choice(cn.DIRS)), (two, rng.choice(cn.DIRS)),
                                    (one, rng.choice(cn.DIRS))]
    rng.shuffle(faces)
    return dict(zip(cells, faces))


def all_views(cube):
    return {cn.key(cn.view(cube, m)) for m in cn.ROTATIONS}


def colour_views(cube):
    return {tuple(f[0] for f in k) for k in all_views(cube)}


def neighbours_ok(cube, c1, c2):
    """Is there a face of colour c1 next to a face of colour c2?"""
    return any(cube[a][0] == c1 and cube[b][0] == c2 for a in cube for b in cube
               if sum(x * y for x, y in zip(a, b)) == 0)


def right_view(rng, cube, min_arrows=0):
    ms = [m for m in cn.ROTATIONS if sum(f[1] is not None for f in cn.view(cube, m).values()) >= min_arrows]
    m = rng.choice(ms)
    return m, cn.view(cube, m)


# ---------------------------------------------------------------- wrong cubes
def face_name(v, n):
    return f"the {v[n][0]} face {POS[n]}"


def wrong_cubes(cube, m, v, distinct):
    """Impossible cubes made from the right one, each (view, kind, mistake label, why it is wrong)."""
    views = all_views(cube)
    cviews = colour_views(cube)
    turned = {cn.apply(m, n): f for n, f in cube.items()}
    out = []
    # 1. two opposite faces seen together
    for n in cn.VISIBLE:
        for n2 in cn.VISIBLE:
            if n2 == n:
                continue
            col, a = turned[tuple(-x for x in n2)]
            if a is not None and sum(x * y for x, y in zip(a, n)) != 0:
                a = n2                      # the arrow must lie flat on its new face
            w = {**v, n: (col, a)}
            c2 = v[n2][0]
            if tuple(f[0] for f in cn.key(w)) in cviews or neighbours_ok(cube, col, c2):
                continue
            if col == c2:
                lab = f"put the two {col} faces next to each other, but they are opposite"
                why = f"shows both {col} faces, but they are opposite each other"
            else:
                lab = f"put the {col} face next to the {c2} face, but they are opposite"
                why = f"shows the {col} and the {c2} faces together, but they are opposite each other"
            out.append((w, "opposite", lab, why))
    # 2. an arrow turned the wrong way
    for n in cn.VISIBLE:
        if v[n][1] is None:
            continue
        for q in (1, 2, 3):
            w = cn.turn_arrow(v, n, q)
            if distinct:
                aim = turned[w[n][1]][0]
                was = turned[v[n][1]][0]
                lab = f"let the arrow on the {v[n][0]} face point at the {aim} face instead of the {was} face"
                why = (f"has the arrow on {face_name(v, n)} pointing at the {aim} face, "
                       f"but after folding it points at the {was} face")
            else:
                lab = f"forget how the arrow on the {v[n][0]} face turns when its square folds up"
                why = f"has the arrow on {face_name(v, n)} pointing the wrong way"
            out.append((w, "turned", lab, why))
    # 3. the mirror image
    w = cn.mirror(v)
    out.append((w, "mirror", "pick the mirror image of the right cube",
                "is a mirror image: its left and right faces have swapped places"))
    seen, keep = {cn.key(v)}, []
    for w, kind, lab, why in out:
        k = cn.key(w)
        if k not in seen and k not in views:
            seen.add(k)
            keep.append((w, kind, lab, why))
    return keep


def pick(rng, cands, wants):
    """4 wrong cubes: first one of each kind in `wants` (in order), then any others."""
    rng.shuffle(cands)
    cands.sort(key=lambda c: c[1] == "turned" and c[3].endswith("the wrong way"))  # named arrow mistakes first
    chosen = []
    for kind in wants:     # a mistake not used yet, if there is one
        fresh = [c for c in cands if c[1] == kind and c not in chosen and c[2] not in {x[2] for x in chosen}]
        c = next(iter(fresh), None) or next((c for c in cands if c[1] == kind and c not in chosen), None)
        if c:
            chosen.append(c)
    chosen += [c for c in cands if c not in chosen][:4 - len(chosen)]
    if len(chosen) < 4:
        raise ValueError("not enough wrong cubes")
    return chosen[:4]


def arrow_story(cube, m, v):
    """Why the right cube works: where each visible arrow points."""
    turned = {cn.apply(m, n): f for n, f in cube.items()}
    parts = [f"the arrow on {face_name(v, n)} points at the {turned[v[n][1]][0]} face"
             for n in cn.VISIBLE if v[n][1] is not None]
    if not parts:
        return "no two of its faces are opposite each other"
    return "no two of its faces are opposite each other, and " + and_list(parts) + ", just as in the folded net"


def and_list(xs):
    return ", ".join(xs[:-1]) + " and " + xs[-1] if len(xs) > 1 else xs[0]


def which_cube(rng, net, wants, min_arrows, distinct, name=None):
    """The contest question: which cube can you get? Built until 4 good wrong cubes exist."""
    cube = cn.fold(net)
    m, v = right_view(rng, cube, min_arrows)
    cands = wrong_cubes(cube, m, v, distinct)
    wrong = pick(rng, cands, wants)
    opts = [(v, None, None, None)] + wrong
    rng.shuffle(opts)
    ai = next(i for i, o in enumerate(opts) if o[1] is None)
    name = name or rng.choice(NAMES)
    text = f"{name} folds the net below to make a cube.\n\nWhich of the five cubes can {name} get from this net?"
    lines = [f"Cube {LETTERS[i]} {o[3]}." for i, o in enumerate(opts) if i != ai]
    good = f"Cube {LETTERS[ai]} works"
    story = arrow_story(cube, m, v)
    sol = " ".join(lines) + " " + good + f": {story}."
    return Question(text=text, figure=cn.draw_net(net),
                    choices=Choices([f"cube {L}" for L in LETTERS], {i: o[2] for i, o in enumerate(opts) if i != ai}),
                    choice_figures=[cn.draw_cube(o[0]) for o in opts], answer=ai, solution=sol,
                    check=lambda i: cn.possible(net, opts[i][0]),
                    animation=animate_views(net, [m], f"One cube from this net: {v[cn.TOP][0]} on top, {v[cn.LEFT][0]} on "
                                            f"the left, {v[cn.RIGHT][0]} on the right."))


def retry(fn, rng, tries=200):
    for _ in range(tries):
        try:
            return fn()
        except ValueError:
            continue
    raise RuntimeError("no question found")


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="Find the pairs of opposite faces first: two opposite faces can never be seen together on one cube.")
def colour_cube(rng, harder):
    """Six colours, no arrows: every wrong cube shows two opposite faces together."""
    return retry(lambda: which_cube(rng, six_colour_net(rng, harder), ["opposite"] * 4, 0, True), rng)


@variant(difficulty=1,
         key_idea="Fold the net in your head around one square: the squares that end up touching it are its "
                  "neighbours, and the one face left over is opposite.")
def opposite_colour(rng, harder):
    """Which colour ends up opposite a given colour?"""
    net = six_colour_net(rng, harder)
    opp = cn.opposite_cells(net)
    cells = list(net)
    start = rng.choice(cells)
    col, other = net[start][0], net[opp[start]][0]
    touching = {(start[0] + d[0], start[1] + d[1]) for d in cn.DIRS}
    wrong = []
    for c in cells:
        if c in (start, opp[start]):
            continue
        if c in touching:
            wrong.append((net[c][0], f"pick a square that touches the {col} square in the net"))
        else:
            wrong.append((net[c][0], f"pick a face that ends up next to the {col} face"))
    choices, ai = text_choices(other, wrong, rng)
    name = rng.choice(NAMES)
    text = (f"{name} folds the net below to make a cube.\n\n"
            f"Which colour is on the face opposite the {col} face?")
    sol = (f"Fold around the {col} square: the squares next to it after folding are "
           + and_list([net[c][0] for c in cells if c not in (start, opp[start])])
           + f". The only one left over, {other}, ends up opposite the {col} face.")
    die = cn.rolled(net)

    def check(i):   # roll a die along the net: the face opposite the one with this colour
        n = next(k for k, f in die.items() if f[0] == col)
        return die[tuple(-x for x in n)][0] == choices[i]
    return Question(text=text, figure=cn.draw_net(net), choices=choices, answer=ai, solution=sol, check=check,
                    animation=animate_opposite(net, start, col, other))


@variant(difficulty=2, rungs=("easier", "easier"),
         key_idea="See which square the arrow points at in the net: on the cube it still points at that face.")
def one_arrow(rng, harder):
    """Six colours, one arrow: the colours are right on most cubes, only the arrow decides."""
    return retry(lambda: which_cube(rng, six_colour_net(rng, harder, arrows=1),
                                    ["turned", "turned", "turned", "mirror"], 1, True), rng)


@variant(difficulty=2,
         key_idea="First rule out cubes that show two opposite faces, then check that every arrow still points "
                  "at the same neighbour as in the net.")
def contest_cube(rng, harder):
    """Like the contest: three plain faces of one colour and three faces with arrows, in two colours."""
    return retry(lambda: which_cube(rng, contest_net(rng, harder), ["opposite", "mirror", "turned", "turned"],
                                    2, False), rng)


@variant(difficulty=3,
         key_idea="Check the colours first (opposite faces are never seen together), then check where each arrow points.")
def arrows_cube(rng, harder):
    """Six colours, three of them with arrows."""
    return retry(lambda: which_cube(rng, six_colour_net(rng, harder, arrows=3),
                                    ["opposite", "mirror", "turned", "turned"], 2, True), rng)


@variant(difficulty=3,
         key_idea="Check every cube, colours first and then the arrows: the one that fails a check is the answer.")
def not_cube(rng, harder):
    """Turned round: four cubes can be made, one cannot."""
    def build():
        net = six_colour_net(rng, False, arrows=3 if harder else 2)
        cube = cn.fold(net)
        rights, seen = [], set()
        ms = list(cn.ROTATIONS)
        rng.shuffle(ms)
        for m in ms:
            v = cn.view(cube, m)
            if cn.key(v) not in seen and sum(f[1] is not None for f in v.values()) >= 1:
                seen.add(cn.key(v))
                rights.append((m, v))
        rights = rights[:4]
        m, v = rng.choice(rights)
        bad = rng.choice(wrong_cubes(cube, m, v, True))
        return net, cube, rights, bad
    net, cube, rights, bad = retry(build, rng)
    opts = [(v, None) for _, v in rights] + [(bad[0], bad)]
    rng.shuffle(opts)
    ai = next(i for i, o in enumerate(opts) if o[1] is not None)
    name = rng.choice(NAMES)
    text = (f"{name} folds the net below to make a cube.\n\n"
            f"Which of the five cubes can {name} <b>not</b> get from this net?")
    sol = (f"Cube {LETTERS[ai]} {bad[3]}. The other four cubes are the same cube turned round: in each of them "
           f"no two opposite faces are seen together and every arrow points at the same neighbour as in the net.")
    labels = {i: "miss that this cube can be made: it is the folded net turned round" for i in range(5) if i != ai}
    return Question(text=text, figure=cn.draw_net(net), choices=Choices([f"cube {L}" for L in LETTERS], labels),
                    choice_figures=[cn.draw_cube(o[0]) for o in opts], answer=ai, solution=sol,
                    check=lambda i: not cn.possible(net, opts[i][0]),
                    animation=animate_views(net, [m for m, _ in rights], f"The impossible cube {bad[3]}."))

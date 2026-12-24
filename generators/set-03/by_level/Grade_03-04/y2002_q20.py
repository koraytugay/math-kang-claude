"""2002 Q20 - cubes left over when a tunnel is rebuilt into a pyramid.

Original: Robert made a tunnel using identical cubes (fig.1: a 5 x 5 frame with a
3 x 3 hole, 4 cubes long). He rearranged it into a complete pyramid (fig.2: a
5 x 5 layer, a 3 x 3 block two cubes high, a tower of 3). How many cubes from the
tunnel did he not use?  Tunnel 16 x 4 = 64, pyramid 25 + 18 + 3 = 46.
Answer: D (18).

Core skill: counting cubes in a 3-D building, including the ones you cannot see -
count one slice (a face or a layer), then multiply by how many slices there are.
Children count only the visible faces, forget the hidden middle of a layer, or
miscount the depth.
"""
from kangaroo import Question, anim, numeric_choices, value_check, variant
from kangaroo.cubeanim import BLUE, RED, WHITE, YELLOW, slab
from kangaroo.cubes import DX, DY, draw_cubes, step_pyramid, tunnel
from kangaroo.figures import Fig, column, row

META = {
    "source": "set-03/by_level/Grade_03-04/2002 Q20",
    "skill": "Counting cubes in a 3-D building, hidden ones included (slice x number of slices)",
    "topics": ["counting", "spatial", "geometry"],
    "keywords": ["cube counting", "cube buildings"],
    "sticker": ("🏢", "Cube builder"),   # earned when this skill is solid (website)
    "version": 5,
}

NAMES = ["Robert", "Mia", "Leo", "Sara", "Tom", "Nina"]


def _box_volume(cells):
    """Cubes in the smallest solid block around the drawn cells."""
    vol = 1
    for k in range(3):
        vol *= max(c[k] for c in cells) - min(c[k] for c in cells) + 1
    return vol


def _label(drawing, text):
    f = Fig(4, 1, scale=12, margin=0)
    f.text(2, 0.5, text, size=11)
    return column([drawing, f.drawing()], gap=2)


def _tunnel(rng, harder):
    """(n, depth, cells, front) for a random tunnel."""
    n = rng.choice([5, 6] if harder else [4, 5])
    depth = rng.randint(3, 5) if harder else rng.randint(2, 4)
    cells = tunnel(n, depth)
    return n, depth, cells, len(cells) // depth


def _pyramid(rng, harder, base=None):
    """Bottom-up layers [(side, height)], sides dropping by 2, ending in a 1 x 1 or 2 x 2 top."""
    base = base or rng.choice([5, 6, 7] if harder else [4, 5])
    layers, side = [], base
    while side >= 1:
        h = rng.choice([1, 1, 2]) if side > 2 else rng.randint(1, 3)
        layers.append((side, h))
        side -= 2
    if len(layers) > 1:
        layers[0] = (layers[0][0], 1)       # a one-cube-thick base, like the original
    return layers


def _visible(n, depth, front):
    """Cubes you can count in the picture: the front, plus the top row and right column going back."""
    return front + (2 * n - 1) * (depth - 1)


def _pyr_sum(layers):
    return " + ".join(f"{s} × {s}" + (f" × {h}" if h > 1 else "") for s, h in layers)


def _pyr_mistakes(layers):
    """Pyramid counts from typical errors."""
    total = sum(s * s * h for s, h in layers)
    return [(sum(s * h for s, h in layers), "count only the front row of each pyramid layer"),
            (sum(s * s for s, h in layers), "count each pyramid layer once, even the tall ones"),
            (layers[0][0] ** 2 + sum(s * h for s, h in layers[1:]), "count only the front row of the pyramid layers above the bottom"),
            (total - layers[0][0] ** 2 + layers[0][0], "count only the front row of the pyramid's bottom layer")]


# ---------------------------------------------------------------- the animation (practice website)
def _slice(n, y):
    return {(x, y, z) for x in range(n) for z in range(n) if x in (0, n - 1) or z in (0, n - 1)}


class Yard:
    """A tunnel on the left and a pyramid on the right (or only one of them) that can be taken apart."""
    PULL = 1.1                                        # how far the slices of the tunnel move apart

    def __init__(self, n=0, depth=0, layers=(), more=0, fill=False):
        """more: so many slices are added at the back later; fill: red cubes for the hole."""
        self.n, self.depth, self.layers, self.more = n, depth, layers, more
        base = layers[0][0] if layers else 0
        w1 = n + (depth + more - 1) * (DX + self.PULL) + DX if n else 0
        h1 = n + (depth + more) * DY if n else 0
        w2, h2 = base + DX * base, sum(h for _, h in layers) + DY * base + 0.8 * max(0, len(layers) - 1)
        gap = 1 if n and layers else 0
        W, H = w1 + gap + w2, max(h1, h2)
        self.sc = sc = anim.Scene(W, H, scale=min(40, 460 / W, 330 / H), margin=8)
        for y in range(depth + more - 1, -1, -1):
            sc.actor(f"s{y}", slab(_slice(n, y), WHITE if y < depth else BLUE), o=1 if y < depth else 0)
            if fill:
                sc.actor(f"f{y}", slab({(x, y, z) for x in range(1, n - 1) for z in range(1, n - 1)}, RED), o=0)
        z = 0
        for i, (side, h) in enumerate(layers):
            off = (base - side) // 2
            sc.actor(f"l{i}", slab({(off + x, off + y, z + k) for x in range(side) for y in range(side) for k in range(h)},
                                   [WHITE, YELLOW][i % 2]), x=w1 + gap)
            z += h
        self.front = n * n - (n - 2) ** 2

    def pull(self, first=0, last=None):
        return [anim.move([f"s{y}"], x=y * self.PULL) for y in range(first, last or self.depth)]

    def show_tunnel(self):
        n, f = self.n, self.front
        self.sc.step(f"Look at one slice of the tunnel, the front: {n} × {n} without the hole {n - 2} × {n - 2}. "
                     f"{n * n} - {(n - 2) ** 2} = {f} cubes.", [anim.move([f"s{y}" for y in range(1, self.depth)], o=0.15)])
        self.sc.step(f"Pull the slices apart: there are {self.depth}, all the same.", [anim.move([f"s{y}" for y in range(self.depth)], o=1)],
                     self.pull(), ms=1200)
        self.sc.step(f"{self.depth} slices with {f} cubes: {self.depth} × {f} = {self.depth * f} cubes.")
        return self.depth * f

    def show_pyramid(self):
        if len(self.layers) > 1:
            self.sc.step("Lift the layers of the pyramid: every layer is a full square, also where you cannot see it.",
                         [anim.move([f"l{i}"], by=(0, 0.8 * i)) for i in range(1, len(self.layers))], ms=1200)
        sums = []
        for i, (side, h) in enumerate(self.layers):
            sums.append(side * side * h)
            self.sc.step(f"{'The bottom layer' if i == 0 else 'The next part'}: {side} × {side}"
                         + (f", and it is {h} high: {side * side} × {h}" if h > 1 else "") + f" = {sums[-1]} cubes.",
                         [anim.move([f"l{j}" for j in range(len(self.layers)) if j != i], o=0.2), anim.move(f"l{i}", o=1)])
        self.sc.step(f"The whole pyramid: {' + '.join(map(str, sums))} = {sum(sums)} cubes." if len(sums) > 1 else
                     f"The whole pyramid has {sums[0]} cubes.", [anim.move([f"l{j}" for j in range(len(self.layers))], o=1)])
        return sum(sums)


def animate_tunnel(n, depth):
    y = Yard(n, depth)
    y.show_tunnel()
    return y.sc.data


def animate_pyramid(layers):
    y = Yard(layers=layers)
    y.show_pyramid()
    return y.sc.data


def animate_both(n, depth, layers, end):
    y = Yard(n, depth, layers)
    y.show_tunnel()
    y.show_pyramid()
    y.sc.step(end)
    return y.sc.data


def animate_hole(n, depth):
    y = Yard(n, depth, fill=True)
    hole = (n - 2) ** 2
    y.sc.step(f"Pull the slices of the tunnel apart. There are {depth}.", y.pull(), ms=1200)
    for k in range(depth):
        y.sc.step(f"Fill the hole of {'the first' if k == 0 else 'the next'} slice with red cubes: {n - 2} × {n - 2} = {hole}. "
                  f"That makes {hole * (k + 1)}.", [anim.move(f"f{k}", x=k * y.PULL, o=1)])
    y.sc.step(f"{depth} slices with {hole} red cubes: {depth} × {hole} = {depth * hole}.",
              [anim.move([f"s{k}", f"f{k}"], x=0) for k in range(depth)])
    return y.sc.data


def animate_longer(n, depth, extra, ask_more):
    y = Yard(n, depth, more=extra)
    f = y.front
    y.sc.step(f"Look at one slice of the tunnel, the front: {n} × {n} without the hole {n - 2} × {n - 2}. "
              f"{n * n} - {(n - 2) ** 2} = {f} cubes.", [anim.move([f"s{k}" for k in range(1, depth)], o=0.15)])
    y.sc.step(f"Pull the slices apart: there are {depth}, all the same.", [anim.move([f"s{k}" for k in range(depth)], o=1)], y.pull())
    for k in range(depth, depth + extra):
        y.sc.step(f"Add a new slice at the back (blue). Now the tunnel is {k + 1} long.", [anim.move(f"s{k}", x=k * y.PULL, o=1)])
    y.sc.step(f"{extra} new slices with {f} cubes: {extra} × {f} = {extra * f}." if ask_more else
              f"{depth + extra} slices with {f} cubes: {depth + extra} × {f} = {(depth + extra) * f}.")
    return y.sc.data


@variant(difficulty=1,
         key_idea="Count the cubes in one slice, the front, then multiply by how many slices there are going back.")
def count_tunnel(rng, harder):
    """How many cubes is the tunnel made of?"""
    n, depth, cells, front = _tunnel(rng, harder)
    name = rng.choice(NAMES)
    fig = draw_cubes(cells, scale=14 if n <= 5 else 12)
    total = front * depth
    text = (f"{name} built this tunnel out of identical cubes. The hole goes straight through "
            f"from the front to the back.")
    after = "How many cubes did " + name + " use?"
    sol = (f"The front has {n} × {n} − {n-2} × {n-2} = {front} cubes. The tunnel is {depth} cubes long, "
           f"so {front} × {depth} = {total}.")
    mistakes = [(n * n * depth, "forget the hole"), (front, "count only the front"),
                (front * (depth - 1), "count one slice too few"), (front * (depth + 1), "count one slice too many"),
                (_visible(n, depth, front), "count only the cubes you can see"),
                (n * 4 * depth, "count the corner cubes of each slice twice")]
    choices, ai = numeric_choices(total, mistakes, rng, lo=1)
    scene = animate_tunnel(n, depth)
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, len(set(cells))))


@variant(difficulty=1,
         key_idea="Count each building in slices or layers, the hidden cubes too, then compare the two totals.")
def tunnel_to_pyramid(rng, harder):
    """The original: tunnel taken apart, pyramid built, how many cubes are left over?"""
    for _ in range(200):
        n, depth, cells, front = _tunnel(rng, harder)
        layers = _pyramid(rng, harder)
        t = front * depth
        p = sum(s * s * h for s, h in layers)
        if 4 <= t - p <= 40:
            break
    else:
        raise RuntimeError("no tunnel/pyramid pair found")
    name = rng.choice(NAMES)
    fig = row([_label(draw_cubes(cells, scale=11), "fig. 1"),
               _label(draw_cubes(step_pyramid(layers), scale=11), "fig. 2")], gap=26)
    ans = t - p
    text = (f"{name} made a tunnel out of identical cubes (fig. 1). Then {name} took it apart and "
            f"built a complete pyramid (fig. 2) with some of the cubes. Nothing is hollow inside.")
    after = f"How many cubes from the tunnel were <b>not</b> used for the pyramid?"
    sol = (f"Tunnel: {front} cubes in the front, {depth} long: {front} × {depth} = {t}. "
           f"Pyramid: {_pyr_sum(layers)} = {p}. Left over: {t} − {p} = {ans}.")
    mistakes = [(t - m, why) for m, why in _pyr_mistakes(layers)] + [
        (ans + front, "count one slice of the tunnel too many"), (ans - front, "count one slice of the tunnel too few"),
        (t, "give all the cubes of the tunnel"), (p, "give the cubes of the pyramid"),
        (n * n * depth - p, "forget the hole in the tunnel")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_both(n, depth, layers, f"The tunnel had {t} cubes, the pyramid needs {p}. Left over: {t} - {p} = {ans}.")
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, len(set(cells)) - len(set(step_pyramid(layers)))))


@variant(difficulty=2,
         key_idea="Count layer by layer from the bottom: each layer is a full square, even the part you cannot see.")
def count_pyramid(rng, harder):
    """Count a step pyramid - most of its cubes are hidden."""
    layers = _pyramid(rng, harder)
    name = rng.choice(NAMES)
    fig = draw_cubes(step_pyramid(layers), scale=11)
    total = sum(s * s * h for s, h in layers)
    text = (f"{name} built this pyramid out of identical cubes. Every layer is a full square, "
            f"with no holes hidden inside.")
    after = "How many cubes are in the pyramid?"
    sol = (f"Count layer by layer, from the bottom: {_pyr_sum(layers)} = {total}.")
    choices, ai = numeric_choices(total, _pyr_mistakes(layers) + [
        (total - layers[0][0] ** 2 * layers[0][1], "forget the bottom layer"),
        (total - layers[-1][0] ** 2 * layers[-1][1], "forget the top")], rng, lo=1)
    scene = animate_pyramid(layers)
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, len(set(step_pyramid(layers)))))


@variant(difficulty=2,
         key_idea="The hole is a block of its own: count its front, then multiply by how far back it goes.")
def fill_the_hole(rng, harder):
    """How many cubes are needed to fill the tunnel and make a solid block?"""
    n, depth, cells, front = _tunnel(rng, harder)
    name = rng.choice(NAMES)
    fig = draw_cubes(cells, scale=14 if n <= 5 else 12)
    hole = (n - 2) * (n - 2)
    ans = hole * depth
    text = (f"{name} built this tunnel out of identical cubes. The hole goes straight through "
            f"from the front to the back. {name} wants to fill the hole completely, "
            f"so that the tunnel becomes one solid block.")
    after = "How many more cubes are needed?"
    sol = (f"The hole is {n-2} × {n-2} = {hole} cubes in the front and goes {depth} cubes back: "
           f"{hole} × {depth} = {ans}.")
    mistakes = [(hole, "fill only the front of the hole"), (hole * (depth - 1), "count one slice too few"),
                (hole * (depth + 1), "count one slice too many"), (n * n * depth, "count the whole block, not just the hole"),
                (front * depth, "count the cubes of the tunnel instead of the hole"),
                ((n - 2) * depth, "fill only one row of the hole")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_hole(n, depth)
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, _box_volume(cells) - len(set(cells))))


@variant(difficulty=3,
         key_idea="Count each building in slices or layers, the hidden cubes too, then compare the two totals.")
def not_enough(rng, harder):
    """Reverse: the pyramid needs more cubes than the tunnel has."""
    for _ in range(200):
        n, depth, cells, front = _tunnel(rng, harder)
        layers = _pyramid(rng, harder, base=rng.choice([5, 6, 7]))
        t = front * depth
        p = sum(s * s * h for s, h in layers)
        if 3 <= p - t <= 40:
            break
    else:
        raise RuntimeError("no tunnel/pyramid pair found")
    name = rng.choice(NAMES)
    fig = row([_label(draw_cubes(cells, scale=10), "tunnel"),
               _label(draw_cubes(step_pyramid(layers), scale=10), "pyramid")], gap=26)
    ans = p - t
    text = (f"{name} has the tunnel on the left. {name} takes it apart to build the pyramid on the "
            f"right, but there are not enough cubes. Nothing is hollow inside the pyramid.")
    after = "How many more cubes does " + name + " need?"
    sol = (f"Tunnel: {front} × {depth} = {t} cubes. Pyramid: {_pyr_sum(layers)} = {p}. "
           f"Missing: {p} − {t} = {ans}.")
    mistakes = [(m - t, why) for m, why in _pyr_mistakes(layers)] + [
        (ans + front, "count one slice of the tunnel too few"), (ans - front, "count one slice of the tunnel too many"),
        (p - front, "count only the front of the tunnel"), (p, "give the cubes of the pyramid"),
        (p - n * n * depth, "forget the hole in the tunnel")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_both(n, depth, layers, f"The pyramid needs {p} cubes, but the tunnel has only {t}. Missing: {p} - {t} = {ans}.")
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, len(set(step_pyramid(layers))) - len(set(cells))))


@variant(difficulty=3,
         key_idea="Every slice of the tunnel has the same number of cubes, so count one slice and multiply by the slices you need.")
def longer_tunnel(rng, harder):
    """The tunnel is made longer with the same front - how many cubes in total now?"""
    n, depth, cells, front = _tunnel(rng, harder)
    extra = rng.randint(2, 4)
    name = rng.choice(NAMES)
    fig = draw_cubes(cells, scale=14 if n <= 5 else 12)
    new = depth + extra
    ask_more = rng.random() < 0.5
    ans = front * extra if ask_more else front * new
    text = (f"{name}'s tunnel is {depth} cubes long. The hole goes straight through. "
            f"{name} makes it longer by adding more cubes at the back in the same pattern, until "
            f"it is {new} cubes long.")
    after = ("How many cubes does " + name + " have to add?" if ask_more else
             "How many cubes are in the long tunnel?")
    sol = (f"Each slice of the tunnel has {n} × {n} − {n-2} × {n-2} = {front} cubes. "
           + (f"{extra} new slices: {front} × {extra} = {ans}." if ask_more else
              f"{new} slices: {front} × {new} = {ans}."))
    mistakes = ([(n * n * extra, "forget the hole"), (front * new, "give the whole long tunnel"),
                 (front * (extra + 1), "count one slice too many"), (front * (extra - 1), "count one slice too few"),
                 (front * depth, "give the old tunnel")]
                if ask_more else
                [(n * n * new, "forget the hole"), (front * depth, "give the old tunnel"),
                 (front * extra, "give only the new part"), (front * depth + extra, f"add {extra} cubes instead of {extra} slices"),
                 (front * (new + 1), "count one slice too many"), (front * (new - 1), "count one slice too few")])
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    long_cells = len(set(tunnel(n, new)))
    scene = animate_longer(n, depth, extra, ask_more)
    return Question(text=text, animation=scene,
                    figure=fig, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, long_cells - len(set(cells)) if ask_more else long_cells))

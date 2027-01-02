"""2007 Q14 - how many more cubes fit into the aquarium?

Original: Daniella has a cube-shaped aquarium with edges 3 dm. She has put some
cubes with edges 1 dm inside (10 of them, some hidden behind others, see the
picture). At most how many more such cubes can she put in?
A 9  B 13  C 17  D 21  E 27.  The aquarium holds 3 x 3 x 3 = 27; 27 - 10 = 17.
Answer: C.

Core skill: the space in a box is length x width x height cubes; the cubes
already inside must be counted including the hidden ones (every cube stands on
the floor or on another cube), then subtract.
"""
from kangaroo import Question, numeric_choices, value_check, variant
from kangaroo.cubes import draw_cubes
from kangaroo.cubestack import Box, cells_of, empty_places, heights, hidden

META = {
    "source": "set-03/by_level/Grade_03-04/2007 Q14",
    "skill": "Space in a box = length × width × height; count hidden cubes; subtract",
    "topics": ["counting", "spatial", "geometry"],
    "keywords": ["cube counting", "box volume"],
    "sticker": ("📦", "Box filler"),   # earned when this skill is solid (website)
    "version": 4,
}

NAMES = ["Daniella", "Mia", "Leo", "Sara", "Tom", "Nina"]


def _pic(h, box):
    s = 22 if max(box) <= 3 else 19
    return draw_cubes(cells_of(h), scale=s, box=box)


# ---------------------------------------------------------------- the animation (practice website)
def animate_fill(h, a, b, c, levels, end, count=False):
    s = Box(h, a, b, c)
    s.sc.step("Some cubes are in the glass box already. Every cube stands on the bottom or on another cube.")
    hide = s.count_columns() if count else ()
    if count:
        total, placed = a * b * c, sum(map(sum, h))
        s.sc.step(f"The full box holds {a} × {b} × {c} = {total} cubes. {total} - {placed} = {total - placed}. Let's fill it and check!")
    needs = s.fill(levels, hide)
    ans = sum(needs)
    s.sc.step(end(needs, ans))
    return s.sc.data


def _sum(needs, ans):
    return f"{' + '.join(map(str, needs))} = {ans}" if len(needs) > 1 else str(ans)


def animate_count(h, n):
    s = Box(h, n, n, n)
    s.sc.step("Some cubes are in the glass box. Every cube stands on the bottom or on another cube, so there are hidden ones too.")
    s.count_columns()
    return s.sc.data


@variant(difficulty=1,
         key_idea="The box holds length × width × height cubes; count the cubes inside column by column, hidden ones too, and take them away.")
def how_many_more(rng, harder):
    """The original."""
    n = 4 if harder else 3
    h = heights(rng, n, n, n, (n * n // 2 + 2, n ** 3 // 2))
    placed = sum(map(sum, h))
    ans = n ** 3 - placed
    name = rng.choice(NAMES)
    text = (f"{name} has a glass aquarium shaped like a cube, {n} dm long, {n} dm wide and {n} dm tall. "
            f"{name} has started to put cubes with edges of 1 dm into it, as in the picture. Every cube "
            f"stands on the bottom or on another cube.")
    after = f"At most how many more such cubes can {name} put into the aquarium?"
    sol = (f"The aquarium holds {n} × {n} × {n} = {n ** 3} cubes. There are already {placed} inside "
           f"(count column by column, also the hidden ones). {n ** 3} − {placed} = {ans}.")
    seen = placed - hidden(h)
    cols = sum(1 for col in h for k in col if k)
    mistakes = [(n ** 3 - seen, "forget the hidden cubes"), (placed, "count the cubes inside instead of the empty places"),
                (n ** 3, "forget the cubes already inside"), (n * n - cols, "fill only the bottom layer"),
                (n ** 3 - cols, "count each column as one cube")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_fill(h, n, n, n, n, lambda needs, k: f"Blue cubes: {_sum(needs, k)}. So {k} more cubes fit into the box.", True)
    return Question(text=text, animation=scene,
                    figure=_pic(h, (n, n, n)), after_figure=after, choices=choices,
                    answer=ai, solution=sol,
                    check=value_check(choices, empty_places(h, n, n, n)))


@variant(difficulty=1,
         key_idea="Every cube stands on the bottom or on another cube, so count each column from the bottom, also the hidden cubes.")
def count_inside(rng, harder):
    """How many cubes are inside already? Some are hidden."""
    n = 4 if harder else 3
    h = heights(rng, n, n, n, (6, n ** 3 // 2))
    placed = sum(map(sum, h))
    name = rng.choice(NAMES)
    text = (f"{name} puts cubes into a glass box, as in the picture. Every cube stands on the bottom "
            f"or on another cube.")
    after = "How many cubes are in the box?"
    cols = [n for col in h for n in col if n]
    sol = f"Count each column from the bottom: {' + '.join(map(str, cols))} = {placed}."
    seen = placed - hidden(h)
    mistakes = [(seen, "count only the cubes you can see"), (len(cols), "count each column as one cube"),
                (n * n, "count the places on the bottom"), (n ** 3 - placed, "count the empty places")]
    choices, ai = numeric_choices(placed, mistakes, rng, lo=1)
    scene = animate_count(h, n)
    return Question(text=text, animation=scene,
                    figure=_pic(h, (n, n, n)), after_figure=after, choices=choices,
                    answer=ai, solution=sol,
                    check=value_check(choices, len(cells_of(h))))


@variant(difficulty=2,
         key_idea="The box holds length × width × height cubes; count the cubes inside column by column, hidden ones too, and take them away.")
def long_box(rng, harder):
    """A box that is not a cube."""
    a, b, c = (rng.randint(3, 5), rng.randint(2, 3), rng.randint(2, 3)) if not harder else \
              (rng.randint(4, 5), rng.randint(3, 4), rng.randint(3, 4))
    vol = a * b * c
    h = heights(rng, a, b, c, (4, vol // 2))
    placed = sum(map(sum, h))
    ans = vol - placed
    name = rng.choice(NAMES)
    text = (f"{name}'s box is {a} cubes long, {b} cubes deep and {c} cubes tall. Some cubes are already "
            f"inside, as in the picture. Every cube stands on the bottom or on another cube.")
    after = "How many more cubes fit into the box?"
    sol = f"The box holds {a} × {b} × {c} = {vol} cubes. {placed} are inside, so {vol} − {placed} = {ans} more."
    cols = sum(1 for col in h for k in col if k)
    mistakes = [(vol - (placed - hidden(h)), "forget the hidden cubes"), (vol, "forget the cubes already inside"),
                (a * b - cols, "fill only the bottom layer"), (placed, "count the cubes inside instead of the empty places"),
                (vol - cols, "count each column as one cube")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_fill(h, a, b, c, c, lambda needs, k: f"Blue cubes: {_sum(needs, k)}. So {k} more cubes fit into the box.", True)
    return Question(text=text, animation=scene,
                    figure=_pic(h, (a, b, c)), after_figure=after, choices=choices,
                    answer=ai, solution=sol,
                    check=value_check(choices, empty_places(h, a, b, c)))


@variant(difficulty=2,
         key_idea="Only the places on the bottom count: see how many already have a column standing on them.")
def bottom_layer(rng, harder):
    """How many more cubes to cover the whole bottom?"""
    n = 4 if harder else 3
    h = heights(rng, n, n, n, (5, n ** 3 // 2))
    on_floor = sum(1 for col in h for k in col if k)
    placed = sum(map(sum, h))
    ans = n * n - on_floor
    name = rng.choice(NAMES)
    text = (f"{name} puts cubes into a glass box, as in the picture. Every cube stands on the bottom "
            f"or on another cube. Now {name} wants to cover the whole bottom of the box with one layer of cubes.")
    after = "How many more cubes are needed for that?"
    sol = (f"The bottom has {n} × {n} = {n * n} places. {on_floor} of them already have a column of cubes. "
           f"{n * n} − {on_floor} = {ans}.")
    mistakes = [(n * n - placed if n * n > placed else -1, "take away all the cubes, not only the places they stand on"),
                (n ** 3 - placed, "fill the whole box"), (on_floor, "count the places that are already covered"),
                (n * n, "forget the cubes already there")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=0)
    scene = animate_fill(h, n, n, n, 1, lambda needs, k: f"The bottom is covered now. {k} more {'cube was' if k == 1 else 'cubes were'} needed.")
    return Question(text=text, animation=scene,
                    figure=_pic(h, (n, n, n)), after_figure=after, choices=choices,
                    answer=ai, solution=sol,
                    check=value_check(choices, empty_places(h, n, n, n, levels=1)))


@variant(difficulty=3,
         key_idea="Count only the cubes in the two bottom layers: a tall column counts at most 2.")
def two_layers(rng, harder):
    """How many more cubes until the bottom two layers are full?"""
    n = 4 if harder else 3
    h = heights(rng, n, n, n, (6, n ** 3 // 2))
    low = sum(min(k, 2) for col in h for k in col)
    ans = 2 * n * n - low
    placed = sum(map(sum, h))
    name = rng.choice(NAMES)
    text = (f"{name} puts cubes into a glass box, as in the picture. Every cube stands on the bottom "
            f"or on another cube. {name} wants the two bottom layers to be completely full.")
    after = "How many more cubes are needed for that?"
    sol = (f"Two layers hold 2 × {n} × {n} = {2 * n * n} cubes. In those two layers there are already "
           f"{low} cubes (columns count at most 2 each). {2 * n * n} − {low} = {ans}.")
    cols = sum(1 for col in h for k in col if k)
    mistakes = [(2 * n * n - placed if 2 * n * n > placed else -1, "take away all the cubes, also the ones above the two layers"),
                (n * n - low if n * n > low else -1, "fill only one layer"), (n ** 3 - placed, "fill the whole box"),
                (2 * n * n, "forget the cubes already there"), (2 * n * n - cols, "count each column as one cube")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_fill(h, n, n, n, 2, lambda needs, k: f"Two layers are full now. {_sum(needs, k)} more cubes were needed.")
    return Question(text=text, animation=scene,
                    figure=_pic(h, (n, n, n)), after_figure=after, choices=choices,
                    answer=ai, solution=sol,
                    check=value_check(choices, empty_places(h, n, n, n, levels=2)))

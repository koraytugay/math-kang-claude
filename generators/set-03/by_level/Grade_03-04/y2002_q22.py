"""2002 Q22 - in how many ways can the friends sit?

Original: Four friends go to a restaurant and sit down at a table. John always
sits at the same spot. In how many ways can the friends sit around the table?
A 3  B 4  C 6  D 24  E 25.  John is fixed; the other three fill 3 seats in
3 x 2 x 1 = 6 ways.  Answer: C.

Core skill: counting arrangements systematically - fill the places one at a time
and multiply the number of choices (3, then 2, then 1), and notice when someone
is fixed so they do not count. Children list a few by hand and miss some, or
add instead of multiply.
"""
import math
from itertools import permutations, product

from kangaroo import Fig, Question, anim, numeric_choices, value_check, variant

META = {
    "source": "set-03/by_level/Grade_03-04/2002 Q22",
    "skill": "Counting arrangements: fill places one by one and multiply the choices",
    "topics": ["counting", "logic"],
    "keywords": ["seating arrangements", "counting orders"],
    "sticker": ("💺", "Seat shuffler"),   # earned when this skill is solid (website)
    "version": 4,
}

NAMES = ["John", "Anna", "Ben", "Clara", "David", "Emma", "Felix", "Grace", "Hugo", "Iris"]
WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def _fact(n):
    return math.factorial(n)


def _chain(n):
    """'3 × 2 × 1' for n = 3."""
    return " × ".join(str(k) for k in range(n, 0, -1))


def table_pic(n, fixed_letter, round_table=True):
    """A table with n chairs; the first chair (at the top) is marked with a letter."""
    f = Fig(10, 10, scale=8.5, margin=4)
    if round_table:
        f.circle(5, 5, 3.0, fill=None, width=1.2)
    else:
        f.rect(2, 2, 6, 6)
    for i in range(n):
        a = math.radians(90 - 360 * i / n)
        x, y = 5 + 4.3 * math.cos(a), 5 + 4.3 * math.sin(a)
        f.circle(x, y, 0.75, width=1.0)
        if i == 0:
            f.text(x, y, fixed_letter, size=9)
    return f.drawing()


def count(things, places, ok=lambda arr: True):
    """Answer check: list every arrangement of `things` in `places` seats and count the good ones."""
    return sum(1 for arr in permutations(things, places) if ok(arr))


# ---------------------------------------------------------------- the animation (practice website)
HUES = {"red": "#e8574a", "blue": "#5a94e0", "green": "#5cb56a", "yellow": "#ffdf5e", "white": "#ffffff", "black": "#333333", "orange": "#f5a03c"}
PLACES = ["first", "second", "third", "fourth", "fifth", "sixth"]


def animate_places(things, places, fixed=(), spots=None, words=None, who="children", fills=None, block=None):
    """Fill the places one after the other and multiply the choices.
    things: the labels; places: how many; fixed: {thing: place} that never changes; block: two friends glued together."""
    n, fixed = len(things), dict(fixed)
    spots = spots or [(1.5 * i, 0) for i in range(places)]
    x0, y0 = min(p[0] for p in spots), min(p[1] for p in spots)
    w, h = max(p[0] for p in spots) - x0 + 1.2, max(p[1] for p in spots) - y0 + 1.2
    free = [t for t in things if t not in fixed]
    open_ = [i for i in range(places) if i not in fixed.values()]
    total = math.prod(range(len(free) - len(open_) + 1, len(free) + 1))
    all_ = total * (2 if block else 1)
    listed = [arr for arr in permutations(free, len(open_))] if all_ <= 24 and not fills else []
    lines = []
    for arr in listed:
        row_ = {v: k for k, v in fixed.items()}
        row_.update(zip(open_, arr))
        s = "".join(row_[i] for i in range(places))
        lines += [s] + ([s.replace(block, block[::-1])] if block else [])
    cols = 6 if places < 5 or len(lines) < 7 else 4
    W = max(w, 1.25 * n, 7.5)
    top = 1.5 + 0.7
    low = 0.62 * -(-len(lines) // cols)
    H = low + h + top + 0.3
    sc = anim.Scene(W, H, scale=min(56, 440 / W, 330 / H), margin=8)
    at = [(W / 2 - w / 2 + p[0] - x0 + 0.6, low + 0.7 + p[1] - y0 + 0.6) for p in spots]
    for i, (x, y) in enumerate(at):
        sc.actor(f"p{i}", [anim.rect(-0.55, -0.55, 1.1, 1.1, fill="#ececec", width=1.2)], x=x, y=y)
        if i in open_:
            k = open_.index(i)
            sc.actor(f"k{i}", [anim.text(0, 0, f"{len(free)}" if k == 0 else f"× {len(free) - k}", 19)],
                     x=x if y0 == max(p[1] for p in spots) else x + (1.0 if x >= W / 2 else -1.0), y=y - 0.85 if y0 == max(p[1] for p in spots) else y, o=0)
    for i, t in enumerate(things):
        sc.actor(f"t{i}", [anim.poly(anim.disc(0, 0, 0.5), fill=(fills or {}).get(t, "#cfe3fb"), width=1.3)] + ([] if fills else [anim.text(0, 0, t, 19 if len(t) == 1 else 16)]),
                 x=W / 2 + (i - (n - 1) / 2) * 1.25, y=H - 0.6)
    for i, s in enumerate(lines):
        sc.actor(f"l{i}", [anim.text(0, 0, s, 16)], x=W / 2 + (i % cols - (min(cols, len(lines)) - 1) / 2) * W / cols, y=low - 0.3 - 0.62 * (i // cols), o=0)
    name = lambda i: (words or [f"{w_} place" for w_ in PLACES])[i]                                                    # noqa: E731
    put = lambda t, i: [anim.move(f"t{things.index(t)}", x=at[i][0], y=at[i][1])]                                        # noqa: E731
    if block:
        sc.step("The two friends want to sit side by side. Glue them together: now they are one thing.")
    if fixed:
        sc.step(f"{' and '.join(fixed)} {'has' if len(fixed) == 1 else 'have'} no choice: always the same place.", [m_ for t, i in fixed.items() for m_ in put(t, i)])
    left, so_far = list(free), 1
    for k, i in enumerate(open_):
        c = len(left)
        may = [f"t{things.index(t)}" for t in left]
        say = f"{'Now the' if k else 'The'} {name(i) if not fixed or places == len(open_) else ('next free place' if k else 'first free place')}: {c} {who if c > 1 else who[:-1] if who[-1] == 's' else 'child'} can go there."
        so_far *= c
        if k:
            say += f" {so_far // c} × {c} = {so_far} ways."
        sc.step(say if c > 1 else f"Only one is left for the last place. It stays {so_far} ways.", [anim.move(may, hop=0.35, by=(0, 0))], put(left[0], i) + [anim.move(f"k{i}", o=1)])
        left.pop(0)
    if block:
        sc.step(f"But the two friends can also swap places: {block} or {block[::-1]}. So 2 × {so_far} = {2 * so_far} ways.")
    if lines:
        sc.step(f"Here they all are: {len(lines)}.", [anim.move([f"l{i}" for i in range(len(lines))], o=1)])
    else:
        sc.step(f"So there are {all_} ways.")
    return sc.data


def animate_outfits(t, b, s):
    """A table: every T-shirt with every pair of trousers (and every pair of shoes)."""
    W, H = 1.1 * (b + 1), t + 1
    sc = anim.Scene(W, H, scale=min(62, 330 / H), margin=8)
    for i in range(t):
        sc.actor(f"s{i}", [anim.text(0, 0, "👕", 26), anim.text(0.32, -0.28, i + 1, 13)], x=0.5, y=t - i - 0.5)
    for j in range(b):
        sc.actor(f"b{j}", [anim.text(0, 0, "👖", 26), anim.text(0.32, -0.28, j + 1, 13)], x=1.1 * (j + 1) + 0.55, y=H - 0.45)
    for i in range(t):
        for j in range(b):
            sc.actor(f"c{i}_{j}", [anim.rect(-0.48, -0.42, 0.96, 0.84, fill="#e3f0ff", width=1), anim.text(0, 0 if s == 1 else 0.17, f"{i + 1} + {j + 1}", 15)], x=1.1 * (j + 1) + 0.55, y=t - i - 0.5, o=0)
            if s > 1:
                sc.actor(f"d{i}_{j}", [anim.text((k - (s - 1) / 2) * 0.3, -0.2, "👟", 13) for k in range(s)], x=1.1 * (j + 1) + 0.55, y=t - i - 0.5, o=0)
    line = lambda i: [[anim.move(f"c{i}_{j}", o=1)] for j in range(b)]                                                   # noqa: E731
    sc.step(f"Take the first T-shirt. It goes with each of the {b} pairs of trousers: {b} ways.", *line(0))
    sc.step(f"It is the same with every T-shirt: {t} rows with {b} ways. {t} × {b} = {t * b}.", *[[anim.move([f"c{i}_{j}" for j in range(b)], o=1)] for i in range(1, t)])
    if s > 1:
        sc.step(f"And each of these goes with {s} pairs of shoes: {t * b} × {s} = {t * b * s}.", [anim.move([f"d{i}_{j}" for i in range(t) for j in range(b)], o=1)])
    sc.step(f"So there are {t * b * s} outfits.")
    return sc.data


def _round(n):
    return [(1.75 * math.cos(math.radians(90 - 360 * i / n)), 1.75 * math.sin(math.radians(90 - 360 * i / n))) for i in range(n)]


@variant(difficulty=1,
         key_idea="Fill the free chairs one at a time and multiply the choices; the friend who always sits in the same place gives no choice.")
def fixed_seat(rng, harder):
    """The original: one friend always takes the same chair."""
    n = rng.choice([4, 5] if harder else [3, 4, 4])
    names = rng.sample(NAMES, n)
    fixed = names[0]
    ans = _fact(n - 1)
    text = (f"{WORDS[n].capitalize()} friends, {', '.join(names[:-1])} and {names[-1]}, go to a "
            f"restaurant and sit at a table with {n} chairs. {fixed} always sits on the same "
            f"chair (marked {fixed[0]}).")
    after = "In how many different ways can the friends sit around the table?"
    sol = (f"{fixed}'s chair is fixed. The other {n - 1} friends fill the other chairs: "
           f"{_chain(n - 1)} = {ans} ways.")
    mistakes = [(_fact(n), f"forget that {fixed} always sits on the same chair"),
                (n - 1, "count the friends who can move instead of the ways"), (n, "count the chairs instead of the ways"),
                ((n - 1) ** (n - 1), "forget that each chair can take only one friend"),
                (sum(range(1, n)), "add the choices instead of multiplying them")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_places([x[0] for x in names], n, {fixed[0]: 0}, spots=_round(n), who="friends")
    return Question(animation=scene, text=text, figure=table_pic(n, fixed[0]), after_figure=after,
                    choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, count(names, n, lambda arr: arr[0] == fixed)))


@variant(difficulty=1,
         key_idea="Fill the places one at a time: the choices go down by one each time, and you multiply them.")
def photo_line(rng, harder):
    """Children stand in a row for a photo - all orders."""
    n = rng.choice([4] if harder else [3, 3, 4])
    names = rng.sample(NAMES[1:], n)
    ans = _fact(n)
    text = (f"{', '.join(names[:-1])} and {names[-1]} stand in a row for a photo. "
            f"Each time they stand in a different order.")
    after = "How many different photos can they take?"
    sol = (f"{n} children can stand first, then {n - 1} are left for the second place, and so on: "
           f"{_chain(n)} = {ans}.")
    mistakes = [(n, "count the children instead of the orders"), (n ** n, "forget that each child can stand in only one place"),
                (sum(range(1, n + 1)), "add the choices instead of multiplying them"), (_fact(n - 1), "forget the choices for the first place"),
                (n * (n - 1), "stop after the first two places")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_places([x[0] for x in names], n)
    return Question(animation=scene, text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, count(names, n)))


@variant(difficulty=2,
         key_idea="The children at the ends have no choice, so only count the ways for the places in the middle.")
def ends_fixed(rng, harder):
    """Two people have fixed places, the rest can swap."""
    n = rng.choice([5, 6] if harder else [4, 5])
    names = rng.sample(NAMES[1:], n)
    a, b = names[0], names[1]
    ans = _fact(n - 2)
    text = (f"{WORDS[n].capitalize()} children, {', '.join(names[:-1])} and {names[-1]}, sit on a "
            f"bench. {a} always sits at the left end and {b} always sits at the right end.")
    after = "In how many different ways can the children sit on the bench?"
    sol = (f"Only the {n - 2} children in the middle can change places: {_chain(n - 2)} = {ans} ways.")
    mistakes = [(_fact(n), "forget that two children always sit at the ends"), (_fact(n - 1), "fix only one of the two ends"),
                (n - 2, "count the children in the middle instead of the ways"),
                (2 * _fact(n - 2), "let the two children at the ends swap"), (sum(range(1, n - 1)), "add the choices instead of multiplying them")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_places([x[0] for x in names], n, {a[0]: 0, b[0]: n - 1})
    return Question(animation=scene, text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, count(names, n, lambda arr: arr[0] == a and arr[-1] == b)))


@variant(difficulty=2,
         key_idea="Each T-shirt can go with each pair of trousers, so multiply the numbers of choices, do not add them.")
def outfits(rng, harder):
    """Multiply the choices: tops x bottoms (x shoes)."""
    name = rng.choice(NAMES)
    t = rng.randint(2, 5)
    b = rng.randint(2, 4)
    s = rng.randint(2, 3) if harder else 1
    ans = t * b * s
    clothes = [f"{t} different T-shirts", f"{b} different pairs of trousers"]
    if s > 1:
        clothes.append(f"{s} different pairs of shoes")
    text = (f"{name} has {', '.join(clothes[:-1])} and {clothes[-1]}. An outfit is one "
            f"T-shirt and one pair of trousers" + (" and one pair of shoes." if s > 1 else "."))
    after = "How many different outfits can " + name + " make?"
    sol = (f"Each T-shirt goes with each pair of trousers" + (" and each pair of shoes" if s > 1 else "")
           + f": {t} × {b}" + (f" × {s}" if s > 1 else "") + f" = {ans}.")
    mistakes = [(t + b + s if s > 1 else t + b, "add the choices instead of multiplying them"), (t * b, "forget the shoes"), (t * b + s, "add the shoes instead of multiplying"),
                (t + b * s, "multiply only the trousers and the shoes"), (t, "count only the T-shirts"), (b, "count only the trousers")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_outfits(t, b, s)
    return Question(animation=scene, text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, len(list(product(range(t), range(b), range(s))))))


@variant(difficulty=3,
         key_idea="Glue the two friends together as one block, count the orders, then remember they can swap inside the block.")
def side_by_side(rng, harder):
    """Two friends want to sit next to each other in a row."""
    n = 5 if harder else 4
    names = rng.sample(NAMES[1:], n)
    a, b = names[0], names[1]
    ans = 2 * _fact(n - 1)
    text = (f"{WORDS[n].capitalize()} children, {', '.join(names[:-1])} and {names[-1]}, sit in a "
            f"row of {n} chairs at the cinema. {a} and {b} are best friends and want to sit next to "
            f"each other.")
    after = "In how many different ways can the children sit?"
    sol = (f"Think of {a} and {b} as one block: the block and the other {n - 2} make {n - 1} things to "
           f"order, {_chain(n - 1)} = {_fact(n - 1)} ways. Inside the block {a} and {b} can swap, so "
           f"2 × {_fact(n - 1)} = {ans}.")
    mistakes = [(_fact(n - 1), f"forget that {a} and {b} can swap"), (_fact(n), f"forget that {a} and {b} must sit together"),
                (_fact(n) - ans, f"count the ways {a} and {b} are <b>not</b> together"),
                (n - 1, "count only the places where the two friends can sit"),
                (2 * (n - 1), "count the places for the two friends, let them swap, and forget the others"),
                (_fact(n - 2), "count only the orders of the other children")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_places([a[0] + b[0]] + [x[0] for x in names[2:]], n - 1, who="things", block=a[0] + b[0])
    return Question(animation=scene, text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, count(names, n, lambda arr: abs(arr.index(a) - arr.index(b)) == 1)))


@variant(difficulty=3,
         key_idea="Paint the stripes one at a time: each stripe has one colour fewer to choose from, and you multiply the choices.")
def stripes(rng, harder):
    """Colour three stripes of a flag, all different colours, from k colours."""
    k = rng.choice([5, 6] if harder else [3, 4, 4])
    name = rng.choice(NAMES)
    cols = rng.sample(["red", "blue", "green", "yellow", "white", "black", "orange"], k)
    ans = k * (k - 1) * (k - 2)
    text = (f"{name} paints a flag with three stripes: top, middle and bottom. {name} has {k} colours "
            f"({', '.join(cols[:-1])} and {cols[-1]}). All three stripes must be different colours.")
    after = "How many different flags can " + name + " paint?"
    sol = (f"Top stripe: {k} choices, middle: {k - 1}, bottom: {k - 2}. "
           f"{k} × {k - 1} × {k - 2} = {ans}.")
    mistakes = [(k * k * k, "forget that the stripes must be different colours"), (3 * k, "multiply the colours by the 3 stripes"),
                (k + (k - 1) + (k - 2), "add the choices instead of multiplying them"), (k * (k - 1), "stop after two stripes"),
                (_fact(k), "keep multiplying all the way down to 1"),
                (ans // 6 if ans % 6 == 0 else -1, "count flags with the same colours in another order as one flag")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_places(cols, 3, spots=[(0, 2.4), (0, 1.2), (0, 0)], words=["top stripe", "middle stripe", "bottom stripe"], who="colours", fills=HUES)
    return Question(animation=scene, text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, count(cols, 3)))

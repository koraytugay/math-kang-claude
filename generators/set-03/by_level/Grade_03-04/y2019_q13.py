"""2019 Q13 (Canada, Grade 3-4) - how heavy is the half-full glass?

Original: A glass full of water weighs 400 grams. An empty glass weighs 100 grams. How many grams does a half-full
glass of water weigh?
(A) 150  (B) 200  (C) 225  (D) 250  (E) 300      Answer key: D.   (No figure.)

Solution: the water alone weighs 400 - 100 = 300 g. Half of it is 150 g. With the glass: 150 + 100 = 250 g.

Core skill: two things are weighed together (glass and water), but only one of them gets less. Take the glass off, halve
the water, put the glass back. Traps: halving everything (200), forgetting the glass at the end (150), stopping at the
water (300).

Answer checks try every glass and every amount of water and keep the ones that fit what was weighed.
"""
from kangaroo import Fig, Question, numeric_choices, value_check, variant
from reportlab.lib import colors

META = {
    "source": "set-03/by_level/Grade_03-04/2019 Q13",
    "skill": "The glass weighs the same full or empty: take its weight away, share out only the water, then put the glass back",
    "topics": ["arithmetic", "weight", "fractions"],
    "keywords": ["half-full glass", "weight of the glass", "halving"],
    "sticker": ("🥛", "Glass weigher"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "harder", "harder"),
    "version": 1,
}

WATER = colors.Color(0.62, 0.80, 0.94)
DRINKS = ["water", "milk", "juice"]
THINGS = [("glass", "glass"), ("jug", "jug"), ("bottle", "bottle")]
NAMES = ["Anna", "Ben", "Lina", "Omar", "Ella", "Max", "Zoe", "Tom"]
FILL = {(1, 2): "half full", (1, 4): "one quarter full", (3, 4): "three quarters full", (1, 3): "one third full", (2, 3): "two thirds full"}


def picture(glasses):
    """[(filled part 0..1, label)]: glasses next to each other with their weight underneath."""
    f = Fig(3.1 * len(glasses) - 0.9, 3.9, scale=17, margin=4)
    for k, (part, label) in enumerate(glasses):
        x, y, h, lean = 3.1 * k, 1.1, 2.6, 0.25
        side = lambda t: (x + lean * (1 - t), x + 2.2 - lean * (1 - t))                                     # noqa: E731
        if part:
            t = part * 0.92
            (a0, b0), (a1, b1) = side(0), side(t)
            f.poly([(a0, y), (b0, y), (b1, y + h * t), (a1, y + h * t)], fill=WATER, width=0.6)
        (a0, b0), (a1, b1) = side(0), side(1)
        f.polyline([(a1, y + h), (a0, y), (b0, y), (b1, y + h)], width=1.3)
        f.text(x + 1.1, 0.25, label, size=10)
    return f.drawing()


def weights(rng, parts=2, big=False):
    """(empty glass, drink alone); the drink can be shared out in `parts` equal parts of whole tens."""
    step = 10 * parts
    while True:
        glass = 10 * rng.randint(8, 30) if not big else 10 * rng.randint(15, 60)
        drink = step * rng.randint(200 // step, (400 if not big else 900) // step)
        if glass * 2 != drink and glass != drink:
            return glass, drink


def fits(test, top=1600):
    """Answer checks: every (glass, drink) in whole tens that fits what was weighed."""
    return [(g, d) for g in range(10, top, 10) for d in range(10, top, 10) if test(g, d)]


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="On the scale there are two things together, the glass and the drink. The glass never changes its weight.")
def only_the_drink(rng, harder):
    """Easier: only the first step(s): the drink alone; harder: how much is half of the drink."""
    glass, drink = weights(rng)
    what, name = rng.choice(DRINKS), rng.choice(NAMES)
    full = glass + drink
    ans = drink // 2 if harder else drink
    mistakes = ([(drink, "take all the drink instead of half of it"), (full // 2, "halve the full glass, with the glass itself"),
                 (drink // 2 + glass, "add the glass again"), (full - glass // 2, "take away only half of the glass")] if harder else
                [(full, "forget to take the glass away"), (full + glass, "add the glass instead of taking it away"),
                 (glass, "give the weight of the glass"), (drink // 2, "take only half of the drink"), (full // 2, "halve the weight of the full glass")])
    choices, ai = numeric_choices(ans, mistakes, rng, unit="g", lo=1)
    text = f"{name} weighs a glass full of {what} and the same glass empty."
    ask = f"{name} drinks exactly half of the {what}. How many grams of {what} does {name} drink?" if harder else f"How much does the {what} alone weigh?"
    sol = f"The {what} alone weighs {full} g − {glass} g = {drink} g." + (f" Half of it is {ans} g." if harder else "")
    found = {(d // 2 if harder else d) for g, d in fits(lambda g, d: g == glass and g + d == full)}
    return Question(text=text, figure=picture([(1, f"{full} g"), (0, f"{glass} g")]), after_figure=ask, choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, found.pop()))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Only the drink gets less, not the glass. Find out first how much the drink weighs without the glass.")
def half_full(rng, harder):
    """The contest question (harder: three quarters, one quarter, ... full)."""
    p, n = rng.choice([(3, 4), (1, 4), (1, 3), (2, 3)]) if harder else (1, 2)
    glass, drink = weights(rng, n, harder)
    thing, what = rng.choice(THINGS)[0], rng.choice(DRINKS)
    full, part = glass + drink, drink * p // n
    ans = glass + part
    exact = lambda x, say: [(x * p // n, say)] if x * p % n == 0 else []                                   # noqa: E731
    mistakes = [(part, f"forget to put the {thing} back"), (drink, f"stop at the weight of all the {what}")]
    mistakes += exact(full, f"share out the {thing} too, not only the {what}")
    if harder:
        mistakes += [(full - part, f"take away the part that is still in the {thing}")] if 2 * p != n else []
        mistakes += [(glass + drink // n, f"count only one of the {n} equal parts")] if p > 1 else []
        mistakes += [(full * p // n + glass, f"share out everything and then add the {thing} once more")] if full * p % n == 0 else []
        mistakes += [(full + glass, f"add the {thing} to the full one")]
    else:
        mistakes += [(full - glass // 2, f"take half of the {thing} away instead of half of the {what}"),
                     (full // 2 + glass, f"halve everything and then add the {thing} once more")]
    choices, ai = numeric_choices(ans, mistakes, rng, unit="g", lo=1)
    text = (f"A {thing} full of {what} weighs {full} grams. The empty {thing} weighs {glass} grams."
            f"\n\nHow many grams does the {thing} weigh when it is {FILL[p, n]}?")
    share = f"Half of it is {part} g" if n == 2 else f"1 of {n} equal parts is {drink // n} g" + (f", {p} parts are {part} g" if p > 1 else "")
    sol = f"The {what} alone weighs {full} − {glass} = {drink} g. {share}. With the {thing}: {part} + {glass} = {ans} g."
    found = {g + d * p // n for g, d in fits(lambda g, d: g == glass and g + d == full)}
    return Question(text=text, choices=choices, answer=ai, solution=sol, check=value_check(choices, found.pop()))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="A half-full glass is the glass and half of the drink. When you fill it up, only the drink is doubled, not the glass.")
def fill_it_up(rng, harder):
    """The same two steps the other way: empty and half-full (harder: one quarter or one third) are known, how heavy is it full?"""
    n = rng.choice([3, 4]) if harder else 2
    glass, drink = weights(rng, n, harder)
    thing, what = rng.choice(THINGS)[0], rng.choice(DRINKS)
    part = drink // n
    now, ans = glass + part, glass + drink
    mistakes = [(now * n, f"count the {thing} more than once"),
                (drink, f"forget the weight of the {thing}"), (now + glass, f"add the empty {thing} instead of more {what}"),
                (part, f"stop at the {what} that is in the {thing} now"), (now + part, f"pour in only one more part of {what}") if n > 2 else
                (now * n + glass, f"double everything and then add the {thing} once more")]
    choices, ai = numeric_choices(ans, mistakes, rng, unit="g", lo=1)
    text = f"An empty {thing} weighs {glass} grams. The same {thing} {FILL[1, n]} of {what} weighs {now} grams.\n\nHow many grams does it weigh when it is full?"
    sol = (f"The {what} in the {thing} weighs {now} − {glass} = {part} g. A full {thing} has {n} times as much: {n} × {part} = {drink} g. "
           f"With the {thing}: {drink} + {glass} = {ans} g.")
    found = {g + d for g, d in fits(lambda g, d: g == glass and n * (now - g) == d)}
    return Question(text=text, choices=choices, answer=ai, solution=sol, check=value_check(choices, found.pop()))


BOXES = [("box", "toy cars"), ("basket", "apples"), ("bag", "oranges"), ("jar", "marbles"), ("crate", "books")]


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="The box weighs the same with many things or few things in it. Take it away first, and add it again at the end.")
def half_the_things(rng, harder):
    """A new story: a box with things, half of them are taken out (harder: another number)."""
    box, things = rng.choice(BOXES)
    while True:
        n, one = rng.choice([6, 8, 10, 12]), 10 * rng.randint(2, 9)
        k = rng.choice([c for c in range(2, n - 1) if 2 * c != n]) if harder else n // 2       # taken out
        empty = 10 * rng.randint(8, 40)
        full, ans = empty + n * one, empty + (n - k) * one
        wrong = [(full // 2, f"halve the {box} too, not only the {things}"), ((n - k) * one, f"forget the {box} at the end"),
                 (n * one, f"stop at the weight of all the {things}"), (full - empty // 2, f"take away half of the {box} instead of the {things}"),
                 (empty + k * one, f"weigh the {things} that were taken out") if harder else (full // 2 + empty, f"halve everything and then add the {box} once more")]
        if len({w for w, _ in wrong} | {ans}) == 6 and full % 20 == 0:
            break
    choices, ai = numeric_choices(ans, wrong, rng, unit="g", lo=1)
    name = rng.choice(NAMES)
    text = (f"A {box} with {n} {things} weighs {full} grams. All the {things} weigh the same. The empty {box} weighs {empty} grams. "
            f"{name} takes out {k} of the {things}{'' if harder else ', half of them'}.\n\nHow many grams does the {box} weigh now?")
    left = n - k
    sol = f"The {n} {things} weigh {full} − {empty} = {n * one} g. " + (
        f"One weighs {n * one} ÷ {n} = {one} g, and {left} weigh {left} × {one} = {left * one} g. " if harder else f"Half of them weigh {left * one} g. ") + \
        f"With the {box}: {left * one} + {empty} = {ans} g."
    found = {empty + left * w for w in range(1, 400) if empty + n * w == full}
    return Question(text=text, choices=choices, answer=ai, solution=sol, check=value_check(choices, found.pop()))


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Compare the two glasses: the glass is the same, so the difference between the weights is only drink.")
def the_empty_one(rng, harder):
    """Turned round: full and partly full are known, how heavy is the empty glass?"""
    n = rng.choice([3, 4]) if harder else 2                                # the other glass is 1/n full
    glass, drink = weights(rng, n, harder)
    what = rng.choice(DRINKS)
    full, now = glass + drink, glass + drink // n
    diff = full - now
    mistakes = [(diff, f"stop at the difference: that is only {what}"), (now // 2, "halve the lighter weight"),
                (drink, f"give the weight of all the {what}"), (now, "give the weight of the glass that still has some drink in it")]
    mistakes += ([(drink // n, f"give the weight of the {what} in the second glass"), (abs(now - diff), "take the whole difference away from the lighter glass")]
                 if n > 2 else [(full // 2, "halve the weight of the full glass")])
    choices, ai = numeric_choices(glass, [m for m in mistakes if m[0]], rng, unit="g", lo=1)
    text = f"The picture shows the same glass twice: full of {what} and {FILL[1, n]}."
    sol = (f"The glass is the same, so the difference {full} − {now} = {diff} g is only {what}. " +
           (f"That is the other half of the {what}, so the half-full glass has {diff} g of {what} in it too: {now} − {diff} = {glass} g."
            if n == 2 else f"That is {n - 1} of the {n} equal parts, so one part is {drink // n} g: {now} − {drink // n} = {glass} g."))
    found = {g for g, d in fits(lambda g, d: g + d == full and n * (now - g) == d)}
    return Question(text=text, figure=picture([(1, f"{full} g"), (1 / n, f"{now} g")]), after_figure="How much does the empty glass weigh?",
                    choices=choices, answer=ai, solution=sol, check=value_check(choices, found.pop()))

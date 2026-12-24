"""2021 Q2 (Canada, Grade 5-6) - mixing green and white paint: which mixture is the darkest?

Original: Carin is going to paint the walls in her room green. The green paint is too dark so she mixes it with
white paint. She tries different mixtures. Which of the following mixtures will give the darkest green colour?
(A) 1 part green + 3 parts white  (B) 2 parts green + 6 parts white  (C) 3 parts green + 9 parts white
(D) 4 parts green + 12 parts white  (E) They will all be equally dark
Answer (answer key): E. Every mixture has 3 parts white for each part green.

Core skill: the colour depends on how many parts white there are for EACH part green, not on how much green (or
white) there is. Traps: the most green parts (D), the fewest white parts (A), and - when we change one mixture -
saying "all the same" without checking every one.

`check` compares the exact share of green in every mixture (fractions).

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from fractions import Fraction

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices, numeric_choices, text_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q2",
    "skill": "Work out how many parts white there are for each 1 part of colour: fewer white parts for each "
             "one means a darker mixture",
    "topics": ["arithmetic", "fractions", "logic"],
    "keywords": ["mixing paint", "parts of a mixture", "same colour"],
    "sticker": ("🪣", "Paint mixer"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

PAINT = {"green": colors.Color(0.2, 0.6, 0.3), "blue": colors.Color(0.2, 0.4, 0.8),
         "red": colors.Color(0.85, 0.25, 0.25)}
PEOPLE = [("Carin", "her", "she"), ("Maya", "her", "she"), ("Leo", "his", "he"), ("Omar", "his", "he")]
ALL_DARK = "They will all be equally dark"


def parts(n, colour):
    return f"{n} {'part' if n == 1 else 'parts'} {colour}"


def mix(m, colour):
    return f"{parts(m[0], colour)} + {parts(m[1], 'white')}"


def share(m):
    """How much of the mixture is colour: a bigger share is darker."""
    return Fraction(m[0], m[0] + m[1])



def bar(m, colour):
    """The parts of a mixture as a row of squares."""
    f = Fig(m[0] + m[1], 1, scale=16, margin=4)
    for i in range(m[0] + m[1]):
        f.rect(i, 0, 1, 1, fill=PAINT[colour] if i < m[0] else colors.white, width=0.9)
    return f.drawing()


def intro(rng, colour):
    who, their, they = rng.choice(PEOPLE)
    room = rng.choice(["the walls in {} room", "{} bookshelf", "{} garden fence", "{} old desk"]).format(their)
    return (f"{who} is going to paint {room} {colour}. The {colour} paint is too dark so {they} mixes it with "
            f"white paint.")


# ---------------------------------------------------------------- the animation (practice website)
TINT = {"green": "#4fae66", "blue": "#4f86dc", "red": "#e0605a"}


def _pots(ms, colour, k):
    """Every mixture as a pot: the parts of colour in a row, the white parts still in a heap above them. Then the
    white parts are shared out: k under each part of colour. Returns the scene, the rows of moves, the extra parts."""
    wide = [max(m[0], 1) for m in ms]
    gap = 1.0
    W = sum(wide) + gap * (len(ms) - 1)
    heap = [-(-m[1] // w) for m, w in zip(ms, wide)]
    deep = max(max(-(-m[1] // m[0]) for m in ms), k)
    H = deep + 1 + 0.5 + max(heap)
    sc = anim.Scene(W, H, scale=min(34, 440 / W, 330 / H), margin=10)
    rounds, x, left, holes = {}, 0, [], []
    for i, ((g, w), wd) in enumerate(zip(ms, wide)):
        for c in range(g):
            sc.actor(f"g{i}_{c}", [anim.rect(0, 0, 1, 1, fill=TINT[colour], width=1)], x=x + c, y=deep)
        for n in range(w):
            sc.actor(f"w{i}_{n}", [anim.rect(0, 0, 1, 1, fill="#ffffff", width=1)], x=x + n % wd, y=deep + 1.5 + n // wd)
            rounds.setdefault(n // g, []).append(anim.move(f"w{i}_{n}", x=x + n % g, y=deep - 1 - n // g))
            if n >= g * k:
                left.append(f"w{i}_{n}")
        for n in range(w, g * k):
            holes.append(sc.actor(f"h{i}_{n}", [anim.rect(0.12, 0.12, 0.76, 0.76, fill="#ffb3aa", width=1)], x=x + n % g, y=deep - 1 - n // g, o=0))
        x += wd + gap
    return sc, [rounds[t] for t in sorted(rounds)], left, holes


def animate_share(ms, colour, k, odd=None, word=None):
    """Share the white parts between the parts of colour in every mixture. odd: the mixture that is different."""
    sc, rounds, left, holes = _pots(ms, colour, k)
    sc.step(f"Every mixture has its {colour} parts in a row, and its white parts lie above them.")
    sc.step(f"Share the white parts: every {colour} part gets one, then another one, as long as there are any.", *rounds)
    if odd is None:
        sc.step(f"Everywhere there are {k} white parts for each {colour} part. So all the mixtures have the same colour!")
    else:
        g, w = ms[odd]
        few = w < g * k
        sc.step(f"Almost everywhere there are {k} white parts for each {colour} part. But one mixture has one white part too {'few' if few else 'many'} (red).",
                [anim.move(holes, o=1)] if few else [anim.move(left, f="#ffb3aa")])
        sc.step(f"{'Less' if few else 'More'} white makes the paint {'darker' if few else 'lighter'}. So the mixture with {parts(g, colour)} and {parts(w, 'white')} is " + (f"the {word} one." if word else "different."))
    sc.ending(f"{ms} {word}")
    return sc.data


def animate_copies(k, g, colour):
    """g parts of colour, each with its own k parts white."""
    H = k + 1
    sc = anim.Scene(1 + 1.2 + g * 1.25, H, scale=min(44, 440 / (2.2 + g * 1.25), 300 / H), margin=10)

    def column(name, x, o):
        sc.actor(f"{name}g", [anim.rect(0, 0, 1, 1, fill=TINT[colour], width=1.2)], x=x, y=k, o=o)
        return [sc.actor(f"{name}{n}", [anim.rect(0, 0, 1, 1, fill="#ffffff", width=1.2)], x=x, y=k - 1 - n, o=o) for n in range(k)]
    column("a", 0, 1)
    more = [column(f"c{i}_", 2.2 + i * 1.25, 0) for i in range(g)]
    sc.step(f"The right mixture: 1 part {colour} has {k} parts white.")
    sc.step(f"Now take {g} parts {colour}.", [anim.move([f"c{i}_g" for i in range(g)], o=1)])
    sc.step(f"Each of them needs its own {k} parts white. Then every column looks just like the first one: the same colour.", *[[anim.move(c, o=1)] for c in more])
    sc.step(f"White parts: {g} × {k} = {g * k}.")
    return sc.data


def animate_compare(ms, colour, best, same_colour, word):
    """One row for each mixture; the parts that are equal everywhere stand on the left."""
    long_ = max(sum(m) for m in ms)
    sc = anim.Scene(long_ + 0.4, 1.35 * len(ms), scale=min(34, 440 / (long_ + 0.4)), margin=10)
    for i, (g, w) in enumerate(ms):
        y = 1.35 * (len(ms) - 1 - i) + 0.15
        sc.actor(f"b{i}", [anim.rect(-0.12, -0.12, g + w + 0.24, 1.24, fill="#ffd66b", width=0)], x=0.2, y=y, o=0)
        first = (g, TINT[colour]) if same_colour else (w, "#ffffff")
        other = (w, "#ffffff") if same_colour else (g, TINT[colour])
        sc.actor(f"r{i}", [anim.poly(*[anim.rect(t, 0, 1, 1)["polys"][0] for t in range(first[0])], fill=first[1], width=1)], x=0.2, y=y)
        sc.actor(f"o{i}", [anim.poly(*[anim.rect(t, 0, 1, 1)["polys"][0] for t in range(other[0])], fill=other[1], width=1)], x=0.2 + first[0], y=y, o=0)
    fixed = ms[0][0] if same_colour else ms[0][1]
    sc.step(f"Every mixture has {parts(fixed, colour if same_colour else 'white')}. That is the same everywhere.")
    sc.step(f"Only the {'white' if same_colour else colour} parts are different.", [anim.move([f"o{i}" for i in range(len(ms))], o=1)])
    dark = word == "darkest"
    n = ms[best][1 if same_colour else 0]
    sc.step((f"White makes the paint lighter. So the {word} one has the {'fewest' if dark else 'most'} white parts: {n}." if same_colour else
             f"The {word} one has the {'most' if dark else 'fewest'} {colour} parts: {n}."), [anim.move(f"b{best}", o=1)])
    return sc.data


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="When one colour stays the same in every mixture, look at how the other one changes.")
def one_changes(rng, harder):
    """Only the white (or only the colour) changes."""
    colour = rng.choice(list(PAINT))
    dark = rng.random() < 0.5
    same_colour = rng.random() < 0.5
    fixed = rng.randint(2, 5 if not harder else 8)
    nums = rng.sample(range(1, 9 if not harder else 13), 5)
    ms = [(fixed, n) if same_colour else (n, fixed) for n in nums]
    best = (max if dark else min)(ms, key=share)
    worst = (min if dark else max)(ms, key=share)
    ai = ms.index(best)
    word = "darkest" if dark else "lightest"
    lab = {i: (f"pick the {'lightest' if dark else 'darkest'} mixture" if m == worst
               else "stop before you compare it with all the other mixtures")
           for i, m in enumerate(ms) if i != ai}
    text = (intro(rng, colour) + f"\n\nWhich of the following mixtures will give the <b>{word}</b> {colour} "
            "colour?")
    if same_colour:
        sol = (f"All the mixtures have {parts(fixed, colour)}. White makes the paint lighter, so the {word} one has "
               f"the {'fewest' if dark else 'most'} parts white: {best[1]}.")
    else:
        sol = (f"All the mixtures have {parts(fixed, 'white')}. The {word} one has the "
               f"{'most' if dark else 'fewest'} parts {colour}: {best[0]}.")
    target = (max if dark else min)(share(m) for m in ms)
    scene = animate_compare(ms, colour, ai, same_colour, word)
    return Question(animation=scene, text=text, choices=Choices([mix(m, colour) for m in ms], lab), answer=ai, solution=sol,
                    check=lambda i: share(ms[i]) == target)


@variant(difficulty=1, key_idea="Every part of colour needs the same number of parts white as in the first mixture.")
def how_much_white(rng, harder):
    """More of the same colour: how much white?"""
    colour = rng.choice(list(PAINT))
    k = rng.randint(2, 5)
    g = rng.randint(3, 5) if not harder else rng.randint(5, 8)
    right = g * k
    mist = [(k + g - 1, f"add the same number to the {colour} and to the white"),
            (k, "keep the white as it was"),
            (right + g, f"count all the parts, the {colour} ones too"),
            (right - k, f"count one part {colour} too few"),
            (right + k, f"count one part {colour} too many"),
            (g, f"take as much white as {colour}")]
    choices, ai = numeric_choices(right, mist, rng)
    text = (intro(rng, colour) + f" The colour is just right with {mix((1, k), colour)}, as shown.\n\n"
            f"How many parts white are needed with {g} parts {colour} to get exactly the same colour?")
    sol = f"Each part {colour} needs {k} parts white. {g} parts {colour} need {g} × {k} = {right} parts white."
    need = next(w for w in range(1, 200) if share((g, w)) == share((1, k)))
    scene = animate_copies(k, g, colour)
    return Question(animation=scene, text=text, figure=bar((1, k), colour), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, need))


@variant(difficulty=2, key_idea="The same colour needs the same number of parts white for each part of colour.")
def same_as(rng, harder):
    """Which mixture gives the same colour as the one shown?"""
    colour = rng.choice(list(PAINT))
    k = rng.randint(2, 5)
    g = rng.randint(2, 4) if not harder else rng.randint(4, 7)
    right = (g, g * k)
    wrong = [((g, k + g - 1), f"add the same number to the {colour} and to the white"),
             ((g * k, g), f"swap the {colour} and the white"),
             ((g, k), f"take more {colour}, but not more white"),
             ((1, g * k), f"take more white, but not more {colour}"),
             ((g, g * k + 1), "take one part white too many"),
             ((g, g * k - 1), "take one part white too few")]
    ratio = share((1, k))
    seen, opts = {right}, []
    for m, lab in wrong:
        if m not in seen and share(m) != ratio:
            seen.add(m)
            opts.append((mix(m, colour), lab))
    choices, ai = text_choices(mix(right, colour), opts, rng)
    by_label = {mix(m, colour): m for m in seen}
    text = (intro(rng, colour) + f" The colour is just right with {mix((1, k), colour)}, as shown.\n\n"
            "Which mixture gives exactly the same colour?")
    sol = (f"There must be {k} parts white for each part {colour}. {g} parts {colour} need {g} × {k} = {g * k} "
           f"parts white.")
    scene = animate_copies(k, g, colour)
    return Question(animation=scene, text=text, figure=bar((1, k), colour), choices=choices, answer=ai, solution=sol,
                    check=lambda i: share(by_label[choices[i]]) == ratio)


# ---------------------------------------------------------------- aligned variants
def contest_like(rng, harder, dark):
    """Four mixtures and 'all equal': either really all equal, or one of them is darker/lighter."""
    colour = rng.choice(list(PAINT))
    k = rng.randint(2, 4) if not harder else rng.randint(3, 5)
    gs = [1, 2, 3, 4] if rng.random() < 0.5 else sorted(rng.sample(range(1, 7), 4))
    ms = [(g, g * k) for g in gs]
    equal = rng.random() < 0.45
    if equal:
        ai = 4
    else:
        ai = rng.choice([i for i, g in enumerate(gs) if g >= 2])
        ms[ai] = (gs[ai], gs[ai] * k + (-1 if dark else 1))
    word, last = ("darkest", ALL_DARK) if dark else ("lightest", "They will all be equally light")
    most_g, least_g = max(m[0] for m in ms), min(m[0] for m in ms)
    most_w, least_w = max(m[1] for m in ms), min(m[1] for m in ms)
    lab = {}
    for i, (g, w) in enumerate(ms):
        if i == ai:
            continue
        if g == (most_g if dark else least_g):
            lab[i] = (f"look only at the {colour} parts: this mixture has the {'most' if dark else 'fewest'}")
        elif w == (least_w if dark else most_w):
            lab[i] = f"look only at the white parts: this mixture has the {'fewest' if dark else 'most'}"
        else:
            lab[i] = f"pick it without working out the white for each part {colour}"
    if not equal:
        lab[4] = f"think they are all the same without checking the white for each part {colour} in every mixture"
    text = (intro(rng, colour) + " Different mixtures are tried.\n\nWhich of the following mixtures will give "
            f"the <b>{word}</b> {colour} colour?")
    if equal:
        sol = (f"In every mixture there are {k} parts white for each part {colour} "
               f"({', '.join(f'{w} ÷ {g} = {k}' for g, w in ms)}). So they are all the same colour.")
    else:
        g, w = ms[ai]
        sol = (f"The other three mixtures have {k} parts white for each part {colour}. With {g} parts {colour} that "
               f"would be {g * k} parts white, but this mixture has {'only ' if dark else ''}{w}, so it is "
               f"{'darker' if dark else 'lighter'}.")

    def check(i):
        s = [share(m) for m in ms]
        if len(set(s)) == 1:
            return i == 4
        top = max(s) if dark else min(s)
        return i < 4 and s[i] == top and s.count(top) == 1

    scene = animate_share(ms, colour, k, None if equal else ai, word)
    return Question(animation=scene, text=text, choices=Choices([mix(m, colour) for m in ms] + [last], lab), answer=ai,
                    solution=sol, check=check)


@variant(difficulty=3, key_idea="More colour is not darker if there is also more white: compare the white for each 1 part of colour.")
def contest(rng, harder):
    """The contest question: which mixture is the darkest?"""
    return contest_like(rng, harder, True)


@variant(difficulty=3, key_idea="More white is not lighter if there is also more colour: compare the white for each 1 part of colour.")
def lightest(rng, harder):
    """The same with the lightest mixture."""
    return contest_like(rng, harder, False)


@variant(difficulty=3, key_idea="Share the white parts between the parts of colour in every mixture, and look for the one that comes out differently.")
def odd_one_out(rng, harder):
    """Four mixtures have the same colour, one has not."""
    colour = rng.choice(list(PAINT))
    k = rng.randint(2, 4) if not harder else rng.randint(3, 5)
    gs = sorted(rng.sample(range(1, 7), 5))
    ms = [(g, g * k) for g in gs]
    ai = rng.choice([i for i, g in enumerate(gs) if g >= 2])
    g = gs[ai]
    ms[ai] = (g, g * k + rng.choice([-1, 1]))
    lab = {}
    for i in range(5):
        if i != ai:
            lab[i] = ("pick it because it has the smallest numbers" if i == 0 else
                      "pick it because it has the biggest numbers" if i == 4 else
                      f"make a slip when you share its white parts between its {colour} parts")
    text = (intro(rng, colour) + " Four of these mixtures give exactly the same colour.\n\nWhich mixture gives a "
            "<b>different</b> colour?")
    sol = (f"Four mixtures have {k} parts white for each part {colour}. With {g} parts {colour} that would be "
           f"{g * k} parts white, but this mixture has {ms[ai][1]}.")

    def check(i):
        s = [share(m) for m in ms]
        return s.count(s[i]) == 1

    scene = animate_share(ms, colour, k, ai)
    return Question(animation=scene, text=text, choices=Choices([mix(m, colour) for m in ms], lab), answer=ai, solution=sol,
                    check=check)

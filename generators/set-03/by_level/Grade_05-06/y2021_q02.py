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

from kangaroo import Fig, Question, variant
from kangaroo.choices import Choices, numeric_choices, text_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q2",
    "skill": "Work out how many parts white there are for each 1 part of colour: fewer white parts for each "
             "one means a darker mixture",
    "topics": ["arithmetic", "fractions", "logic"],
    "keywords": ["mixing paint", "parts of a mixture", "same colour"],
    "sticker": ("🪣", "Paint mixer"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 1,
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
    return Question(text=text, choices=Choices([mix(m, colour) for m in ms], lab), answer=ai, solution=sol,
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
    return Question(text=text, figure=bar((1, k), colour), choices=choices, answer=ai, solution=sol,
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
    return Question(text=text, figure=bar((1, k), colour), choices=choices, answer=ai, solution=sol,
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

    return Question(text=text, choices=Choices([mix(m, colour) for m in ms] + [last], lab), answer=ai,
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

    return Question(text=text, choices=Choices([mix(m, colour) for m in ms], lab), answer=ai, solution=sol,
                    check=check)

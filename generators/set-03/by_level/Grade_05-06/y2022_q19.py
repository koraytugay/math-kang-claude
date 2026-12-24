"""2022 Q19 (Canada, Grade 5-6) - four dogs with different weights.

Original: Lisa has 4 dogs. Each of the 4 dogs weighs an integer number of kilograms. No two of the dogs weigh the same.
Their total weight is 60 kg. The second heaviest dog weighs 28 kg. How heavy is the third heaviest dog?
(A) 2 kg (B) 3 kg (C) 4 kg (D) 5 kg (E) 6 kg
Answer (answer key): A. The heaviest dog weighs at least 29 kg. 28 + 29 = 57, so at most 3 kg are left for the other two.
Two different whole numbers need at least 1 + 2 = 3. So they weigh 1 kg and 2 kg.

Core skill: "different" and "whole numbers" are clues: the heaviest is at least 1 more than the second heaviest, and the
smallest two different weights are 1 and 2. Traps: letting the heaviest weigh the same, sharing what is left equally,
giving the lightest dog.

`check` tries all the weights that follow the rules.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from itertools import combinations

from kangaroo import Question, variant
from kangaroo.choices import numeric_choices

META = {
    "source": "set-03/by_level/Grade_05-06/2022 Q19",
    "skill": "All weights are different whole numbers: find the smallest weight the heaviest one can have, and see what is "
             "left for the others",
    "topics": ["logic", "arithmetic"],
    "keywords": ["dog weights", "all different", "at least"],
    "sticker": ("🐕", "Dog weigher"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 1,
}

WORDS = {2: "two", 3: "three", 4: "four", 5: "five"}


def solutions(n, total, low, second=None, heaviest=None):
    """All ways to give n different whole weights (at least `low`), from light to heavy."""
    out = []
    top = heaviest or total
    if second is not None:                            # the two heaviest are easy to list
        for h in ([heaviest] if heaviest else range(second + 1, total)):
            for rest in combinations(range(low, min(second, total - h - second + 1)), n - 2):
                if sum(rest) + second + h == total:
                    out.append(rest + (second, h))
        return out
    return [c for c in combinations(range(low, top + 1), n) if sum(c) == total]


def tidy(mist, right):
    out = {}
    for v, t in mist:
        if v > 0 and v != right:
            out.setdefault(v, t)
    return list(out.items())


def the(k):
    """check: every way to follow the rules gives this weight at place k (from light to heavy)."""
    def make(choices, ways):
        return lambda i: bool(ways) and all(w[k] == int(choices[i].split()[0]) for w in ways)
    return make


def low_text(low, one="dog"):
    return "" if low == 1 else f" Every {one} weighs at least {low} kg."


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Start with the lightest one, and make each next one just 1 kg heavier.")
def least_total(rng, harder):
    """The smallest total weight of some different dogs."""
    n = rng.choice([3, 4]) if not harder else rng.choice([4, 5])
    low = rng.randint(2, 9) if not harder else rng.randint(6, 15)
    ws = [low + i for i in range(n)]
    right = sum(ws)
    mist = tidy([(n * low, "give all dogs the same weight, but they are all different"),
                 (right - ws[-1], "forget one of the dogs"),
                 (right + n, f"start with {low + 1} kg, but the lightest dog weighs {low} kg"),
                 (low + (n - 1) * (low + 1), "give the other dogs the same weight"),
                 (sum(low + 2 * i for i in range(n)), "make each dog 2 kg heavier than the one before"),
                 (right + 1, "make the heaviest dog heavier than it must be")], right)
    choices, ai = numeric_choices(right, mist, rng, unit="kg")
    text = (f"Lisa has {n} dogs. Each dog weighs a whole number of kilograms. No two of the dogs weigh the same. The lightest dog "
            f"weighs {low} kg.\n\nWhat is the smallest total weight the {n} dogs can have?")
    sol = (f"Each next dog is at least 1 kg heavier than the one before: {' + '.join(map(str, ws))} = {right} kg.")
    best = min(low + sum(c) for c in combinations(range(low + 1, low + 9), n - 1))
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=lambda i: int(choices[i].split()[0]) == best)


@variant(difficulty=1, key_idea="Take away the two heavy dogs, then split what is left into two different whole numbers.")
def top_two_known(rng, harder):
    """The two heaviest are given: how heavy is the third heaviest?"""
    while True:
        low = 1 if not harder else rng.randint(2, 5)
        extra = rng.choice([1, 2])                    # the two light ones: low and low + extra
        second = rng.randint(12, 30)
        heavy = second + rng.randint(1, 6)
        third = low + extra
        total = low + third + second + heavy
        left = low + third
        mist = tidy([(low, "give the lightest dog, not the third heaviest"),
                     (left, "give what is left for both light dogs together"),
                     (left // 2, "share what is left equally, but the dogs do not weigh the same"),
                     (total - heavy, "take away only the heaviest dog"),
                     (heavy - second, "take the difference between the two heavy dogs"),
                     (third + 1, "add 1 kg too many"), (total - second, "take away only the second heaviest dog")],
                    third)
        ways = solutions(4, total, low, second, heavy)
        if len(mist) >= 4 and len(ways) == 1:
            break
    choices, ai = numeric_choices(third, mist, rng, unit="kg")
    text = (f"Lisa has 4 dogs. Each dog weighs a whole number of kilograms. No two of the dogs weigh the same.{low_text(low)} "
            f"Their total weight is {total} kg. The heaviest dog weighs {heavy} kg and the second heaviest dog weighs "
            f"{second} kg.\n\nHow heavy is the third heaviest dog?")
    sol = (f"{total} − {heavy} − {second} = {left} kg are left for the two light dogs. Two different whole numbers"
           f"{f' that are at least {low}' if low > 1 else ''} with the sum {left}: only {low} and {third}. "
           f"The third heaviest dog weighs {third} kg.")
    return Question(text=text, choices=choices, answer=ai, solution=sol, check=the(1)(choices, ways))


@variant(difficulty=2, key_idea="The heaviest is at least 1 kg heavier than the second one; check that no more than that is possible.")
def three_dogs(rng, harder):
    """Three dogs: how heavy is the heaviest?"""
    low = rng.randint(2, 6) if not harder else rng.randint(5, 12)
    second = rng.randint(low + 5, 25 if not harder else 40)
    right = second + 1
    total = low + second + right
    mist = tidy([(second, "forget that no two dogs weigh the same"),
                 (total - second, "forget the lightest dog"),
                 (total - 2 * second, "take away the second heaviest dog twice"),
                 (second + 2, "make the heaviest dog 2 kg heavier; then too little is left for the lightest one"),
                 (low, "give the lightest dog"), (second - 1, "make the heaviest dog lighter than the second one")], right)
    choices, ai = numeric_choices(right, mist, rng, unit="kg")
    text = (f"Lisa has 3 dogs. Each dog weighs a whole number of kilograms. No two of the dogs weigh the same.{low_text(low)} "
            f"Their total weight is {total} kg. The second heaviest dog weighs {second} kg.\n\nHow heavy is the heaviest dog?")
    sol = (f"The other two weigh {total} − {second} = {total - second} kg together. The heaviest weighs at least {second + 1} kg "
           f"and the lightest at least {low} kg. {second + 1} + {low} = {total - second}, so it must be exactly that: "
           f"{right} kg.")
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=the(2)(choices, solutions(3, total, low, second)))


# ---------------------------------------------------------------- aligned variants
def four(rng, second, low, text, one, ones, heaviest=False):
    """Four weights: low, low + 1, second, second + 1."""
    third, heavy = low + 1, second + 1
    total = low + third + second + heavy
    left = low + third
    mist = tidy([(low, f"give the lightest {one}, not the third heaviest"),
                 (third + 1, f"let the two heaviest {ones} weigh the same"),
                 (left, f"give what is left for the two light {ones} together"),
                 (left + 1, f"let the heaviest {one} weigh {second} kg too and give all that is left"),
                 (third + 3, f"leave too much for the light {ones}: the heaviest {one} weighs at least {heavy} kg"),
                 (heavy, f"give the heaviest {one}")], third)
    if heaviest:
        mist = tidy([(second, f"forget that no two {ones} weigh the same"),
                     (total - second, f"forget the two light {ones}"),
                     (second + 2, f"make the heaviest {one} 2 kg heavier; then too little is left for the light ones"),
                     (second + low, f"count only one light {one} and forget the other one"),
                     (left, f"give what is left for the two light {ones}"),
                     (second - 1, f"make the heaviest {one} lighter than the second one")], heavy)
    right = heavy if heaviest else third
    choices, ai = numeric_choices(right, mist, rng, unit="kg")
    sol = (f"The heaviest {one} weighs at least {heavy} kg. {second} + {heavy} = {second + heavy}, so at most {total} − "
           f"{second + heavy} = {left} kg are left for the two light {ones}. Two different whole numbers"
           f"{f' that are at least {low}' if low > 1 else ''} make at least {low} + {third} = {left}. So the "
           f"{'heaviest' if heaviest else 'third heaviest'} {one} weighs {right} kg.")
    return Question(text=text.format(total=total, second=second, low=low), choices=choices, answer=ai, solution=sol,
                    check=the(3 if heaviest else 1)(choices, solutions(4, total, low, second)))


@variant(difficulty=3, key_idea="The heaviest dog weighs at least 1 kg more than the second one: see how little is left for the two light dogs.")
def contest(rng, harder):
    """The contest question (now and then it asks for the heaviest dog)."""
    heaviest = rng.random() < 0.35
    return four(rng, rng.randint(10, 45), 1,
                "Lisa has 4 dogs. Each of the 4 dogs weighs an integer number of kilograms (a whole number). No two of the dogs "
                "weigh the same. Their total weight is {total} kg. The second heaviest dog weighs {second} kg.\n\nHow heavy is "
                f"the {'heaviest' if heaviest else 'third heaviest'} dog?", "dog", "dogs", heaviest)


@variant(difficulty=3, key_idea="Make the heaviest one as light as the rules allow; what is left is just enough for the two light ones.")
def parcels(rng, harder):
    """Parcels that weigh at least some kilograms."""
    low = rng.randint(2, 6)
    return four(rng, rng.randint(low + 8, 35), low,
                "A postman has 4 parcels. Each parcel weighs a whole number of kilograms, and at least {low} kg. No two of the "
                "parcels weigh the same. Their total weight is {total} kg. The second heaviest parcel weighs {second} "
                "kg.\n\nHow heavy is the third heaviest parcel?", "parcel", "parcels")

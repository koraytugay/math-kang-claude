"""2022 Q17 (Canada, Grade 5-6) - number boxes: which results are possible?

Original: Werner chooses four of the numbers 2, 3, 4, 5 and 6 and writes one in each box so that the calculation is
correct.  [box] + [box] - [box] = [shaded box]   How many of the five numbers could Werner write in the rightmost
shaded box?  (A) 1 (B) 2 (C) 3 (D) 4 (E) 5
Answer (answer key): E. Each of the five numbers works, e.g. 3 + 4 - 5 = 2, 2 + 5 - 4 = 3, 3 + 6 - 5 = 4,
3 + 6 - 4 = 5, 4 + 5 - 3 = 6.

Core skill: work in order: put one number in the shaded box and look for a calculation with the other four numbers.
Turning it round helps: the first two boxes together = the last two boxes together. Traps: using a number twice,
stopping after a few tries, finding one solution and answering "1".

`check` tries every way to fill the boxes.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from itertools import permutations

from reportlab.lib import colors

from kangaroo import Fig, Question, variant
from kangaroo.choices import Choices, text_choices

META = {
    "source": "set-03/by_level/Grade_05-06/2022 Q17",
    "skill": "Test the numbers one by one in the shaded box, and look each time for a calculation with the other numbers",
    "topics": ["arithmetic", "logic"],
    "keywords": ["number boxes", "correct calculation", "try every number"],
    "sticker": ("🗳️", "Equation builder"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 1,
}

SHADE = colors.Color(0.85, 0.85, 0.85)
WORDS = {3: "three", 4: "four", 5: "five"}


# ---------------------------------------------------------------- every way to fill the boxes
def fills(nums, signs="+-"):
    """[(numbers in the boxes..., result)] with different numbers from nums."""
    out = []
    for p in permutations(nums, len(signs) + 2):
        v = p[0]
        for s, x in zip(signs, p[1:]):
            v = v + x if s == "+" else v - x
        if v == p[-1]:
            out.append(p)
    return out


def results(nums, signs="+-"):
    return sorted({p[-1] for p in fills(nums, signs)})


def write(p, signs="+-"):
    s = str(p[0])
    for sign, x in zip(signs, p[1:]):
        s += f" {'+' if sign == '+' else '−'} {x}"
    return f"{s} = {p[-1]}"


def boxes(signs="+-", given=None):
    given = given or {}
    marks = [s.replace("-", "–") for s in signs] + ["="]
    n = len(signs) + 2
    f = Fig(n * 1.9 - 0.9, 1, scale=24, margin=4)
    for i in range(n):
        f.rect(1.9 * i, 0, 1, 1, fill=SHADE if i == n - 1 else None, width=1.1)
        if i in given:
            f.text(1.9 * i + 0.5, 0.5, str(given[i]), size=14)
        if i < n - 1:
            f.text(1.9 * i + 1.45, 0.5, marks[i], size=15)
    return f.drawing()


def numbers(nums):
    return ", ".join(map(str, nums[:-1])) + f" and {nums[-1]}"


def pick_set(rng, top, good):
    """Five different numbers with good(nums)."""
    while True:
        nums = sorted(rng.sample(range(1, top + 1), 5))
        if good(nums):
            return nums


def count_question(rng, nums, signs, text):
    """How many of the numbers can be in the shaded box? Options 1 to 5."""
    res = results(nums, signs)
    right = len(res)
    ways = fills(nums, signs)
    lab = {}
    for v in range(1, 6):
        if v < right:
            lab[v - 1] = f"stop too early: {right - v} more of the numbers work{'s' if right - v == 1 else ''}"
            if v == 1:
                lab[v - 1] = "stop after the first calculation you find"
        elif v > right:
            lab[v - 1] = "count a number that does not work, or use a number twice"
    ex = "; ".join(write(next(p for p in ways if p[-1] == r), signs) for r in res)
    no = [n for n in nums if n not in res]
    sol = f"Try each number in the shaded box: {ex}."
    if no:
        sol += f" With {' or '.join(map(str, no))} in the shaded box nothing fits."
    sol += f" So {right} of the five numbers work{'s' if right == 1 else ''}."

    def check(i):
        n = 0
        for r in nums:                       # is there a calculation with result r?
            rest = [x for x in nums if x != r]
            if signs == "+":
                n += any(a + b == r for a in rest for b in rest if a != b)
            else:
                n += any(a + b == r + c for a in rest for b in rest for c in rest if len({a, b, c}) == 3)
        return n == i + 1

    return Question(text=text, figure=boxes(signs), choices=Choices([str(v) for v in range(1, 6)], lab), answer=right - 1,
                    solution=sol, check=check)


INTRO = "Werner chooses {k} of the numbers {nums} and writes one in each box so that the calculation is correct."


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Check two things: the calculation must be right, and no number may be used twice.")
def which_correct(rng, harder):
    """Which calculation follows the rules?"""
    while True:
        nums = pick_set(rng, 8 if not harder else 12, lambda n: len(fills(n)) >= 2)
        right = rng.choice(fills(nums))
        wrong = {}
        perms = list(permutations(nums, 4))
        rng.shuffle(perms)
        for a, b, c, d in perms:
            v = a + b - c
            if v != d and abs(v - d) <= 2:
                wrong.setdefault(write((a, b, c, d)), f"make a mistake: {a} + {b} − {c} is {v}")
            if len(wrong) == 2:
                break
        twice = [(a, b, c, a + b - c) for a in nums for b in nums for c in nums
                 if a != c and b != c and a + b - c in nums and len({a, b, c, a + b - c}) < 4]
        out = [(a, b, c, a + b - c) for a in nums for b in nums for c in nums
               if len({a, b, c}) == 3 and a + b - c > 0 and a + b - c not in nums]
        if len(wrong) == 2 and twice and out:
            break
    wrong[write(rng.choice(twice))] = "use a number twice"
    p = rng.choice(out)
    wrong[write(p)] = f"use {p[-1]}, which is not one of the five numbers"
    choices, ai = text_choices(write(right), list(wrong.items()), rng)
    text = INTRO.format(k="four", nums=numbers(nums)) + " He uses each number only once.\n\nWhich of these could he write?"
    sol = f"{write(right)} is correct and uses four different numbers of the five. The others have a mistake."

    def check(i):
        a, _, b, _, c, _, d = choices[i].split()
        v = list(map(int, (a, b, c, d)))
        return v[0] + v[1] - v[2] == v[3] and len(set(v)) == 4 and set(v) <= set(nums)

    return Question(text=text, figure=boxes(), choices=choices, answer=ai, solution=sol, check=check)


@variant(difficulty=1, key_idea="Turn it round: the first two boxes together must be as much as the last two boxes together.")
def missing_pair(rng, harder):
    """The first two numbers are given: which number goes in the shaded box?"""
    while True:
        nums = pick_set(rng, 8 if not harder else 14, lambda n: len(fills(n)) >= 2)
        a, b, c, d = rng.choice(fills(nums))
        # one more box is given: the one that is taken away
        if len({x for x in nums if x == a + b - c}) == 1:
            break
    lab = {}
    for i, v in enumerate(nums):
        if v == d:
            continue
        lab[i] = (f"use {v} twice" if v in (a, b, c) else f"make a mistake: {a} + {b} − {c} is not {v}")
    text = (INTRO.format(k="four", nums=numbers(nums)) + " Three boxes are already filled.\n\nWhich number must he write in the "
            "shaded box?")
    sol = f"{a} + {b} = {a + b}, and {a + b} − {c} = {d}."
    return Question(text=text, figure=boxes(given={0: a, 1: b, 2: c}), choices=Choices([str(v) for v in nums], lab),
                    answer=nums.index(d), solution=sol, check=lambda i: nums[i] + c == a + b)


@variant(difficulty=2, key_idea="Take the numbers one by one as the result, and look for two other numbers that make it.")
def sums_only(rng, harder):
    """box + box = shaded box: how many numbers can be the result?"""
    nums = pick_set(rng, 7 if not harder else 12, lambda n: 1 <= len(results(n, "+")) <= 4)
    text = INTRO.format(k="three", nums=numbers(nums)) + "\n\nHow many of the five numbers could he write in the shaded box?"
    return count_question(rng, nums, "+", text)


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="Put each of the five numbers in the shaded box, one after the other, and look for a calculation with the others.")
def contest(rng, harder):
    """The contest question."""
    want = rng.choice([4, 5])             # five numbers from 1 to 9 give 4 or 5 results (or none)
    nums = pick_set(rng, 9, lambda n: len(results(n)) == want)
    text = (INTRO.format(k="four", nums=numbers(nums)) + "\n\nHow many of the five numbers could Werner write in the rightmost "
            "shaded box?")
    return count_question(rng, nums, "+-", text)


@variant(difficulty=3, key_idea="Test every number in the shaded box: the first two boxes together must equal the last two together.")
def cannot_be(rng, harder):
    """Four of the five numbers can be in the shaded box: which one cannot?"""
    nums = pick_set(rng, 10, lambda n: len(results(n)) == 4)
    ways, res = fills(nums), results(nums)
    right = next(n for n in nums if n not in res)
    ex = {r: write(next(p for p in ways if p[-1] == r)) for r in res}
    lab = {i: f"miss a calculation that gives {v}: {ex[v]}" for i, v in enumerate(nums) if v != right}
    text = (INTRO.format(k="four", nums=numbers(nums)) + "\n\nWhich of the five numbers can he <b>not</b> write in the shaded "
            "box?")
    sol = "These work: " + "; ".join(ex[r] for r in res) + f". With {right} in the shaded box nothing fits."

    def check(i):
        rest = [x for x in nums if x != nums[i]]
        return not any(a + b == nums[i] + c for a in rest for b in rest for c in rest if len({a, b, c}) == 3)

    return Question(text=text, figure=boxes(), choices=Choices([str(v) for v in nums], lab), answer=nums.index(right),
                    solution=sol, check=check)

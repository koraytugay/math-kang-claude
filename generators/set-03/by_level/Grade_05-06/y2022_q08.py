"""2022 Q8 (Canada, Grade 5-6) - breaking spaghetti: which number of pieces is not possible?

Original: Giulia has one long strand of spaghetti she needs to make smaller. Every time she breaks one piece of
spaghetti, it becomes three pieces as shown in the picture. Which of the following numbers of pieces could she not
get?  (A) 13 (B) 17 (C) 20 (D) 23 (E) 25
Answer (answer key): C. One piece becomes three, so there are 2 more pieces each time: 1, 3, 5, 7, ... Only odd
numbers.

Core skill: one piece goes away and three come, so the number grows by 2, not by 3. Start at 1 and write down the
numbers. Traps: adding 3 each time, thinking that every piece is broken each time.

`check` breaks the spaghetti step by step and collects every number of pieces that can come out.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from reportlab.lib import colors

from kangaroo import Fig, Question, variant
from kangaroo.choices import Choices, numeric_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2022 Q8",
    "skill": "One piece goes away and three new ones come: see how many more pieces there are each time, and count on "
             "from the start",
    "topics": ["patterns", "counting", "logic"],
    "keywords": ["breaking spaghetti", "odd and even", "grows each time"],
    "sticker": ("🍝", "Spaghetti snapper"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 1,
}

YELLOW = colors.Color(0.97, 0.86, 0.3)


def picture():
    f = Fig(12, 4.4, scale=11, margin=4)
    f.rect(0, 4, 12, 0.35, fill=YELLOW, width=0.7)
    f.line((6, 3.6), (6, 2.6), width=1.1)
    f.poly([(6, 2.2), (5.75, 2.8), (6.25, 2.8)], fill=colors.black, width=0.5)
    f.rect(4.1, 1.5, 3.8, 0.35, fill=YELLOW, width=0.7)
    f.poly([(0.2, 0), (3.9, 1.45), (3.78, 1.78), (0.08, 0.33)], fill=YELLOW, width=0.7)
    f.poly([(11.8, 0), (8.1, 1.45), (8.22, 1.78), (11.92, 0.33)], fill=YELLOW, width=0.7)
    return f.drawing()


def reachable(start, top):
    """Every number of pieces up to `top`, breaking one piece at a time."""
    out, piece = {start}, start
    while piece <= top:
        piece = piece - 1 + 3
        out.add(piece)
    return out


RULE = "Every time she breaks one piece of spaghetti, it becomes three pieces, as shown in the picture."


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Breaking one piece gives 2 more pieces, because the old piece is gone.")
def after_breaks(rng, harder):
    """How many pieces after some breaks?"""
    b = rng.randint(3, 7) if not harder else rng.randint(8, 15)
    right = 1 + 2 * b
    mist = [(3 * b, "count 3 new pieces each time, but the broken piece is gone"),
            (3 * b + 1, "add 3 pieces each time to the first one"), (2 * b, "forget the piece she started with"),
            (b + 1, "add only 1 piece each time"), (right + 2, "break one time too many"),
            (right - 2, "break one time too few")]
    choices, ai = numeric_choices(right, mist, rng, unit="pieces")
    text = f"Giulia has one long strand of spaghetti. {RULE} She does this {b} times.\n\nHow many pieces does she have then?"
    sol = (f"One piece goes away and three come: 2 more pieces each time. She starts with 1 piece: "
           f"1 + {b} × 2 = {right} pieces.")
    n = 1
    for _ in range(b):
        n = n - 1 + 3
    return Question(text=text, figure=picture(), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, n))


@variant(difficulty=1, key_idea="Start at 1 piece and count on by the number of extra pieces until you reach the goal.")
def how_many_breaks(rng, harder):
    """How many times did she break a piece?"""
    b = rng.randint(4, 8) if not harder else rng.randint(9, 16)
    n = 1 + 2 * b
    mist = [(n - 1, "count 1 more piece each time"), (n, "give the number of pieces, not of breaks"),
            (b + 1, "count one break too many"), (b - 1, "stop one break too early"),
            (n // 3, "count 3 more pieces each time")]
    choices, ai = numeric_choices(b, mist, rng, unit="times")
    text = (f"Giulia has one long strand of spaghetti. {RULE} In the end she has {n} pieces.\n\nHow many times did she break "
            "a piece?")
    sol = f"Each break gives 2 more pieces. From 1 piece to {n} pieces there are {n - 1} more: {n - 1} ÷ 2 = {b} times."
    k, p = 0, 1
    while p < n:
        k, p = k + 1, p + 2
    return Question(text=text, figure=picture(), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, k))


def pick_numbers(rng, start, odd_one_out_possible, lo, hi):
    """Five numbers in order; exactly one is possible (or exactly one is not)."""
    can = reachable(start, hi)
    yes = [v for v in range(lo, hi + 1) if v in can]
    no = [v for v in range(lo, hi + 1) if v not in can]
    one, four = (yes, no) if odd_one_out_possible else (no, yes)
    right = rng.choice(one)
    nums = sorted([right] + rng.sample(four, 4))
    return nums, nums.index(right)


def options(rng, start, can_ask, lo, hi):
    nums, ai = pick_numbers(rng, start, can_ask, lo, hi)
    begin = f"{start}, {start + 2}, {start + 4}"
    if can_ask:
        lab = {i: f"forget to start at {start} and count on by 2 ({begin}, ...): {v} is skipped"
               for i, v in enumerate(nums) if i != ai}
    else:
        lab = {i: f"miss that she reaches {v} by counting on by 2 from {start} ({begin}, ...)"
               for i, v in enumerate(nums) if i != ai}
    can = reachable(start, hi)
    check = lambda i: (int(nums[i]) in can) == can_ask
    return nums, ai, Choices([str(v) for v in nums], lab), check


@variant(difficulty=2, key_idea="Write down the numbers of pieces from the start: 1, 3, 5, ... and look for the options.")
def could_get(rng, harder):
    """Which small number can she get?"""
    lo, hi = (4, 14) if not harder else (10, 24)
    nums, ai, choices, check = options(rng, 1, True, lo, hi)
    text = (f"Giulia has one long strand of spaghetti. {RULE}\n\nWhich of the following numbers of pieces <b>could</b> she "
            "get?")
    sol = (f"There are 2 more pieces each time: 1, 3, 5, 7, ... These are the odd numbers, and {nums[ai]} is the only odd "
           "number here.")
    return Question(text=text, figure=picture(), choices=choices, answer=ai, solution=sol, check=check)


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="The number of pieces always grows by the same amount: what do all the numbers you can get have in common?")
def contest(rng, harder):
    """The contest question."""
    nums, ai, choices, check = options(rng, 1, False, 11, 30 if not harder else 40)
    text = ("Giulia has one long strand of spaghetti she needs to make smaller. Every time she breaks one piece of "
            "spaghetti, it becomes three pieces, as shown in the picture.\n\nWhich of the following numbers of pieces could "
            "she <b>not</b> get?")
    sol = (f"One piece goes away and three come, so there are 2 more pieces each time: 1, 3, 5, 7, ... Only odd numbers are "
           f"possible, and {nums[ai]} is even.")
    return Question(text=text, figure=picture(), choices=choices, answer=ai, solution=sol, check=check)


@variant(difficulty=3, key_idea="Begin with the number of strands at the start, and see which numbers you reach by counting on.")
def more_strands(rng, harder):
    """She starts with 2, 3 or 4 strands."""
    s = rng.choice([2, 2, 3, 4])
    word = {2: "two", 3: "three", 4: "four"}[s]
    nums, ai, choices, check = options(rng, s, False, 11, 30)
    text = (f"Giulia has {word} long strands of spaghetti. Every time she breaks one piece of spaghetti, it becomes three "
            "pieces, as shown in the picture.\n\nWhich of the following numbers of pieces could she <b>not</b> get?")
    kind, other = ("even", "odd") if s % 2 == 0 else ("odd", "even")
    sol = (f"There are 2 more pieces each time, and she starts with {s}: {s}, {s + 2}, {s + 4}, ... Only {kind} numbers are "
           f"possible, and {nums[ai]} is {other}.")
    return Question(text=text, figure=picture(), choices=choices, answer=ai, solution=sol, check=check)

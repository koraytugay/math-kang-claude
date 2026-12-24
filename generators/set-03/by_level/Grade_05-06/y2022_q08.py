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

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices, numeric_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2022 Q8",
    "skill": "One piece goes away and three new ones come: see how many more pieces there are each time, and count on "
             "from the start",
    "topics": ["patterns", "counting", "logic"],
    "keywords": ["breaking spaghetti", "odd and even", "grows each time"],
    "sticker": ("🍝", "Spaghetti snapper"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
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


# ---------------------------------------------------------------- the animation (practice website)
def animate_breaks(start, hi, end, goal=None, options=(), possible=True):
    """Break pieces (above) and colour the numbers of pieces on the strip (below).
    goal: stop there; options: numbers to look at when all numbers are coloured."""
    cols = 10
    rows = -(-hi // cols)
    W, strip = 20, rows * 1.9
    sc = anim.Scene(W, strip + 7.4, scale=20, margin=12)
    cell = lambda k: ((k - 1) % cols * 2, strip - 1.9 * ((k - 1) // cols + 1))                                          # noqa: E731
    for k in range(1, hi + 1):
        x, y = cell(k)
        sc.actor(f"n{k}", [anim.rect(0.1, 0.05, 1.8, 1.8, fill="#ffffff"), anim.text(1, 0.95, k, 15)], x=x, y=y)
    slots = [(1 + 6.4 * (i % 3), strip + 6.4 - 1.05 * (i // 3)) for i in range(15)]
    shown = 3 if goal is None else min(3, (goal - start) // 2)

    def noodle(name, slot, long=5, o=1, fill="#ffe08a"):
        sc.actor(name, [anim.rect(0, 0, long, 0.42, fill=fill)], x=slots[slot][0], y=slots[slot][1], o=o)
    for i in range(start):
        noodle(f"p{i}", i)
    n = start
    plan = []
    for b in range(shown):                                              # one old piece goes, three come
        old = f"p{n - 1}"
        for j, slot in enumerate((n - 1, n, n + 1)):
            noodle(f"b{b}{j}", slot, long=2.2, o=0, fill="#ffb35c")
        plan.append((old, [f"b{b}{j}" for j in range(3)], n))
        n += 2
        # from now on the pieces have the names of their places
        sc_names = {n - 3: f"b{b}0", n - 2: f"b{b}1", n - 1: f"b{b}2"}
        plan[-1] += (sc_names,)
    word = "1 long piece" if start == 1 else f"{start} pieces"
    sc.step(f"She starts with {word}. Colour the {start} on the strip.", [anim.move(f"n{start}", f="#ffe08a")])
    names = {i: f"p{i}" for i in range(start)}
    now = start
    for b, (_, new, at_, places) in enumerate(plan):
        old = names[now - 1]
        now += 2
        say = ("Break a piece: the old one goes away and three new ones come. That is only 2 more: " if b == 0 else "Break a piece again: ")
        sc.step(say + f"{now - 2} + 2 = {now} pieces.", [anim.move(old, o=0), anim.move(new, o=1)], [anim.move(f"n{now}", f="#ffe08a")])
        names.update(places)
    more = list(range(now + 2, (goal or hi) + 1, 2))
    if more:
        sc.step("Go on in the same way: 2 more every time." if goal is None else f"Go on in the same way, 2 more every time, up to {goal}.",
                *[[anim.move(f"n{k}", f="#ffe08a")] for k in more], ms=220)
    marked = [k for k in options if (k in reachable(start, hi)) == possible]
    sc.step(end, *([[anim.move([f"n{k}" for k in marked], f="#8fd47f" if possible else "#ff9d8f")]] if marked else []))
    return sc.data


def _kind(start):
    return ("odd", "even") if start % 2 else ("even", "odd")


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
    scene = animate_breaks(1, right, f"She broke {b} times: 1 + {b} × 2 = {right} pieces.", goal=right)
    return Question(text=text, animation=scene,
                    figure=picture(), choices=choices, answer=ai, solution=sol,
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
    scene = animate_breaks(1, n, f"From 1 to {n} there are {n - 1} more pieces, 2 for every break: {n - 1} ÷ 2 = {b} times.", goal=n)
    return Question(text=text, animation=scene,
                    figure=picture(), choices=choices, answer=ai, solution=sol,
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
    scene = animate_breaks(1, hi, f"She can get only the yellow numbers, the odd ones. {nums[ai]} (green) is one of them.", options=nums)
    return Question(text=text, animation=scene,
                    figure=picture(), choices=choices, answer=ai, solution=sol, check=check)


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
    scene = animate_breaks(1, max(nums), f"She can get only the yellow numbers, the odd ones. {nums[ai]} (red) is even: she can never get it.", options=nums, possible=False)
    return Question(text=text, animation=scene,
                    figure=picture(), choices=choices, answer=ai, solution=sol, check=check)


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
    scene = animate_breaks(s, max(nums), f"She can get only the yellow numbers, the {_kind(s)[0]} ones. {nums[ai]} (red) is {_kind(s)[1]}: she can never get it.", options=nums, possible=False)
    return Question(text=text, animation=scene,
                    figure=picture(), choices=choices, answer=ai, solution=sol, check=check)

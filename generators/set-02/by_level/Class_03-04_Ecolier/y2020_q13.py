"""2020 Q13 (IKMC, Class 3-4 Ecolier) - going up and down the same stairs: where do they meet?

Original: Every time the kangaroo goes up 7 steps, the rabbit goes down 3 steps. [Picture: a staircase
with steps numbered 1, 2, 3, ... 99, 100; the kangaroo stands at the bottom, below step 1, the rabbit
on the top step, 100.] On which step do they meet?
(A) 53  (B) 60  (C) 63  (D) 70  (E) 73      Answer key (Ecolier row): D.

Solution: each time, the two of them get 7 + 3 = 10 steps closer. There are 100 steps between them,
so they meet after 100 : 10 = 10 times. The kangaroo has then gone up 10 x 7 = 70 steps: step 70
(the rabbit has gone down 10 x 3 = 30 steps from 100: also 70).

Core skill: when two move towards each other, add their moves: together they close the gap by
7 + 3 each time. Traps: meeting "in the middle" (50), counting the turns (10), counting only the
rabbit's share (30), stopping one turn too early (63).

Answer checks walk the two animals turn by turn until they stand on the same step.
"""
from kangaroo import Fig, Question, numeric_choices, value_check, variant

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q13",
    "skill": "Moving towards each other: add the two moves - together they get that many steps closer each time. "
             "Find how many times it takes, then where the one from the bottom is",
    "topics": ["arithmetic", "logic"],
    "keywords": ["meeting on stairs", "towards each other", "closer each time"],
    "sticker": ("🐇", "Bunny chaser"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 2,
}

PAIRS = [("kangaroo", "rabbit"), ("cat", "mouse"), ("bear", "fox"), ("frog", "snail"), ("dog", "duck")]


def steps(n):
    return f"{n} {'step' if n == 1 else 'steps'}"


# ------------------------------------------------------------------ the picture
def stairs(top, low_name, high_name, start=0):
    """Two pieces of the staircase: the bottom steps (1, 2, 3, or around `start`) and the top ones,
    with the animals' names where they stand."""
    W, H = 1.3, 0.8
    f = Fig(14, 7.4, max_px=260, margin=6, font_size=10)

    def piece(x0, y0, first):
        x, y = x0, y0
        f.line((x0 - 1.0, y0), (x0, y0), width=1.0)
        f.line((x0 - 1.6, y0), (x0 - 1.0, y0), dash=True, width=0.8)
        for i in range(3):
            f.line((x, y), (x, y + H), width=1.0)
            f.line((x, y + H), (x + W, y + H), width=1.0)
            f.text(x + W / 2, y + H / 2, str(first + i), size=9)
            x, y = x + W, y + H
        f.line((x, y), (x + 0.8, y), dash=True, width=0.8)
        return x, y

    if start == 0:
        piece(2.6, 0.3, 1)
        f.text(2.3, 0.75, low_name, anchor="end", italic=True)
    else:
        piece(2.6, 0.3, start - 1)
        f.text(2.6 + 1.5 * W, 0.3 + 2 * H + 0.45, low_name, italic=True)
    x, y = piece(8.2, 4.4, top - 2)
    f.text(x - W / 2, y + 0.45, high_name, italic=True)
    return f.drawing()


# ------------------------------------------------------------------ answer check
def walk(top, up, down, start=0):
    """Move turn by turn; return the step where they stand together (None if they pass each other)."""
    low, high = start, top
    while low < high:
        low, high = low + up, high - down
    return low if low == high else None


def meet_mistakes(top, up, down, start=0):
    turns = (top - start) // (up + down)
    meet = start + turns * up
    return [((top + start) // 2, "think they meet in the middle"),
            (start + turns * down, "use the steps of the one coming down"),
            (meet - up, "stop one turn too early"),
            (meet + down, "add the steps of the one coming down once more"),
            (turns, "count the turns instead of the steps")]


def pick(rng, tops, ups, downs, start=0):
    for _ in range(500):
        top, up, down = rng.choice(tops), rng.choice(ups), rng.choice(downs)
        if up != down and (top - start) % (up + down) == 0 and (top - start) // (up + down) >= 3:
            return top, up, down
    raise RuntimeError("no stairs found")


def setup(a, b, up, down, top, start=0):
    where = "at the bottom of the stairs, below step 1" if start == 0 else f"on step {start}"
    return (f"The {a} stands {where}, and the {b} stands on the top step, {top}. Every time the {a} goes up "
            f"{steps(up)}, the {b} goes down {steps(down)}.")


# ------------------------------------------------------------------ questions
@variant(difficulty=1, rungs=("aligned", "harder"))
def where_they_meet(rng, harder):
    """The contest question: on which step do they meet?"""
    a, b = PAIRS[0] if rng.random() < 0.4 else rng.choice(PAIRS)
    top, up, down = pick(rng, range(120, 241, 10) if harder else [60, 70, 80, 90, 100],
                         range(8, 13) if harder else range(4, 9), range(2, 6))
    turns = top // (up + down)
    meet = turns * up
    choices, ai = numeric_choices(meet, meet_mistakes(top, up, down), rng, lo=1)
    text = setup(a, b, up, down, top) + "\n\nOn which step do they meet?"
    sol = (f"Each time they get {up} + {down} = {up + down} steps closer. {top} ÷ {up + down} = {turns} times. "
           f"The {a} goes up {turns} x {up} = {meet} steps: step {meet} (the {b}: {top} - {turns} x {down} = {meet}).")
    return Question(text=text, figure=stairs(top, a, b), choices=choices, answer=ai, solution=sol, difficulty=1,
                    check=value_check(choices, walk(top, up, down)))


@variant(difficulty=2, rungs=("aligned", "harder"))
def how_far_down(rng, harder):
    """The same walk, but the question is about the one coming down: how many steps has it gone down?"""
    a, b = rng.choice(PAIRS)
    top, up, down = pick(rng, range(120, 241, 10) if harder else [60, 70, 80, 90, 100],
                         range(6, 12) if harder else range(4, 9), range(2, 6))
    turns = top // (up + down)
    meet = turns * up
    gone = top - walk(top, up, down)
    mistakes = [(meet, f"give the step where they meet"), (top // 2, "think they meet in the middle"),
                (turns, "count the turns instead of the steps"), (gone - down, "stop one turn too early")]
    choices, ai = numeric_choices(turns * down, mistakes, rng, lo=1, unit=("step", "steps"))
    text = setup(a, b, up, down, top) + f"\n\nWhen they meet, how many steps has the {b} gone down?"
    sol = (f"Each time they get {up + down} steps closer, so they meet after {top} ÷ {up + down} = {turns} times. "
           f"The {b} has gone down {turns} x {down} = {turns * down} steps (to step {meet}).")
    return Question(text=text, figure=stairs(top, a, b), choices=choices, answer=ai, solution=sol, difficulty=2,
                    check=value_check(choices, gone))


@variant(difficulty=1, rungs=("easier", "easier"))
def short_stairs(rng, harder):
    """Easier: a short staircase and small moves, so the walk can even be done step by step."""
    a, b = rng.choice(PAIRS)
    top, up, down = pick(rng, range(24, 41, 2) if harder else range(12, 25, 2), range(2, 5), range(1, 3))
    turns = top // (up + down)
    meet = turns * up
    choices, ai = numeric_choices(meet, meet_mistakes(top, up, down), rng, lo=1)
    text = setup(a, b, up, down, top) + "\n\nOn which step do they meet?"
    sol = (f"Each time they get {up} + {down} = {up + down} steps closer. {top} ÷ {up + down} = {turns} times, "
           f"so the {a} is on step {turns} x {up} = {meet}.")
    return Question(text=text, figure=stairs(top, a, b), choices=choices, answer=ai, solution=sol, difficulty=1,
                    check=value_check(choices, walk(top, up, down)))


@variant(difficulty=3)
def how_fast_down(rng, harder):
    """Turned round: we know where they meet - how many steps does the one coming down take each time?"""
    a, b = rng.choice(PAIRS)
    top, up, down = pick(rng, range(120, 241, 10) if harder else [60, 70, 80, 90, 100],
                         range(5, 12), range(2, 7))
    meet = walk(top, up, down)
    turns = meet // up
    mistakes = [(up, f"give the {a}'s steps"), (turns, "give the number of times instead of the steps"),
                *([((top - meet) // (turns + 1), "count one time too many")] if (top - meet) % (turns + 1) == 0
                  else [])]
    choices, ai = numeric_choices(down, mistakes, rng, lo=1, unit=("step", "steps"))
    text = (f"The {a} stands at the bottom of the stairs, below step 1, and the {b} stands on the top step, {top}. "
            f"Every time the {a} goes up {steps(up)}, the {b} goes down a few steps (the same number every time). "
            f"They meet on step {meet}.\n\nHow many steps does the {b} go down each time?")
    sol = (f"The {a} went up {meet} steps, {up} at a time: {meet} ÷ {up} = {turns} times. In those {turns} times the "
           f"{b} went down from {top} to {meet}: {top - meet} steps, so {top - meet} ÷ {turns} = {down} each time.")
    ok = [d for d in range(1, top) if walk(top, up, d) == meet]
    return Question(text=text, figure=stairs(top, a, b), choices=choices, answer=ai, solution=sol, difficulty=3,
                    check=value_check(choices, ok[0] if len(ok) == 1 else -1))


@variant(difficulty=3)
def head_start(rng, harder):
    """Twist: the one going up starts part of the way up, so the gap is not the whole staircase."""
    a, b = rng.choice(PAIRS)
    for _ in range(500):
        start = rng.choice(range(10, 41, 2) if harder else range(4, 21, 2))
        top, up, down = rng.choice(range(80, 161, 10) if harder else [50, 60, 70, 80, 90, 100]), \
            rng.choice(range(5, 10)), rng.choice(range(2, 6))
        if up != down and (top - start) % (up + down) == 0 and (top - start) // (up + down) >= 3 \
                and top % (up + down) != 0:
            break
    else:
        raise RuntimeError("no stairs found")
    gap = top - start
    turns = gap // (up + down)
    meet = start + turns * up
    mistakes = meet_mistakes(top, up, down, start) + [(turns * up, f"forget that the {a} starts on step {start}")]
    choices, ai = numeric_choices(meet, mistakes, rng, lo=1)
    text = setup(a, b, up, down, top, start) + "\n\nOn which step do they meet?"
    sol = (f"Between them are {top} - {start} = {gap} steps. Each time they get {up + down} closer: "
           f"{gap} ÷ {up + down} = {turns} times. The {a} goes up {turns} x {up} = {turns * up} steps from step "
           f"{start}: step {meet}.")
    return Question(text=text, figure=stairs(top, a, b, start), choices=choices, answer=ai, solution=sol,
                    difficulty=3, check=value_check(choices, walk(top, up, down, start)))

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
from kangaroo import Fig, Question, anim, numeric_choices, value_check, variant

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q13",
    "skill": "Moving towards each other: add the two moves - together they get that many steps closer each time. "
             "Find how many times it takes, then where the one from the bottom is",
    "topics": ["arithmetic", "logic"],
    "keywords": ["meeting on stairs", "towards each other", "closer each time"],
    "sticker": ("🐇", "Bunny chaser"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 5,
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


# ---------------------------------------------------------------- the animation (practice website)
FACE = {"kangaroo": "🦘", "rabbit": "🐇", "cat": "🐈", "mouse": "🐁", "bear": "🐻", "fox": "🦊", "frog": "🐸", "snail": "🐌",
        "dog": "🐕", "duck": "🦆"}


def animate_walk(a, b, low, high, up, down, end, begin=None, same_way=False, last_first=False):
    """a goes up from step low, b starts on step high and goes down (same_way: up). last_first: first a alone, then b
    (the steps of b are not known yet). end: the last caption."""
    turns = (high - low) // (up - down if same_way else up + down)
    top = low + turns * up if same_way else high
    W, H = 13, (4.6 if a in FACE else 0)
    sc = anim.Scene(W, H + 2.6, scale=34, margin=10)
    at = lambda s: 0.9 + (W - 1.8) * s / top                                                    # noqa: E731
    floor = lambda s: 0.3 + H * s / top                                                         # noqa: E731
    n = 22
    steps_ = [(at(0), 0)]
    for i in range(n):
        steps_ += [(at(top * i / n), floor(top * (i + 0.5) / n)), (at(top * (i + 1) / n), floor(top * (i + 0.5) / n))]
    sc.actor("stairs", [anim.poly(steps_ + [(at(top), 0)], fill="#dfe3e8")])
    b_at = lambda j: high + (j if same_way else -j) * down                                      # noqa: E731
    for who, side, pos in (("a", -0.5, lambda j: low + j * up), ("b", 0.5, b_at)):
        for j in range(turns + 1):
            sc.actor(f"{who}{j}", [anim.text(0, 0, pos(j), 17)], x=at(pos(j)) + side, y=floor(pos(j)) + 1.75,
                     o=0 if j else 1)
    sc.actor("a", [anim.text(0, 0, FACE.get(a, "🚶"), 30, mirror=True)], x=at(low) - 0.45, y=floor(low) + 0.85)
    sc.actor("b", [anim.text(0, 0, FACE.get(b, "🚶"), 30, mirror=same_way)], x=at(high) + 0.45, y=floor(high) + 0.85)

    def go(who, j):
        s = low + j * up if who == "a" else b_at(j)
        return [anim.move(who, x=at(s) + (-0.45 if who == "a" else 0.45), y=floor(s) + 0.85, hop=0.5),
                anim.move(f"{who}{j - 1}", o=0), anim.move(f"{who}{j}", o=1)]
    gap, both = high - low, abs(up - down) if same_way else up + down
    fast = min(800, 5000 // max(1, turns - 2))
    A, B = a if a not in FACE else f"the {a}", b if b not in FACE else f"the {b}"
    unit = "steps" if a in FACE else "stones"
    big = lambda s: s[0].upper() + s[1:]                                                        # noqa: E731
    sc.step(begin or f"Between {A} and {B} there are {gap} {unit}.")
    if last_first:
        sc.step(f"{big(A)} goes up {up} each time, until step {low + turns * up}: {turns * up} ÷ {up} = {turns} times.",
                *[go("a", j) for j in range(1, turns + 1)], ms=min(800, 5000 // turns))
        sc.step(f"In the same {turns} times {B} comes down from {high} to {b_at(turns)}. That is {turns * down} steps in {turns} "
                "equal moves.", *[go("b", j) for j in range(1, turns + 1)], ms=min(800, 5000 // turns))
    else:
        why = (f"{A} goes up {up} and {B} goes up {down}: only {up} - {down} = {both} closer." if same_way else
               f"{A} moves {up} and {B} moves {down}: together {up} + {down} = {both} {unit} closer.")
        sc.step("The first time: " + why, go("a", 1) + go("b", 1), ms=1400)
        sc.step(f"The second time: {both} closer again. {gap - 2 * both} {unit} are left between them.", go("a", 2) + go("b", 2), ms=1400)
        sc.step(f"{both} closer every time: {gap} ÷ {both} = {turns}. After {turns} times nothing is left between them.",
                *[go("a", j) + go("b", j) for j in range(3, turns + 1)], ms=fast)
    sc.step(end)
    return sc.data


# ------------------------------------------------------------------ questions
@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Add the two moves: together they get that many steps closer each time; find how many times, then where the one from the bottom is.")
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
    scene = animate_walk(a, b, 0, top, up, down, f"In {turns} times the {a} has gone up {turns} × {up} = {meet} steps. They meet on "
                         f"step {meet}.")
    return Question(text=text, animation=scene,
                    figure=stairs(top, a, b), choices=choices, answer=ai, solution=sol, difficulty=1,
                    check=value_check(choices, walk(top, up, down)))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Add the two moves to see how much closer they get each time; find how many times, then how far the one coming down went.")
def how_far_down(rng, harder):
    """The same walk, but the question is about the one coming down: how many steps has it gone down?"""
    a, b = rng.choice(PAIRS)
    top, up, down = pick(rng, range(120, 241, 10) if harder else [60, 70, 80, 90, 100],
                         range(6, 12) if harder else range(4, 9), range(2, 6))
    turns = top // (up + down)
    meet = turns * up
    gone = top - walk(top, up, down)
    mistakes = [(meet, "give the place where they meet"), (top // 2, "think they meet in the middle"),
                (turns, "count how many times they move instead of how far"), (gone - down, "stop one time too early")]
    if rng.random() < 0.5:                      # the same walk on a path of numbered stones, no stairs
        p, q = rng.sample(["Ali", "Bea", "Kai", "Lena", "Omar", "Ida"], 2)
        choices, ai = numeric_choices(turns * down, mistakes, rng, lo=1, unit=("stone", "stones"))
        text = (f"A path has stepping stones numbered 1 to {top}. {p} stands just before stone 1 and {q} stands on "
                f"stone {top}. They walk towards each other: every time {p} walks {up} stones towards stone {top}, {q} "
                f"walks {down} stones towards stone 1.\n\nWhen they meet, how many stones has {q} walked?")
        sol = (f"Each time they get {up} + {down} = {up + down} stones closer, so they meet after {top} ÷ {up + down} = "
               f"{turns} times. {q} has walked {turns} x {down} = {turns * down} stones (to stone {meet}).")
        fig = None
    else:
        choices, ai = numeric_choices(turns * down, mistakes, rng, lo=1, unit=("step", "steps"))
        text = setup(a, b, up, down, top) + f"\n\nWhen they meet, how many steps has the {b} gone down?"
        sol = (f"Each time they get {up + down} steps closer, so they meet after {top} ÷ {up + down} = {turns} times. "
               f"The {b} has gone down {turns} x {down} = {turns * down} steps (to step {meet}).")
        fig = stairs(top, a, b)
    scene = animate_walk(p if fig is None else a, q if fig is None else b, 0, top, up, down,
                         f"{q if fig is None else 'The ' + b} moved {turns} times, {down} each time: {turns} × {down} = {turns * down} "
                         f"{'stones' if fig is None else 'steps'}.")
    return Question(text=text, animation=scene,
                    figure=fig, choices=choices, answer=ai, solution=sol, difficulty=2,
                    check=value_check(choices, gone))


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Add the two moves: together they get that many steps closer each time, so share out the distance between them.")
def how_many_times(rng, harder):
    """Easier: only the middle step - how many times do they move before they meet?"""
    a, b = rng.choice(PAIRS)
    top, up, down = pick(rng, [60, 70, 80, 90, 100] if harder else range(20, 49, 2),
                         range(4, 9) if harder else range(2, 5), range(1, 4))
    turns = top // (up + down)
    mistakes = [(top // up, f"count only the {a}'s steps"), (top // down if top % down == 0 else turns + 2,
                                                             f"count only the {b}'s steps"),
                (turns * up, "give the step where they meet"), (turns - 1, "stop one time too early")]
    choices, ai = numeric_choices(turns, mistakes, rng, lo=1, unit=("time", "times"))
    text = (setup(a, b, up, down, top) + f"\n\nHow many times does the {a} go up until they meet?")
    sol = (f"Each time they get {up} + {down} = {up + down} steps closer. The {top} steps between them are gone after "
           f"{top} ÷ {up + down} = {turns} times.")
    n = 0
    lo, hi = 0, top
    while lo < hi:                               # walk it: count the moves
        lo, hi, n = lo + up, hi - down, n + 1
    scene = animate_walk(a, b, 0, top, up, down, f"The {a} went up {turns} times until they met.")
    return Question(text=text, animation=scene,
                    figure=stairs(top, a, b), choices=choices, answer=ai, solution=sol, difficulty=1,
                    check=value_check(choices, n if lo == hi else -1))


@variant(difficulty=3,
         key_idea="When both go the same way, the gap closes only by the difference of their moves.")
def catch_up(rng, harder):
    """The contrast: both go UP, the faster one catches the slower one - the gap closes by the difference."""
    a, b = rng.choice(PAIRS)
    for _ in range(500):
        fast, slow = rng.choice(range(5, 11)), rng.choice(range(2, 5))
        start = rng.choice(range(20, 61, 2) if harder else range(8, 31, 2))
        if fast > slow and start % (fast - slow) == 0 and 2 <= start // (fast - slow) <= 12:
            break
    turns = start // (fast - slow)
    meet = turns * fast
    mistakes = [(meet - fast, "stop one time too early"), (start, f"give the {b}'s starting step"),
                (turns, "count the times instead of the steps")]
    if start % (fast + slow) == 0:
        mistakes.append((start // (fast + slow) * fast, "add the two moves, as if they walked towards each other"))
    choices, ai = numeric_choices(meet, mistakes, rng, lo=1)
    text = (f"The {a} stands at the bottom of a very long staircase, below step 1. The {b} stands on step {start}. "
            f"Now both go up: every time the {a} goes up {steps(fast)}, the {b} goes up {steps(slow)}."
            f"\n\nOn which step does the {a} catch up with the {b}?")
    sol = (f"They go the same way, so each time the gap gets smaller by {fast} - {slow} = {fast - slow} steps (not "
           f"{fast} + {slow}). The gap of {start} steps is gone after {start} ÷ {fast - slow} = {turns} times: the "
           f"{a} is on step {turns} x {fast} = {meet}.")
    lo, hi = 0, start
    while lo < hi:                               # walk it
        lo, hi = lo + fast, hi + slow
    scene = animate_walk(a, b, 0, start, fast, slow, f"In {turns} times the {a} has gone up {turns} × {fast} = {meet} steps. It catches "
                         f"up on step {meet}.", same_way=True)
    return Question(text=text, animation=scene,
                    figure=None, choices=choices,
                    answer=ai, solution=sol, difficulty=3, check=value_check(choices, lo if lo == hi else -1))


@variant(difficulty=3,
         key_idea="Find how many times they moved from where the one going up is, then share out the steps the other came down.")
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
    scene = animate_walk(a, b, 0, top, up, down, f"{top - meet} ÷ {turns} = {down}: the {b} goes down {steps(down)} each time.",
                         begin=f"The {a} starts below step 1, the {b} on step {top}. They meet on step {meet}.", last_first=True)
    return Question(text=text, animation=scene,
                    figure=stairs(top, a, b), choices=choices, answer=ai, solution=sol, difficulty=3,
                    check=value_check(choices, ok[0] if len(ok) == 1 else -1))


@variant(difficulty=3,
         key_idea="Only the gap between them counts: take the head start away first, then add the two moves.")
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
    scene = animate_walk(a, b, start, top, up, down, f"In {turns} times the {a} has gone up {turns} × {up} = {turns * up} steps. It "
                         f"started on step {start}, so they meet on step {start} + {turns * up} = {meet}.",
                         begin=f"The {a} is already on step {start}. Between the two there are {top} - {start} = {gap} steps.")
    return Question(text=text, animation=scene,
                    figure=stairs(top, a, b, start), choices=choices, answer=ai, solution=sol,
                    difficulty=3, check=value_check(choices, walk(top, up, down, start)))

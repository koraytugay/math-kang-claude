"""2023 Q17 (Canada, Grade 5-6) - turning the top blocks of a stack upside down: fewest moves to sort it.

Original: Goran has four blocks stacked like this: [top to bottom: small blue, long green, orange, red].
He wants the blocks to be stacked as: [top to bottom: blue, orange, red, green - smallest on top, a pyramid].
In a single move, Goran can take some, or all, of the blocks from the top of the stack and place them upside
down on the stack. [Picture: the pyramid with its top 3 blocks lifted off and put back upside down.]
What is the smallest number of moves he needs to make to get the correct order?
(A) 2  (B) 3  (C) 4  (D) 5  (E) 6
Answer (answer key): B = 3. Sizes top to bottom 1, 4, 2, 3. Turn the top 2 over (4 on top: 4, 1, 2, 3), turn all
4 over (3, 2, 1, 4: the big one is at the bottom), turn the top 3 over (1, 2, 3, 4). Two moves are not enough.

Core skill: a move turns the top part over, so the block at the bottom of that part comes to the top. Put the
biggest block in place first: bring it to the top, then turn the whole stack over. Kids count the blocks in the
wrong place, or think a move swaps two blocks.

Our blocks are grey boxes of different widths with their size number (1 = smallest) written on them, so
the pictures work in black and white. `check` finds the fewest moves by trying every possible move
(breadth-first search), or turns the drawn stacks over move by move.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices, numeric_choices, value_check
from kangaroo.figures import row

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q17",
    "skill": "A move turns the top part over, so its bottom block comes to the top. Put the biggest block in "
             "place first: bring it to the top, then turn everything above its place over",
    "topics": ["logic", "spatial", "patterns"],
    "keywords": ["flipping a stack", "upside down", "fewest moves"],
    "sticker": ("🥏", "Stack flipper"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "aligned", "aligned"),
    "version": 2,
}

NAMES = ["Goran", "Mia", "Leo", "Nina", "Sam", "Emma", "Ravi", "Zoe"]
SHADES = [colors.Color(g, g, g) for g in (0.97, 0.82, 0.66, 0.5, 0.36)]
WORDS = ["zero", "one", "two", "three", "four", "five"]


# ------------------------------------------------------------------ the moves
def flip(stack, k):
    """Turn the top k blocks over (stack is top to bottom)."""
    return tuple(reversed(stack[:k])) + tuple(stack[k:])


def fewest(stack):
    """Fewest moves to get 1, 2, ..., n from the top: try every move (breadth-first)."""
    goal = tuple(sorted(stack))
    seen, layer, d = {tuple(stack)}, [tuple(stack)], 0
    while goal not in seen:
        nxt = []
        for s in layer:
            for k in range(2, len(s) + 1):
                t = flip(s, k)
                if t not in seen:
                    seen.add(t)
                    nxt.append(t)
        layer, d = nxt, d + 1
    return d


def can_sort(stack, m):
    """Can the stack be put in order in at most m moves? (tries every list of moves, depth first)"""
    s = list(stack)
    if all(s[i] < s[i + 1] for i in range(len(s) - 1)):
        return True
    if m == 0:
        return False
    return any(can_sort(s[:k][::-1] + s[k:], m - 1) for k in range(2, len(s) + 1))


def smallest_moves(stack):
    m = 0
    while not can_sort(stack, m):
        m += 1
    return m


def all_stacks(n):
    from itertools import permutations
    return list(permutations(range(1, n + 1)))


def plan(stack):
    """A shortest list of moves (k = how many blocks are turned over), found by search."""
    goal = tuple(sorted(stack))
    back, layer = {tuple(stack): None}, [tuple(stack)]
    while goal not in back:
        nxt = []
        for s in layer:
            for k in range(2, len(s) + 1):
                t = flip(s, k)
                if t not in back:
                    back[t] = (s, k)
                    nxt.append(t)
        layer = nxt
    moves, s = [], goal
    while back[s]:
        s, k = back[s]
        moves.append(k)
    return moves[::-1]


# ------------------------------------------------------------------ mistakes
def greedy(stack):
    """Biggest block first, two moves per block (one if it is already on top), no shortcuts."""
    s, moves = list(stack), 0
    for size in range(len(s), 1, -1):
        place = size - 1
        if s[place] == size:
            continue
        i = s.index(size)
        if i != 0:
            s = list(flip(s, i + 1))
            moves += 1
        s = list(flip(s, size))
        moves += 1
    return moves


def misplaced(stack):
    return sum(1 for i, b in enumerate(stack) if b != i + 1)


def swaps(stack):
    """Swaps of two neighbouring blocks needed (as if a move swapped two neighbours)."""
    s = list(stack)
    return sum(1 for i in range(len(s)) for j in range(i + 1, len(s)) if s[i] > s[j])


def moves_choices(stack, rng, thing="block"):
    best, n = fewest(stack), len(stack)
    mist = [(greedy(stack), f"move one {thing} at a time into place from the bottom, without looking for a "
                            "shorter way"),
            (misplaced(stack), f"count the {thing}s that are in the wrong place"),
            (swaps(stack), f"swap two neighbouring {thing}s in each move"),
            (n, f"use one move for every {thing}"),
            (2 * (n - 1), f"use two moves for every {thing} except the top one"),
            (n - 1, f"use one move for every {thing} except the top one")]
    return numeric_choices(best, mist, rng, lo=1), len({v for v, _ in mist} - {best})


# ------------------------------------------------------------------ pictures
U = 11   # points per unit


def width(size):
    return 0.9 + 0.75 * size


def draw_stack(stack, label="", n=None, scale=U):
    """The stack (top to bottom), centred; the size number on each block."""
    n = n or len(stack)
    W, h = width(n), 0.8
    f = Fig(W, h * len(stack) + (0.9 if label else 0), scale=scale, margin=3, font_size=9)
    for j, size in enumerate(reversed(stack)):
        w = width(size)
        f.rect((W - w) / 2, j * h, w, h, fill=SHADES[size - 1], width=0.7)
        f.text(W / 2, j * h + h / 2, str(size), size=8)
    if label:
        f.text(W / 2, h * len(stack) + 0.55, label, size=9, italic=True)
    return f.drawing()


def draw_move(n, k):
    """The rule: the top k blocks of the pyramid are lifted off and put back upside down."""
    stack = tuple(range(1, n + 1))
    W, h, gap = width(n), 0.8, 1.6
    f = Fig(2 * W + gap, h * (n + 0.6), scale=U, margin=3)
    for x0, s, lift in ((0, stack, 0), (W + gap, flip(stack, k), 0.6)):
        for j, size in enumerate(reversed(s)):
            w, y = width(size), j * h + (lift if j >= n - k else 0)
            f.rect(x0 + (W - w) / 2, y, w, h, fill=SHADES[size - 1], width=0.7)
            f.text(x0 + W / 2, y + h / 2, str(size), size=8)
    y = h * (n - k / 2)
    f.line((W + 0.25, y), (W + gap - 0.35, y), width=0.9)
    f.poly([(W + gap - 0.2, y), (W + gap - 0.45, y + 0.15), (W + gap - 0.45, y - 0.15)], fill=colors.black,
           width=0.5)
    return f.drawing()


def picture(stack, k_example):
    return row([draw_stack(stack, "now"), draw_stack(tuple(sorted(stack)), "wanted"),
                draw_move(len(stack), k_example)], gap=22)


def animate(stack, moves, thing="block", goal=True):
    """The moves, one by one: lift the top k, turn them over together, put them back."""
    n, h = len(stack), 0.8
    W = width(n)
    sc = anim.Scene(W, h * n + 2.6, scale=34)
    row_y = lambda i: h * (n - 1 - i) + h / 2          # noqa: E731  (centre of place i from the top)
    for i, size in enumerate(stack):
        w = width(size)
        grey = "#" + SHADES[size - 1].hexval()[2:]
        sc.actor(f"b{size}", [anim.rect(-w / 2, -h / 2, w, h, fill=grey), anim.text(0, 0, size)], x=W / 2, y=row_y(i))
    sc.step(f"Top to bottom: {', '.join(map(str, stack))}."
            + (f" We want {', '.join(map(str, sorted(stack)))}." if goal else ""))
    s, lift = tuple(stack), 1.3
    for j, k in enumerate(moves, 1):
        top = [f"b{size}" for size in s[:k]]
        middle = (row_y(0) + row_y(k - 1)) / 2 + lift
        s = flip(s, k)
        place = "at the bottom of the stack" if k == n else f"in place {k} from the top"
        sc.step(f"Move {j}: turn the top {k} over. {thing.capitalize()} {s[0]} comes to the top, and "
                f"{thing} {s[k - 1]} is now {place}.",
                [anim.move(top, by=(0, lift))], [anim.turn(top, (W / 2, middle))], [anim.move(top, by=(0, -lift))])
    assert sc.data["steps"] and sorted(s) == sorted(stack)
    sc.step(f"Now it is {', '.join(map(str, s))}: {WORDS[len(moves)]} {'move' if len(moves) == 1 else 'moves'}.")
    return sc.data


def rule(name, things="blocks"):
    return (f"In a single move, {name} can take some, or all, of the {things} from the top of the stack and place "
            f"them upside down on the stack (the picture on the right shows a move).")


def explain(stack, pile="stack"):
    s, parts = tuple(stack), []
    for k in plan(stack):
        s = flip(s, k)
        parts.append(f"turn the top {k} over: {', '.join(map(str, s))}")
    m = len(parts)
    text = f"Top to bottom the {pile} is {', '.join(map(str, stack))}. " + "; ".join(parts).capitalize() + "."
    if m > 1:
        text += (f" Fewer moves cannot do it: try every way of making {WORDS[m - 1]} "
                 f"{'move' if m == 2 else 'moves'} and none of them gives the correct order.")
    return text


def pick(rng, n, lo, hi, thing="block"):
    """A stack of n blocks that needs lo..hi moves and has at least 4 real wrong answers."""
    while True:
        s = tuple(rng.sample(range(1, n + 1), n))
        if lo <= fewest(s) <= hi:
            ch = moves_choices(s, rng, thing)
            if ch[1] >= 4:
                return s, ch[0]


def ask_moves(rng, harder, n, lo, hi, story, thing="block", pile="stack"):
    s, (choices, ai) = pick(rng, n, lo, hi, thing)
    text = story(rng, s)
    sol = explain(s, pile)
    return Question(text=text, figure=picture(s, rng.randint(2, n - 1)), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, smallest_moves(s)),
                    animation=animate(s, plan(s), thing))


def blocks_story(rng, s):
    name = rng.choice(NAMES)
    return (f"{name} has {WORDS[len(s)]} blocks stacked like the picture \"now\". {name} wants them "
            f"stacked like the picture \"wanted\".\n\n{rule(name)}\n\n"
            f"What is the smallest number of moves {name} needs to make to get the correct order?")


def pancake_story(rng, s):
    name = rng.choice(NAMES)
    return (f"{name} has a pile of {WORDS[len(s)]} pancakes of different sizes, like the picture \"now\". "
            f"{name} wants the smallest on top and the biggest at the bottom, like the picture \"wanted\".\n\n"
            f"In a single move, {name} slides the spatula under some, or all, of the pancakes from the top and "
            f"turns them upside down onto the pile (the picture on the right shows a move).\n\n"
            f"What is the smallest number of moves {name} needs?")


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="Get the biggest block to the bottom first: bring it to the top, then turn the whole stack over.")
def few_blocks(rng, harder):
    """Fewer blocks, or a stack that needs only one or two moves."""
    return ask_moves(rng, harder, 5 if harder else 4, 1, 2, blocks_story)


@variant(difficulty=1,
         key_idea="In a move the top part turns over, so its order is reversed: the bottom one of that part "
                  "comes to the top.")
def after_moves(rng, harder):
    """Two moves are given: what does the stack look like afterwards?"""
    n = 5 if harder else 4
    while True:
        s = tuple(rng.sample(range(1, n + 1), n))
        a, b = rng.randint(2, n), rng.randint(2, n)
        if a == b:
            continue
        right = flip(flip(s, a), b)
        no_turn = s                                               # moved without turning: nothing changes
        bottom = lambda t, k: tuple(t[:n - k]) + tuple(reversed(t[n - k:]))   # noqa: E731
        options = {right: None,
                   flip(s, a): "stop after the first move",
                   flip(s, b): "skip the first move",
                   flip(flip(s, b), a): "do the two moves in the other order",
                   bottom(bottom(s, a), b): "count the blocks from the bottom instead of from the top",
                   no_turn: "put the blocks back without turning them upside down"}
        wrong = {}
        for t, lab in options.items():
            if lab and t != right and t not in wrong:
                wrong[t] = lab
        if len(wrong) >= 4:
            break
    picked = rng.sample(list(wrong), 4)
    order = picked + [right]
    rng.shuffle(order)
    ai = order.index(right)
    name = rng.choice(NAMES)
    text = (f"{name} has {WORDS[n]} blocks stacked like the picture.\n\n{rule(name)}\n\n"
            f"First {name} turns the top {a} blocks over. Then {name} turns the top {b} blocks over.\n\n"
            f"What does the stack look like now?")
    fig = row([draw_stack(s), draw_move(n, rng.randint(2, n - 1))], gap=26)
    choices = Choices(["-".join(map(str, t)) for t in order], {i: wrong[t] for i, t in enumerate(order) if t != right})
    figs = [draw_stack(t, n=n) for t in order]
    sol = (f"Top to bottom the stack is {', '.join(map(str, s))}. After turning the top {a} over: "
           f"{', '.join(map(str, flip(s, a)))}. After turning the top {b} over: {', '.join(map(str, right))}.")

    def chk(i):                     # turn the blocks over one move at a time, block by block
        t = list(s)
        for k in (a, b):
            top = t[:k]
            t = [top[k - 1 - j] for j in range(k)] + t[k:]
        return order[i] == tuple(t)
    return Question(text=text, figure=fig, choices=choices, choice_figures=figs, answer=ai, solution=sol,
                    check=chk, animation=animate(s, (a, b), goal=False))


@variant(difficulty=2,
         key_idea="Put the biggest block in place first, then the next biggest - and look for a move that "
                  "helps with two blocks at once.")
def contest(rng, harder):
    """The contest question: four blocks that need three moves (five blocks with harder)."""
    return ask_moves(rng, harder, 5 if harder else 4, 3, 3, blocks_story)


@variant(difficulty=2,
         key_idea="Turning over a part of the pile reverses it: get the biggest pancake to the top, then turn "
                  "everything down to its place over.")
def pancakes(rng, harder):
    """The same with a pile of pancakes and a spatula."""
    return ask_moves(rng, harder, 5 if harder else 4, 2, 3, pancake_story, "pancake", "pile")


@variant(difficulty=3,
         key_idea="For each stack, try to find two moves that sort it; if no two moves work, it needs more.")
def which_stack(rng, harder):
    """Reversed: which of these stacks can be put in order in two moves?"""
    n = 5 if harder else 4
    stacks = all_stacks(n)
    good = [s for s in stacks if fewest(s) == 2]
    bad = [s for s in stacks if fewest(s) >= 3]
    right = rng.choice(good)
    wrong = rng.sample(bad, 4)
    order = wrong + [right]
    rng.shuffle(order)
    ai = order.index(right)
    name = rng.choice(NAMES)
    text = (f"{name} wants a stack with the smallest block on top and the biggest at the bottom.\n\n{rule(name)}"
            f"\n\nWhich of these stacks can {name} put in the correct order in just <b>two</b> moves?")
    labels = {i: f"miss that this stack needs {fewest(t)} moves" for i, t in enumerate(order) if t != right}
    choices = Choices(["-".join(map(str, t)) for t in order], labels)
    s, steps = right, []
    for k in plan(right):
        s = flip(s, k)
        steps.append(f"turn the top {k} over ({', '.join(map(str, s))})")
    sol = (f"Stack {'ABCDE'[ai]} ({', '.join(map(str, right))}, top to bottom): " + ", then ".join(steps)
           + ". Each of the other stacks needs at least three moves.")
    return Question(text=text, figure=draw_move(n, n - 1), choices=choices,
                    choice_figures=[draw_stack(t, n=n) for t in order], answer=ai, solution=sol,
                    check=lambda i: can_sort(order[i], 2), animation=animate(right, plan(right)))

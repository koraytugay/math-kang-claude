"""2022 Q6 (Canada, Grade 5-6) - joining number cards to the smallest possible number.

Original: Bodil rearranges the 7 pieces shown to get the smallest possible 12 digit number.
[4] [69] [113] [9] [51] [5] [67]   What are the 3 rightmost digits of this number?
(A) 699  (B) 113  (C) 551  (D) 967  (E) 459
Answer (answer key): A. 113, 4, 51, 5, 67, 69, 9 -> 113451567699.

Core skill: the number of digits never changes, so only the order of the first digits matters: 113 goes first
though it is the biggest card. For two cards with the same first digit try both orders (515 is less than 551).
Traps: putting the cards in order of size (ends in 113), taking the cards apart into single digits, not
trying both orders for cards like 5 and 51.

`check` joins the cards in every possible order and takes the smallest (largest) number.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from functools import cmp_to_key
from itertools import permutations

from kangaroo import Fig, Question, variant
from kangaroo.choices import Choices, text_choices

META = {
    "source": "set-03/by_level/Grade_05-06/2022 Q6",
    "skill": "Look at the first digit of each card, not at how big its number is; if two cards start the same, "
             "try both orders and compare",
    "topics": ["place value", "logic", "arithmetic"],
    "keywords": ["joining number cards", "smallest number", "order of the cards"],
    "sticker": ("🚂", "Number train"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 1,
}


# ---------------------------------------------------------------- the maths
def best_order(cards, small=True):
    """Sort the cards: a goes before b if joining a, b gives the smaller (larger) number."""
    def cmp(a, b):
        return (int(a + b) > int(b + a)) - (int(a + b) < int(b + a))
    return sorted(cards, key=cmp_to_key(cmp), reverse=not small)


def brute(cards, small=True):
    """The smallest (largest) number over every order of the cards."""
    return (min if small else max)("".join(p) for p in permutations(cards))


def clear(cards):
    """No two cards that can be swapped without changing the number (4 and 44)."""
    return len(set(cards)) == len(cards) and all(a + b != b + a for a in cards for b in cards if a != b)


def number(rng, digits):
    return "".join(str(rng.randint(1, 9)) for _ in range(digits))


def twins(rng):
    """A one-digit card and a two-digit card with the same first digit, like 5 and 51."""
    d = rng.randint(2, 8)
    return [str(d), f"{d}{rng.choice([x for x in range(1, 10) if x != d])}"]


def draw_cards(cards):
    ws = [0.75 + 0.55 * len(c) for c in cards]
    f = Fig(sum(ws) + 0.6 * (len(cards) - 1), 1.4, scale=17, margin=4)
    x = 0.0
    for c, w in zip(cards, ws):
        f.rect(x, 0, w, 1.4, width=0.9)
        f.text(x + w / 2, 0.7, c, size=16)
        x += w + 0.6
    return f.drawing()


def joined(order):
    return ", ".join(order)


def twin_note(order, small):
    """Explain the first pair of neighbours with the same first digit."""
    word = "less" if small else "more"
    for a, b in zip(order, order[1:]):
        if a[0] == b[0] and len(a) != len(b):
            return f" {a} goes before {b}, because {a}{b} is {word} than {b}{a}."
    return ""


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Every order gives a number with the same number of digits, so the first digits decide.")
def end_card(rng, harder):
    """Which card goes first / last?"""
    first = rng.random() < 0.5
    small = True
    while True:
        starts = rng.sample(range(1, 10), 5)
        sizes = [1, 1, 2, 2, 2] if not harder else [1, 1, 2, 2, 3]
        rng.shuffle(sizes)
        cards = [f"{s}{number(rng, n - 1) if n > 1 else ''}" for s, n in zip(starts, sizes)]
        order = best_order(cards, small)
        right = order[0] if first else order[-1]
        trap = (min if first else max)(cards, key=int)
        if right != trap:
            break
    ai = cards.index(right)
    lab = {i: (f"pick the card with the {'smallest' if first else 'biggest'} number, not the one with the "
               f"{'smallest' if first else 'biggest'} first digit" if c == trap
               else "stop before you compare the first digits of all the cards")
           for i, c in enumerate(cards) if i != ai}
    n = sum(map(len, cards))
    text = (f"Bodil puts the 5 cards shown in a row to get the smallest possible {n} digit number.\n\n"
            f"Which card must be the {'first' if first else 'last'} one (on the {'left' if first else 'right'})?")
    sol = (f"Only the first digit of each card matters: the smallest first digit goes first. The order is "
           f"{joined(order)}, so {right} is {'first' if first else 'last'}.")
    target = brute(cards)

    def check(i):
        rest = cards[:i] + cards[i + 1:]
        return any("".join((cards[i],) + p if first else p + (cards[i],)) == target for p in permutations(rest))

    return Question(text=text, figure=draw_cards(cards), choices=Choices(cards, lab), answer=ai, solution=sol,
                    check=check)


def whole_number(rng, cards, small, text, note):
    """Options are whole numbers made by joining the cards."""
    order = best_order(cards, small)
    right = "".join(order)
    sort = sorted(cards, key=int, reverse=not small)
    wrong = {}

    def add(p, why):
        s = "".join(p)
        if s != right:
            wrong.setdefault(s, why)
    add(sort, f"put the cards in order of their size, {'smallest' if small else 'biggest'} number first")
    perms = list(permutations(cards))
    rng.shuffle(perms)
    for p in perms:
        for a, b in zip(p, p[1:]):
            if (int(a + b) > int(b + a)) == small:
                add(p, f"put {a} before {b}")
                break
    first = next(iter(wrong)) if "".join(sort) != right else None
    pool = [k for k in wrong if k != first]
    # near misses first: the same beginning as the right number
    pool.sort(key=lambda s: next(i for i in range(len(s)) if s[i] != right[i]), reverse=True)
    pick = ([first] if first else []) + pool
    choices, ai = text_choices(right, [(s, wrong[s]) for s in pick[:4]], rng)
    target = brute(cards, small)
    sol = f"The best order is {joined(order)}: {right}.{twin_note(order, small)}" + note
    return Question(text=text, figure=draw_cards(cards), choices=choices, answer=ai, solution=sol,
                    check=lambda i: choices[i] == target)


@variant(difficulty=1, key_idea="Look at the first digits; if two cards start the same, try both orders.")
def three_cards(rng, harder):
    """Three cards, two of them start with the same digit."""
    while True:
        cards = twins(rng) + [number(rng, 2 if not harder else 3)]
        if clear(cards) and best_order(cards) != sorted(cards, key=int):
            break
    rng.shuffle(cards)
    return whole_number(rng, cards, True,
                        "Bodil puts the 3 cards shown in a row to make a number.\n\nWhat is the smallest number she "
                        "can get?", "")


@variant(difficulty=2, key_idea="For the largest number the biggest first digits go first; if two cards start the same, try both orders.")
def largest_four(rng, harder):
    """Four cards, the largest number."""
    while True:
        cards = twins(rng) + [number(rng, 1), number(rng, 2 if not harder else 3)]
        if clear(cards) and best_order(cards, False) != sorted(cards, key=int, reverse=True):
            break
    rng.shuffle(cards)
    return whole_number(rng, cards, False,
                        "Bodil puts the 4 cards shown in a row to make a number.\n\nWhat is the <b>largest</b> number "
                        "she can get?", "")


# ---------------------------------------------------------------- aligned variants
def seven(rng, small, right_end):
    """Seven cards; the question is about the 3 digits at one end."""
    def cut(s):
        s = "".join(s)
        return s[-3:] if right_end else s[:3]
    side = "last" if right_end else "first"
    while True:
        cards = twins(rng) + [number(rng, 1), number(rng, 1), number(rng, 2), number(rng, 2), number(rng, 3)]
        if not clear(cards):
            continue
        order = best_order(cards, small)
        right = cut(order)
        rng.shuffle(cards)
        swapped = order[:-2] + [order[-1], order[-2]] if right_end else [order[1], order[0]] + order[2:]
        mist = [(cut(sorted(cards, key=int, reverse=not small)), "put the cards in order of their size as numbers"),
                (cut(swapped), f"swap the {side} two cards"),
                (cut(best_order(cards, not small)), f"make the {'largest' if small else 'smallest'} number"),
                (cut(sorted("".join(cards), reverse=not small)), "take the cards apart into single digits"),
                (cut(cards), "leave the cards in the order of the picture"),
                (cut(order)[::-1], "write the digits in the wrong order")]
        seen = {}
        for v, why in mist:
            if v != right:
                seen.setdefault(v, why)
        if mist[0][0] != right and len(seen) >= 4:
            break
    keep = [mist[0][0]]
    keep += [v for v in seen if v != keep[0]][:3]
    choices, ai = text_choices(right, [(v, seen[v]) for v in keep], rng)
    n = sum(map(len, cards))
    text = (f"Bodil rearranges the 7 pieces shown to get the {'smallest' if small else '<b>largest</b>'} possible {n} "
            f"digit number.\n\nWhat are the 3 {'rightmost' if right_end else 'leftmost'} digits of this number?")
    sol = (f"The {'smallest' if small else 'biggest'} first digits go first: {joined(order)}. The number is "
           f"{''.join(order)}, so its 3 {'rightmost' if right_end else 'leftmost'} digits are {right}."
           + twin_note(order, small))
    target = cut(brute(cards, small))
    return Question(text=text, figure=draw_cards(cards), choices=choices, answer=ai, solution=sol,
                    check=lambda i: choices[i] == target)


@variant(difficulty=3, key_idea="Put the cards in order of their first digits, not of their size, and then read off the end.")
def contest(rng, harder):
    """The contest question."""
    return seven(rng, True, True)


@variant(difficulty=3, key_idea="For the largest number the card with the biggest first digit goes first, even if it is a short card.")
def largest_seven(rng, harder):
    """The largest number: digits at the left or at the right end."""
    return seven(rng, False, rng.random() < 0.5)

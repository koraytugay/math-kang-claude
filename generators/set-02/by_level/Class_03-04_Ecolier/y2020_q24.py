"""2020 Q24 (IKMC, Class 3-4 Ecolier) - letters in a calculation: the largest possible result.

Original: Ann replaces letters in the calculation KAN - ROO + GA with numbers from 1 to 9 and then
calculates the result. The same letters are replaced by the same numbers and different letters by
different numbers. What is the largest possible result she could get?
(A) 925  (B) 933  (C) 939  (D) 942  (E) 948      Answer key (Ecolier row): D.
(I re-solved it by brute force over all 60 480 ways: 942 with K=9, A=8, G=7, N=6, O=2, R=1.)

Solution: every letter "counts" as much as the place it stands in, added up over all its places.
K is the hundreds of an added number: it counts 100. A is the tens of KAN and the ones of GA: 10 + 1 = 11.
G counts 10, N counts 1. R is the hundreds of the number taken away: -100, and O is tens and ones of ROO:
-11. The big digits go to the letters that add the most (K=9, A=8, G=7, N=6), the small digits to the
letters that take away the most (R=1, O=2): 986 - 122 + 78 = 942.

Core skill: a digit is worth more in a higher place, and a letter that appears twice is worth it twice;
a letter in the number that is taken away works backwards (it should get a SMALL digit). Traps: giving
the biggest digits to the letters in the order they are written, forgetting that a repeated letter counts
twice, using the same digit for two letters, and using big digits for letters that are subtracted.

Puzzles are made at random: letters are placed in the slots of the numbers, and are kept only when
no two letters count the same (so there is exactly one best way). Every answer is re-checked by trying
every way of replacing the letters by different digits from 1 to 9.
"""
from functools import lru_cache
from itertools import permutations

from kangaroo import Question, numeric_choices, variant
from kangaroo.choices import number_in

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q24",
    "skill": "Find how much each letter counts (its place value in every place it stands, minus if the number is taken "
             "away): the biggest digits go to the letters that add the most, the smallest to the ones that take away the most",
    "topics": ["arithmetic", "logic", "place value"],
    "keywords": ["biggest result", "letter calculations", "place value"],
    "sticker": ("🔝", "Top digit"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 1,
}

MINUS = "−"
LETTERS = "ABCDEFGHKLMNPRSTUVWXYZ"


# ------------------------------------------------------------------ the maths
def weights(terms):
    """terms: [(sign, 'KAN'), ...] -> {letter: how much one unit of the letter adds to the result}."""
    w = {}
    for sign, word in terms:
        for pos, ch in enumerate(word):
            w[ch] = w.get(ch, 0) + sign * 10 ** (len(word) - 1 - pos)
    return w


def value(terms, digit):
    return sum(sign * int("".join(str(digit[c]) for c in word)) for sign, word in terms)


def best_assignment(w, biggest=True):
    """The best digits by the rearrangement idea: sort the letters by what they count, the most positive ones
    get the biggest digits, the most negative the smallest. biggest=False: the smallest result."""
    sgn = 1 if biggest else -1
    order = sorted(w, key=lambda c: sgn * w[c])                  # weakest ... strongest
    neg = [c for c in order if sgn * w[c] < 0]
    pos = [c for c in order if sgn * w[c] > 0]
    digit = {}
    for i, c in enumerate(neg):
        digit[c] = 1 + i                                           # the most negative gets 1
    for i, c in enumerate(pos):
        digit[c] = 9 - len(pos) + 1 + i                            # the strongest gets 9
    return digit


def brute(terms, biggest=True):
    return _brute(tuple(terms), biggest)


@lru_cache(maxsize=64)
def _brute(terms, biggest):
    """Try every way of replacing the letters by different digits 1-9: (best value, all assignments that give it)."""
    letters = sorted({c for _, word in terms for c in word})
    best, which = None, []
    for perm in permutations(range(1, 10), len(letters)):
        d = dict(zip(letters, perm))
        v = value(terms, d)
        if best is None or (v > best if biggest else v < best):
            best, which = v, [d]
        elif v == best:
            which.append(d)
    return best, which


def make_terms(rng, signs, lengths, n_letters, accept):
    """Random letters in the slots of the numbers; every letter is used and some are used twice."""
    slots = sum(lengths)
    for _ in range(20000):
        letters = rng.sample(LETTERS, n_letters)
        fill = list(letters) + [rng.choice(letters) for _ in range(slots - n_letters)]
        rng.shuffle(fill)
        terms, i = [], 0
        for s, ln in zip(signs, lengths):
            terms.append((s, "".join(fill[i:i + ln])))
            i += ln
        if any(len(set(word)) == 1 and len(word) == 3 for _, word in terms):
            continue
        w = weights(terms)
        if len(set(w.values())) != len(w) or 0 in w.values():
            continue
        if accept(terms, w):
            return terms, w
    raise RuntimeError("no calculation found")


def show(terms):
    out = terms[0][1] if terms[0][0] > 0 else MINUS + terms[0][1]
    for s, word in terms[1:]:
        out += f" {'+' if s > 0 else MINUS} {word}"
    return out


def counts_text(w):
    parts = []
    for c in sorted(w, key=lambda c: -w[c]):
        parts.append(f"{c} counts {w[c]}" if w[c] > 0 else f"{c} counts {MINUS}{-w[c]}")
    return ", ".join(parts)


def explain(terms, w, digit, biggest=True):
    sgn = 1 if biggest else -1
    top = sorted((c for c in w if sgn * w[c] > 0), key=lambda c: -digit[c])      # get the biggest digits
    low = sorted((c for c in w if sgn * w[c] < 0), key=lambda c: digit[c])      # get the smallest digits
    if biggest:
        who_top, who_low = "that add the most", "that take away the most"
    else:
        who_top, who_low = "that take away the most", "that add the most"
    sent = (f"Each letter counts as much as the places it stands in: {counts_text(w)}. "
            f"For the {'biggest' if biggest else 'smallest'} result, the biggest digits go to the letters "
            f"{who_top} ({', '.join(f'{c} = {digit[c]}' for c in top)})")
    if low:
        sent += (f" and the smallest digits to the letters {who_low} "
                 f"({', '.join(f'{c} = {digit[c]}' for c in low)})")
    sent += ". "
    nums = [(s_, int("".join(str(digit[c]) for c in word))) for s_, word in terms]
    calc = str(nums[0][1]) if nums[0][0] > 0 else MINUS + str(nums[0][1])
    for s_, n in nums[1:]:
        calc += f" {'+' if s_ > 0 else MINUS} {n}"
    return sent + f"{calc} = {value(terms, digit)}."


def mistakes(terms, w, biggest=True):
    """(value, what the child did) for typical wrong ways."""
    sgn = 1 if biggest else -1
    letters_in_order = list(dict.fromkeys(c for _, word in terms for c in word))
    out = []
    # 1: the biggest digits in the order the letters are written (the first letter gets 9, ...)
    d = {c: 9 - i for i, c in enumerate(letters_in_order)}
    out.append((value(terms, d), "give the biggest digits to the letters in the order they are written"))
    # 2: count every letter only once (where it first stands), forget that a letter used twice counts twice
    w1 = {}
    for s, word in terms:
        for pos, c in enumerate(word):
            w1.setdefault(c, s * 10 ** (len(word) - 1 - pos))
    d = best_assignment(w1, biggest)
    out.append((value(terms, d), "forget that a letter that stands twice counts twice"))
    # 3: the same big digit for all the letters that are added (the same number for different letters)
    d = {c: (9 if sgn * w[c] > 0 else 1) for c in w}
    out.append((value(terms, d), "use the same digit for different letters"))
    # 4: the opposite result (the smallest when asked for the biggest)
    d = best_assignment(w, not biggest)
    out.append((value(terms, d), f"find the {'smallest' if biggest else 'biggest'} result instead"))
    # 5: big digits for everything, ignoring which letters are taken away
    d = best_assignment({c: abs(w[c]) for c in w}, True)
    out.append((value(terms, d), f"give big digits to the letters that are taken away too"))
    return out


# ------------------------------------------------------------------ questions
STORY = "Ann replaces letters in the calculation {calc} with numbers from 1 to 9 and then calculates the result. " \
        "The same letters are replaced by the same numbers and different letters by different numbers."


def result_question(rng, terms, w, biggest, diff, harder_note=""):
    digit = best_assignment(w, biggest)
    ans = value(terms, digit)
    ms = [(v, t) for v, t in mistakes(terms, w, biggest) if v != ans]
    choices, ai = numeric_choices(ans, ms, rng, lo=0)
    word = "largest" if biggest else "smallest"
    text = STORY.format(calc=show(terms)) + f"\n\nWhat is the {word} possible result she could get?"

    def check(i):   # try every way of replacing the letters
        return number_in(choices[i]) == brute(terms, biggest)[0]
    return Question(text=text, choices=choices, answer=ai, solution=explain(terms, w, digit, biggest),
                    difficulty=diff, check=check)


@variant(difficulty=1, rungs=("aligned", "harder"))
def largest_result(rng, harder):
    """The contest question: a number taken away and a number added, repeated letters; the largest result."""
    if harder:
        terms, w = make_terms(rng, [1, -1, 1, -1], [3, 3, 3, 2], 7, lambda t, w: True)
    else:
        terms, w = make_terms(rng, [1, -1, 1], [3, 3, 2], 6, lambda t, w: mistakes_differ(t, w))
    return result_question(rng, terms, w, True, 1)


def mistakes_differ(terms, w, biggest=True):
    """Keep calculations where the 'in the order written' way is not already the best."""
    ans = value(terms, best_assignment(w, biggest))
    return len({ans} | {v for v, _ in mistakes(terms, w, biggest)}) >= 4


@variant(difficulty=1, rungs=("easier", "easier"))
def only_adding(rng, harder):
    """Everything is added: the biggest digits go to the biggest places, and to the letters used twice."""
    lengths = [3, 3, 2] if harder else [3, 2, 2]
    terms, w = make_terms(rng, [1] * len(lengths), lengths, 5,
                          lambda t, w: mistakes_differ(t, w))
    return result_question(rng, terms, w, True, 1)


@variant(difficulty=2, rungs=("aligned", "aligned"))
def smallest_result(rng, harder):
    """Turned round: the smallest result (two numbers added, one taken away, so it stays above zero)."""
    for _ in range(300):
        terms, w = make_terms(rng, [1, 1, -1], [3, 3, 2], 6, lambda t, w: True)
        if value(terms, best_assignment(w, False)) > 0 and mistakes_differ(terms, w, False):
            break
    else:
        raise RuntimeError("no calculation found")
    return result_question(rng, terms, w, False, 2)


@variant(difficulty=2, rungs=("aligned", "aligned"))
def which_digit(rng, harder):
    """Which digit does a letter stand for when the result is as large as possible?"""
    terms, w = make_terms(rng, [1, -1, 1], [3, 3, 2], 6, lambda t, w: mistakes_differ(t, w))
    digit = best_assignment(w, True)
    naive = {c: 9 - i for i, c in enumerate(dict.fromkeys(c for _, word in terms for c in word))}
    letter = rng.choice([c for c in w if naive[c] != digit[c]] or list(w))
    ans = digit[letter]
    wrong = [(naive[letter], "give the biggest digits to the letters in the order they are written"),
             (best_assignment(w, False)[letter], "work out where the smallest result is, not the largest"),
             (9 if w[letter] > 0 else 1, "give the biggest digit to every letter that is added")]
    choices, ai = numeric_choices(ans, [(v, t) for v, t in wrong if v != ans], rng, lo=1, order="asc")
    text = (STORY.format(calc=show(terms)) + f"\n\nWhen the result is as large as possible, which number does "
            f"the letter {letter} stand for?")

    def check(i):   # try every way: in all the ways that give the largest result, the letter is this digit
        best, which = brute(terms, True)
        return {d[letter] for d in which} == {number_in(choices[i])}
    return Question(text=text, choices=choices, answer=ai, solution=explain(terms, w, digit, True),
                    difficulty=2, check=check)


@variant(difficulty=3, rungs=("harder", "harder"))
def more_letters(rng, harder):
    """More letters and more numbers: four numbers, two of them taken away (and 8 letters when harder)."""
    if harder:
        terms, w = make_terms(rng, [1, -1, 1, -1], [3, 3, 3, 2], 8, lambda t, w: True)
    else:
        terms, w = make_terms(rng, [1, -1, 1, -1], [3, 3, 3, 2], 7, lambda t, w: mistakes_differ(t, w))
    return result_question(rng, terms, w, True, 3)

"""2020 Q14 (IKMC, Class 3-4 Ecolier) - a secret number taken from each of three numbers.

Original: The sum of three numbers is 50. Karin subtracts a secret number from each of these three
numbers. She gets 24, 13 and 7 as the results. Which one of the following is one of the original
three numbers?
(A) 9  (B) 11  (C) 13  (D) 17  (E) 23      Answer key (Ecolier row): A.

Solution: the results add up to 24 + 13 + 7 = 44, which is 6 less than 50. The secret number was
taken away three times, so 3 x secret = 6 and the secret number is 2. The original numbers were
26, 15 and 9: answer 9.

Core skill: compare the totals - taking the same number from each of three numbers makes the total
smaller by THREE times that number. Then add it back. Traps: taking the whole difference (6) as the
secret number, subtracting the secret number from a result instead of adding it back (11),
picking one of the results (13).

Answer checks try every possible secret number and keep the one that makes the totals fit.
"""
from kangaroo import Question, value_check, variant
from kangaroo.choices import Choices

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q14",
    "skill": "Compare the totals: taking the same number from each of three numbers makes the total smaller by "
             "three times that number. Find the secret number, then add it back",
    "topics": ["arithmetic", "logic"],
    "keywords": ["secret number", "same number from each", "compare totals"],
    "sticker": ("🤫", "Secret keeper"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 4,
}

NAMES = ["Karin", "Mia", "Leo", "Anna", "Tom", "Sara", "Ben", "Zoe"]
COUNT = {3: "three", 4: "four"}
TIMES = {3: "three", 4: "four"}


def cap(w):
    return w[0].upper() + w[1:]


def and_list(xs):
    xs = [str(x) for x in xs]
    return ", ".join(xs[:-1]) + " and " + xs[-1]


def options(rng, correct, mistakes, forbidden):
    """5 options in increasing order: the answer and 4 labelled mistakes that are not right too
    (none of them in `forbidden`). Filler numbers near the answer if there are not enough mistakes."""
    picked, texts = [], {}
    for v, t in mistakes:
        if v > 0 and v != correct and v not in forbidden and v not in picked:
            picked.append(v)
            texts[v] = t
    rng.shuffle(picked)
    picked = picked[:4]
    d = 1
    while len(picked) < 4:
        for v in (correct + d, correct - d):
            if v > 0 and v not in forbidden and v not in picked and v != correct and len(picked) < 4:
                picked.append(v)
        d += 1
    values = sorted(picked + [correct])
    return Choices([str(v) for v in values], {i: texts[v] for i, v in enumerate(values) if v in texts}), \
        values.index(correct)


def secrets(total, results, sign=-1):
    """Every secret number (0..total) that works: original = result + secret (taken away, sign -1)
    or result - secret (added, sign +1), and the originals add up to `total`."""
    out = []
    for s in range(0, total + 1):
        orig = [r - sign * s for r in results]
        if min(orig) > 0 and sum(orig) == total:
            out.append((s, orig))
    return out


def make(rng, n, sec_range, res_range):
    while True:
        s = rng.choice(sec_range)
        results = rng.sample(res_range, n)
        if len({r + s for r in results} | set(results)) == 2 * n:
            return s, sorted(results, reverse=True)


# ------------------------------------------------------------------ questions
def one_original(rng, n, s, results, diff, added=False, story=0.0):
    name = rng.choice(NAMES)
    sign = 1 if added else -1
    orig = [r - sign * s for r in results]
    total = sum(orig)
    diff_tot = abs(total - sum(results))
    k = rng.randrange(n)
    correct = orig[k]
    stickers = rng.random() < story
    if stickers:
        back = ("take the stickers away again instead of adding them back" if not added else
                "add the new stickers again instead of taking them away")
    else:
        back = ("subtract the secret number from a result instead of adding it back" if not added else
                "add the secret number to a result instead of taking it away")
    mistakes = [(r + sign * s, back) for r in results]
    mistakes += [(r, "pick one of the numbers at the end" if stickers else "pick one of the results") for r in results]
    mistakes += [(r - sign * diff_tot, f"use the whole difference {diff_tot} instead of sharing it by {n}")
                 for r in results]
    choices, ai = options(rng, correct, mistakes, set(orig))
    verb, word = ("adds", "to") if added else ("subtracts", "from")
    more = "more" if added else "less"
    if stickers:
        did = ("each get the same number of new stickers" if added else
               "each give away the same number of stickers")
        text = (f"{cap(COUNT[n])} friends have {total} stickers together. They {did}. Now they have "
                f"{and_list(results)} stickers."
                f"\n\nWhich of these could be the number of stickers one of the friends had at the start?")
        sol = (f"Now they have {' + '.join(map(str, results))} = {sum(results)}, which is {diff_tot} {more} than "
               f"{total}. Each of the {COUNT[n]} friends {'got' if added else 'gave away'} the same number: "
               f"{diff_tot} ÷ {n} = {s}. At the start they had {and_list(orig)}.")
    else:
        text = (f"The sum of {COUNT[n]} numbers is {total}. {name} {verb} a secret number {word} each of these "
                f"{COUNT[n]} numbers. {name} gets {and_list(results)} as the results."
                f"\n\nWhich one of the following is one of the original {COUNT[n]} numbers?")
        sol = (f"The results add up to {' + '.join(map(str, results))} = {sum(results)}, which is {diff_tot} {more} "
               f"than {total}. The secret number was {'added' if added else 'taken away'} {TIMES[n]} times: "
               f"{diff_tot} ÷ {n} = {s}. The original numbers were {and_list(orig)}.")
    found = secrets(total, results, sign)

    def check(i):
        return len(found) == 1 and int(choices[i]) in found[0][1]
    return Question(text=text, choices=choices, answer=ai, solution=sol, difficulty=diff, check=check)


@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Taking the same number from each of three numbers makes the total smaller by three times that number; find it, then add it back.")
def which_original(rng, harder):
    """The contest question: three numbers, a secret number taken from each."""
    s, results = make(rng, 3, range(5, 13) if harder else range(2, 6),
                      list(range(15, 60)) if harder else list(range(4, 30)))
    return one_original(rng, 3, s, results, 1, story=0.3)


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Adding the same number to each of three numbers makes the total bigger by three times that number.")
def secret_added(rng, harder):
    """The other way round: the secret number is ADDED to each number - the total grows by three times it."""
    s, results = make(rng, 3, range(5, 13) if harder else range(2, 6),
                      list(range(20, 60)) if harder else list(range(8, 30)))
    results = [r + s for r in results]                       # keep the originals positive
    return one_original(rng, 3, s, sorted(results, reverse=True), 2, added=True, story=0.5)


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Compare the totals: they differ by three times the secret number.")
def find_the_secret(rng, harder):
    """Easier: only the first part - what is the secret number?"""
    n = 3
    s, results = make(rng, n, range(5, 13) if harder else range(2, 7),
                      list(range(15, 60)) if harder else list(range(4, 30)))
    total = sum(results) + n * s
    name = rng.choice(NAMES)
    mistakes = [(n * s, "take the whole difference as the secret number"),
                (s * 2, "divide the difference by 2")]
    choices, ai = options(rng, s, mistakes, set())
    text = (f"The sum of three numbers is {total}. {name} subtracts a secret number from each of these three "
            f"numbers. The results are {and_list(results)}.\n\nWhat is the secret number?")
    sol = (f"The results add up to {sum(results)}, which is {total - sum(results)} less than {total}. The secret "
           f"number was taken away three times: {n * s} ÷ 3 = {s}.")
    found = secrets(total, results)
    return Question(text=text, choices=choices, answer=ai, solution=sol, difficulty=1,
                    check=value_check(choices, found[0][0] if len(found) == 1 else -1))


@variant(difficulty=3,
         key_idea="With four numbers, the total changes by four times the secret number.")
def four_numbers(rng, harder):
    """Four numbers: the total goes down by FOUR times the secret number."""
    s, results = make(rng, 4, range(4, 11) if harder else range(2, 6),
                      list(range(12, 50)) if harder else list(range(3, 25)))
    return one_original(rng, 4, s, results, 3, story=0.5)


@variant(difficulty=3,
         key_idea="Find the secret number from the number you know, then add it back to every result.")
def find_the_sum(rng, harder):
    """Turned round: one original number is known - what was the sum of the original numbers?"""
    n = 4 if harder else 3
    s, results = make(rng, n, range(3, 10) if harder else range(2, 7),
                      list(range(10, 50)) if harder else list(range(4, 30)))
    orig = [r + s for r in results]
    k = rng.randrange(n)
    total = sum(orig)
    name = rng.choice(NAMES)
    mistakes = [(sum(results), "add up the results only"), (sum(results) + s, "add the secret number back only once"),
                (sum(results) - n * s, "take the secret number away again"),
                (sum(results) + orig[k], "add the original number to the results")]
    choices, ai = options(rng, total, mistakes, set())
    text = (f"{name} subtracts a secret number from each of {COUNT[n]} numbers. The results are "
            f"{and_list(results)}. The number that gave {results[k]} was {orig[k]}."
            f"\n\nWhat is the sum of the {COUNT[n]} original numbers?")
    sol = (f"{orig[k]} - {results[k]} = {s}, so the secret number is {s}. It was taken away {TIMES[n]} times, so "
           f"the sum is {sum(results)} + {n} x {s} = {total}.")
    # brute force: every secret number that turns that original number into its result, then add up
    sums = {sum(r + x for r in results) for x in range(0, 100) if orig[k] - x == results[k]}
    return Question(text=text, choices=choices, answer=ai, solution=sol, difficulty=3,
                    check=value_check(choices, sums.pop() if len(sums) == 1 else -1))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Take the secret number from each original number: the totals differ by as many times the secret number as there are numbers.")
def missing_result(rng, harder):
    """Turned round: the secret number and two of the results are known - what is the third result?"""
    n = 3
    s, results = make(rng, n, range(5, 13) if harder else range(2, 6),
                      list(range(15, 60)) if harder else list(range(4, 30)))
    total = sum(results) + n * s
    name = rng.choice(NAMES)
    k = rng.randrange(n)
    known = [r for i, r in enumerate(results) if i != k]
    ans = results[k]
    mistakes = [(total - sum(known), "forget to take the secret number away"),
                (total - sum(known) - s, "take the secret number away only once"),
                (ans + s, "give the original number instead of the result")]
    choices, ai = options(rng, ans, mistakes, set())
    text = (f"The sum of three numbers is {total}. {name} subtracts the secret number {s} from each of these three "
            f"numbers. Two of the results are {known[0]} and {known[1]}.\n\nWhat is the third result?")
    sol = (f"Taking {s} from each of three numbers takes 3 x {s} = {3 * s} from the total, so the results add up to "
           f"{total} - {3 * s} = {total - 3 * s}. The third result is {total - 3 * s} - {known[0]} - {known[1]} = {ans}.")
    # brute force: every third result that makes the three original numbers add up to the total
    fits = [x for x in range(0, total + 1) if (known[0] + s) + (known[1] + s) + (x + s) == total]
    return Question(text=text, choices=choices, answer=ai, solution=sol, difficulty=2,
                    check=value_check(choices, fits[0] if len(fits) == 1 else -1))

"""2023 Q29 (Canada, Grade 5-6) - numbers 1 to 15 split into groups of three: find the missing group.

Original: The teacher wrote on the board the numbers 1 to 15. She then split them in five groups of three.
The sum of the numbers in each of the first four groups was 25, 27, 30 and 31.
[Board: 1 2 3 4 5 / 6 7 8 9 10 / 11 12 13 14 15]
In which group did she put number 4?
(A) the first  (B) the second  (C) the third  (D) the fourth  (E) the fifth
Answer: E (no answer key for this exam; solved by us, confirmed by the parent). 1 + 2 + ... + 15 = 120, the
four groups make 25 + 27 + 30 + 31 = 113, so the fifth group adds up to 7. The only three different numbers
with sum 7 are 1, 2 and 4.

Core skill: do not try to build the groups. Add up ALL the numbers, take away the sums you know, and the
missing group's sum is so small (or so big) that only one set of three different numbers makes it. The trap:
starting to fill groups (4 fits in a group of 25 too: 4 + 6 + 15), or forgetting that the numbers are all
different (1 + 1 + 5).

Steps (parent, 2026-12-16: "make it easy", the kids find these Grade 5-6 questions hard): the missing sum
with 6 numbers in two groups, with 9 numbers, the three numbers of the missing group, the missing sum at the contest's size, then two
aligned ones: which group holds the number (small missing sum like the contest, or a big one).

`check`: the sums come from the groups actually built; "which group" is checked by searching every way to
split the numbers into groups with the given sums and seeing where the number lands.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from itertools import combinations

from kangaroo import Fig, Question, variant
from kangaroo.choices import Choices, numeric_choices, text_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q29",
    "skill": "Do not build the groups: add up all the numbers, take away the sums you know, and find the only "
             "three different numbers that make the sum that is left",
    "topics": ["arithmetic", "logic"],
    "keywords": ["missing group sum", "groups of three", "total minus known"],
    "sticker": ("🏫", "Board splitter"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 1,
}

ORD = ["first", "second", "third", "fourth", "fifth"]
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}


# ---------------------------------------------------------------- building
def triples(n, s):
    """All sets of three different numbers from 1..n with sum s."""
    return [t for t in combinations(range(1, n + 1), 3) if sum(t) == s]


def forced(n, big):
    """The missing group: the only three different numbers with a sum one above the smallest possible
    (1, 2, 4) or one below the largest possible (n, n-1, n-3)."""
    t = (n - 3, n - 1, n) if big else (1, 2, 4)
    assert triples(n, sum(t)) == [t]
    return t


def split(rng, n, big):
    """Groups of three of 1..n (a list of sorted triples) and the position of the missing group: the forced one
    for big=True/False, any three numbers for big=None."""
    g = n // 3
    hidden = forced(n, big) if big is not None else tuple(sorted(rng.sample(range(1, n + 1), 3)))
    rest = [k for k in range(1, n + 1) if k not in hidden]
    while True:
        rng.shuffle(rest)
        others = [tuple(sorted(rest[3 * i:3 * i + 3])) for i in range(g - 1)]
        sums = [sum(t) for t in others]
        if len(set(sums + [sum(hidden)])) == g:   # different sums, like the contest
            break
    others.sort(key=sum)
    pos = rng.randrange(g)
    groups = others[:pos] + [hidden] + others[pos:]
    return groups, pos


def given(groups, pos):
    return [sum(t) for i, t in enumerate(groups) if i != pos]


def listed(nums):
    nums = [str(v) for v in nums]
    if len(nums) == 1:
        return nums[0]
    return ", ".join(nums[:-1]) + f" and {nums[-1]}"


def intro(n, groups, pos):
    g = len(groups)
    known = given(groups, pos)
    if g == 2:
        which = f"the {ORD[1 - pos]} group"
    elif pos == g - 1:
        which = f"the first {WORDS[g - 1]} groups"
    else:
        which = "the " + listed([ORD[i] for i in range(g) if i != pos]) + " groups"
    return (f"The teacher wrote on the board the numbers 1 to {n}. She then split them into {WORDS[g]} groups of "
            f"three. " + (f"The sum of the numbers in {which} was {known[0]}." if g == 2 else
                          f"The sums of the numbers in {which} were {listed(known)}."))


def board(n):
    """The numbers on the board in full rows, like the contest's 3 rows of 5."""
    cols = 3 if n <= 9 else (4 if n == 12 else 5)
    rows = (n + cols - 1) // cols
    w = 2 * cols
    f = Fig(10, rows * 1.6, max_px=130, margin=6)
    f.rect(5 - w / 2, 0, w, rows * 1.6, width=0.8)
    for k in range(1, n + 1):
        r, c = (k - 1) // cols, (k - 1) % cols
        f.text(5 - w / 2 + 1 + 2 * c, rows * 1.6 - 0.8 - 1.6 * r, str(k), size=12)
    return f.drawing()


def why(n, groups, pos):
    total = n * (n + 1) // 2
    known = given(groups, pos)
    miss = total - sum(known)
    you = (f"The group you know makes {known[0]}" if len(known) == 1 else
           f"The groups you know make {' + '.join(map(str, known))} = {sum(known)}")
    return (f"1 + 2 + ... + {n} = {total}. {you}, "
            f"so the {ORD[pos]} group adds up to {total} − {sum(known)} = {miss}.", miss)


def only(n, groups, pos):
    t = groups[pos]
    if t[0] == 1:
        edge = "1 + 2 + 3 = 6 is the smallest sum you can make"
    else:
        edge = f"{n - 2} + {n - 1} + {n} = {3 * n - 3} is the largest sum you can make"
    return f" The only three different numbers with sum {sum(t)} are {listed(t)} ({edge})"


def sum_question(rng, n, big):
    """The missing group's sum, with mistakes."""
    groups, pos = split(rng, n, big)
    total = n * (n + 1) // 2
    known = given(groups, pos)
    miss = total - sum(known)
    one = len(known) == 1
    mist = []
    if one:
        mist += [(known[0], "give the sum of the group you were told"),
                 (total + known[0], "add the sum you were told instead of taking it away")]
    mist += [(total, "add up all the numbers but forget to take away " + ("the group" if one else "the groups")
              + " you know"),
             (sum(known), "add up the sums you were told, not all the numbers"),
             (miss - n, f"add up the numbers only to {n - 1}, not to {n}")]
    if n % 2:
        mist.append((miss - (n + 1) // 2, f"pair up the numbers (1 + {n}, 2 + {n - 1}, ...) and forget the "
                                          f"middle number {(n + 1) // 2}"))
        mist.append((miss + (n + 1) // 2, f"pair up the numbers (1 + {n}, 2 + {n - 1}, ...) and count the "
                                          f"middle number {(n + 1) // 2} twice"))
    else:
        mist.append((miss - (n + 1), f"pair up the numbers (1 + {n}, 2 + {n - 1}, ...) but count one pair "
                                     "too few"))
        mist.append((miss + (n + 1), f"pair up the numbers (1 + {n}, 2 + {n - 1}, ...) but count one pair "
                                     "too many"))
    if not one:
        mist += [(miss - s, f"take away the group with sum {s} twice") for s in known]
        mist += [(miss + s, f"forget to take away the group with sum {s}") for s in known]
    seen = {miss}
    mist = [(v, lab) for v, lab in mist if v >= 1 and not (v in seen or seen.add(v))]
    rng.shuffle(mist)
    choices, ai = numeric_choices(miss, mist, rng)
    text = intro(n, groups, pos) + f"\n\nWhat is the sum of the numbers in the {ORD[pos]} group?"
    sol = why(n, groups, pos)[0]
    return Question(text=text, figure=board(n), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, sum(groups[pos])))


# ---------------------------------------------------------------- independent search
def homes(n, sums_by_group, k):
    """Every way to split 1..n into groups of three with the given sums (None = not given): the set of
    group positions where k can be."""
    g = len(sums_by_group)
    found = set()

    def go(i, left):
        if i == g:
            if not left:
                for j, t in enumerate(chosen):
                    if k in t:
                        found.add(j)
            return
        s = sums_by_group[i]
        for t in combinations(sorted(left), 3):
            if s is None or sum(t) == s:
                chosen.append(t)
                go(i + 1, left - set(t))
                chosen.pop()
    chosen = []
    go(0, set(range(1, n + 1)))
    return found


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="Add up all the numbers on the board, then take away the sum you already know.")
def two_groups(rng, harder):
    """The smallest board: 1 to 6 in two groups (harder: 1 to 9 in three groups)."""
    return sum_question(rng, 9 if harder else 6, None)


@variant(difficulty=1,
         key_idea="Add up all the numbers on the board, then take away the sums you already know.")
def missing_sum(rng, harder):
    """Numbers 1 to 9 (harder: 1 to 12): the sum of the group nobody told you."""
    return sum_question(rng, 12 if harder else 9, None)


@variant(difficulty=1,
         key_idea="Find the missing group's sum first, then look for three different numbers that make it.")
def missing_three(rng, harder):
    """Numbers 1 to 9 (harder: 1 to 12): which three numbers are in the missing group?"""
    n = 12 if harder else 9
    big = rng.random() < 0.5
    groups, pos = split(rng, n, big)
    hid = groups[pos]
    miss = sum(hid)
    end = (1, 2, 3) if not big else (n - 2, n - 1, n)
    twice = (1, 1, miss - 2) if not big else (n, n, miss - 2 * n)
    wrong = [(listed(end), f"take the three {'smallest' if not big else 'largest'} numbers without checking the sum"),
             (listed(twice), "use the same number twice")]
    for s in given(groups, pos):
        ts = [t for t in triples(n, s) if t != hid]
        if ts:
            wrong.append((listed(rng.choice(ts)), f"find three numbers that add up to {s}, a sum you were told"))
    choices, ai = text_choices(listed(hid), wrong, rng)
    text = intro(n, groups, pos) + f"\n\nWhich numbers did she put in the {ORD[pos]} group?"
    sol = why(n, groups, pos)[0] + only(n, groups, pos) + "."
    return Question(text=text, figure=board(n), choices=choices, answer=ai, solution=sol,
                    check=lambda i: choices[i] == listed(tuple(sorted(groups[pos]))))


@variant(difficulty=2,
         key_idea="Add up 1 to 15 in pairs (1 + 15, 2 + 14, ...), then take away the sums you already know.")
def contest_sum(rng, harder):
    """The contest's board (1 to 15, five groups): what does the missing group add up to?"""
    return sum_question(rng, 15, None)


def group_question(rng, big):
    n = 15
    groups, pos = split(rng, n, big)
    hid = groups[pos]
    k = hid[2] if not big else hid[0]      # the number that is not next to the others: 4 or 12
    known = given(groups, pos)
    labels = {}
    order = sorted((i for i in range(5) if i != pos), key=lambda i: sum(groups[i]))
    for i in order:
        s = sum(groups[i])
        fits = [t for t in triples(n, s) if k in t]
        if i == order[0]:
            labels[i] = f"put {k} in the group with the smallest sum you were told"
        elif i == order[-1]:
            labels[i] = f"put {k} in the group with the largest sum you were told"
        elif fits:
            labels[i] = f"find a way to put {k} into the group with sum {s}, without finding the missing sum"
        else:
            labels[i] = f"guess a group for {k} without finding the missing sum"
    choices = Choices([f"the {o}" for o in ORD], labels)
    text = intro(n, groups, pos) + f"\n\nIn which group did she put number {k}?"
    sol = why(n, groups, pos)[0] + only(n, groups, pos) + f", so {k} is in the {ORD[pos]} group."
    sums = [None if i == pos else sum(t) for i, t in enumerate(groups)]
    where = homes(n, sums, k)
    return Question(text=text, figure=board(n), choices=choices, answer=pos, solution=sol,
                    check=lambda i: where == {i})


@variant(difficulty=3,
         key_idea="Find the missing group's sum: it is so small that only one set of three different numbers makes it.")
def which_group(rng, harder):
    """The contest question: the missing group has a small sum (1, 2 and 4)."""
    return group_question(rng, False)


@variant(difficulty=3,
         key_idea="Find the missing group's sum: it is so big that only one set of three different numbers makes it.")
def which_group_big(rng, harder):
    """The same, but the missing group has a big sum (12, 14 and 15)."""
    return group_question(rng, True)

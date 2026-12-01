"""2007 Q3 - how many letters do KANGAROO and PROBLEM have in common?

Original: How many common letters do the words KANGAROO and PROBLEM have?
A 1  B 2  C 3  D 4  E 5.  Common letters: R and O.  Answer: B.

Core skill: comparing two collections carefully - check each different letter
once (KANGAROO has two O's and two A's, but O counts once), and do not stop
after the first match. Children count repeated letters twice or miss a letter.
"""
from kangaroo import Question, numeric_choices, text_choices, value_check, variant

META = {
    "source": "set-03/by_level/Grade_03-04/2007 Q3",
    "skill": "Comparing sets of letters: each different letter counts once; check them all",
    "topics": ["logic", "counting"],
    "keywords": ["common letters", "words"],
    "sticker": ("🔤", "Letter detective"),   # earned when this skill is solid (website)
    "version": 6,
}

WORDS = ["KANGAROO", "PROBLEM", "MATHEMATICS", "ELEPHANT", "GIRAFFE", "BANANA", "TEACHER",
         "SCHOOL", "PENCIL", "RAINBOW", "DINOSAUR", "CHOCOLATE", "BUTTERFLY", "PUZZLE",
         "TRIANGLE", "NUMBER", "SQUARE", "CASTLE", "DRAGON", "ROCKET", "PIRATE", "COMPUTER",
         "WINDOW", "GARDEN", "SANDWICH", "MONKEY", "TURTLE", "PLANET", "SPIDER", "LEMONADE"]


def tally(test):
    """Answer checks: go through the alphabet A to Z and count the letters that pass the test."""
    return sum(1 for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if test(ch))


def common(a, b):
    return sorted(set(a) & set(b))


def repeats_counted(a, b):
    """The mistake: count every letter of a that also appears in b, repeats included."""
    return sum(1 for ch in a if ch in b)


def _pair(rng, lo, hi, need_only=False):
    """Two words with lo..hi common letters (where counting repeats would give a different answer)."""
    for _ in range(500):
        a, b = rng.sample(WORDS, 2)
        c = common(a, b)
        if need_only and not set(a) - set(b):
            continue
        if lo <= len(c) <= hi and repeats_counted(a, b) != len(c):
            return a, b
    raise RuntimeError("no word pair found")


def _letters(xs):
    return ", ".join(xs[:-1]) + " and " + xs[-1] if len(xs) > 1 else xs[0]


@variant(difficulty=1,
         key_idea="Go through the different letters of one word one by one and look for each in the other word; a letter that comes twice still counts once.")
def common_letters(rng, harder):
    """The original."""
    a, b = _pair(rng, 2, 5 if harder else 3)
    c = common(a, b)
    ans = len(c)
    text = f"How many common letters do the words {a} and {b} have?"   # contest wording (no "different")
    sol = (f"Check each different letter of {a}: only {_letters(c)} are also in {b}, so {ans}. "
           f"A letter that appears twice still counts once.")
    mistakes = [(repeats_counted(a, b), f"count a letter twice because {a} has it twice"),
                (repeats_counted(b, a), f"count a letter twice because {b} has it twice"),
                (ans - 1, "miss one of the common letters"), (ans + 1, "count a letter that is only in one of the words"),
                (len(set(a) - set(b)), f"count the letters of {a} that are <b>not</b> in {b}"),
                (len(set(b) - set(a)), f"count the letters of {b} that are <b>not</b> in {a}")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=0)
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, tally(lambda ch: ch in a and ch in b)))


@variant(difficulty=1,
         key_idea="Write each letter down the first time you meet it and skip it when it comes again, then count your list.")
def different_letters(rng, harder):
    """How many different letters are used in a word?"""
    for _ in range(200):
        w = rng.choice(WORDS)
        if len(set(w)) < len(w):
            break
    ans = len(set(w))
    text = f"How many different letters are used to write the word {w}?"
    sol = f"The letters are {_letters(sorted(set(w)))}: {ans} different letters ({w} has {len(w)} letters in all)."
    mistakes = [(len(w), "count every letter, also the ones that come again"),
                (len(w) - 1 if len(w) - ans > 1 else -1, "take away only one of the letters that come again"),
                (ans - 1, "miss one of the letters"), (ans + 1, "count one letter twice"),
                (sum(w.count(ch) == 1 for ch in set(w)), "count only the letters that do not come again"),
                (len(w) - ans, "count the letters that come again")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, tally(lambda ch: ch in w)))


@variant(difficulty=2,
         key_idea="Go through the different letters of the first word one by one and keep only those the second word does not have.")
def only_in_first(rng, harder):
    """Letters of the first word that do not appear in the second."""
    a, b = _pair(rng, 1, 4, need_only=True)
    only = sorted(set(a) - set(b))
    ans = len(only)
    name = rng.choice(["Mia", "Leo", "Sara", "Tom"])
    left = sum(1 for ch in a if ch not in b)
    text = (f"{name} writes the word {a}. Then {name} crosses out every letter that also appears "
            f"in the word {b}.")
    after = "How many different letters are <b>not</b> crossed out?"
    sol = (f"Crossed out: {_letters(common(a, b))} ({'it is' if len(common(a, b)) == 1 else 'they are'} in {b}). Left: {_letters(only)}, "
           f"so {ans} different letter{'' if ans == 1 else 's'}" + (f" (a letter that is left twice counts once)." if left != ans else "."))
    mistakes = [(left, "count a letter twice when it is left twice"),
                (len(set(b) - set(a)), f"do it the other way round, with the letters of {b}"),
                (len(common(a, b)), "count the crossed-out letters"), (ans - 1, "cross out one letter too many"),
                (ans + 1, "forget to cross out one letter"), (len(set(a)), "forget to cross out any letters"),
                (len(a) - left, "count the crossed-out letters, repeats too")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=0)
    return Question(text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, tally(lambda ch: ch in a and ch not in b)))


@variant(difficulty=2,
         key_idea="For each word, check the different letters one at a time and count only the ones both words have.")
def which_word(rng, harder):
    """Which word has exactly k letters in common with a given word?"""
    for _ in range(500):
        base = rng.choice(WORDS)
        k = rng.randint(1, 3)
        others = [w for w in WORDS if w != base]
        good = [w for w in others if len(common(base, w)) == k]
        bad = [w for w in others if len(common(base, w)) != k]
        if good and len(bad) >= 4:
            break
    else:
        raise RuntimeError("no word found")
    w = rng.choice(good)
    wrong = rng.sample(bad, 4)
    text = f"Which word has exactly {k} different letter{'s' if k > 1 else ''} in common with {base}?"
    sol = (f"{w} shares {_letters(common(base, w))} with {base}. "
           + "; ".join(f"{x} shares {len(common(base, x))}" for x in wrong) + ".")
    def why(x):
        if repeats_counted(base, x) == k or repeats_counted(x, base) == k:
            return "count a letter twice because it comes twice in a word"
        m = len(common(base, x))
        return f"miss that {x} has {m} letter{'' if m == 1 else 's'} in common with {base}"
    choices, ai = text_choices(w, [(x, why(x)) for x in wrong], rng)
    return Question(text=text, choices=choices, answer=ai, solution=sol,
                    check=lambda i: tally(lambda ch: ch in base and ch in choices[i]) == k)


@variant(difficulty=3,
         key_idea="Count the different letters of both words together: a letter in both words, or twice in one word, counts once.")
def letter_cards(rng, harder):
    """Union: different letters used in the two words together."""
    a, b = _pair(rng, 2, 4)
    ans = len(set(a) | set(b))
    text = f"How many different letters are used to write the two words {a} and {b}?"
    after = ""
    sol = (f"{a} uses {len(set(a))} different letters and {b} uses {len(set(b))}. "
           f"{_letters(common(a, b))} {'is' if len(common(a, b)) == 1 else 'are'} in both, so count "
           f"{'it' if len(common(a, b)) == 1 else 'them'} once: {len(set(a))} + {len(set(b))} − "
           f"{len(common(a, b))} = {ans}.")
    mistakes = [(len(set(a)) + len(set(b)), "count the letters that are in both words twice"),
                (len(a) + len(b), "count every letter of both words"),
                (len(a) + len(b) - len(common(a, b)), "count the letters that come twice in one word twice"),
                (ans - 1, "miss one of the letters"), (ans + 1, "count one letter twice")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    return Question(text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, tally(lambda ch: ch in a or ch in b)))

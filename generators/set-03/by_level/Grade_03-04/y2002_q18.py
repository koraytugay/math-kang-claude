"""2002 Q18 - who has which pet? (logic deduction)

Original: Julien, Manon, Nicolas and Fabienne each have a different pet: a
cat, a dog, a parrot and a goldfish. Manon has a furry animal, Fabienne owns a
four-legged creature, Nicolas has a bird and Manon doesn't like cats. Which
statement is NOT true?  (Nicolas-parrot, Manon-dog, Fabienne-cat,
Julien-goldfish; the false statement is "Fabienne has a dog".)

Core skill: combining clues that describe a *property* (furry, four legs, ...)
rather than naming the item, and eliminating possibilities step by step.

Only logic, no general knowledge (parent, v4): every property a clue uses is
stated in the question ("About these pets: Only the cat and the dog are furry."), so a kid never
has to know which pet has a shell or which months are in spring.

The puzzle is built backwards: pick a secret matching, collect true clues,
keep adding clues until a brute-force solver finds exactly one solution, then
drop clues that are not needed. So every puzzle has exactly one solution.
"""
from itertools import permutations

from kangaroo.choices import Choices
from kangaroo import Question, text_choices, variant

META = {
    "source": "set-03/by_level/Grade_03-04/2002 Q18",
    "skill": "Logic: match people to things from property clues, find the (not) true statement",
    "topics": ["logic"],
    "keywords": ["logic clues", "who has what"],
    "sticker": ("🗝️", "Clue cracker"),   # earned when this skill is solid (website)
    "version": 5,
}

NAMES = ["Julien", "Manon", "Nicolas", "Fabienne", "Lucas", "Emma", "Omar", "Mia", "Leo",
         "Sofia", "Noah", "Aisha", "Ben", "Chloe", "Ravi", "Hana", "Tom", "Zoe", "Ivan", "Nora"]

# Each theme: items {name: properties}, how to say "X has item", property phrases (yes, no),
# the facts that state each property ("Only the cat is furry." / "Only the cat and the dog are furry."),
# and how to introduce the puzzle.
THEMES = {
    "pets": {
        "items": {
            "cat": {"furry", "four legs"}, "dog": {"furry", "four legs", "barks"},
            "parrot": {"bird", "flies", "two legs"}, "goldfish": {"water", "no legs"},
            "hamster": {"furry", "four legs"}, "turtle": {"shell", "four legs"},
            "canary": {"bird", "flies", "two legs"}, "rabbit": {"furry", "four legs"},
        },
        "has": lambda p, it: f"{p} has {'an' if it[0] in 'aeiou' else 'a'} {it}",
        "article": lambda it: ("an " if it[0] in "aeiou" else "a ") + it,
        "intro": "each have a different pet:",
        "props": {
            "furry": ("has a furry animal", "has an animal without fur"),
            "four legs": ("owns a four-legged creature", "has a pet that does not have four legs"),
            "bird": ("has a bird", "does not have a bird"),
            "flies": ("has a pet that can fly", "has a pet that cannot fly"),
            "water": ("has a pet that lives in water", "has a pet that does not live in water"),
            "shell": ("has a pet with a shell", "has a pet without a shell"),
            "two legs": ("has a pet with two legs", "has a pet that does not have two legs"),
            "barks": ("has a pet that barks", "has a pet that never barks"),
            "no legs": ("has a pet with no legs at all", "has a pet with legs"),
        },
        "neg_item": lambda p, it: f"{p} doesn't like {plural(it)}",
        "the": lambda it: "the " + it, "noun": "pets",
        "facts": {
            "furry": ("is furry", "are furry"), "four legs": ("has four legs", "have four legs"),
            "bird": ("is a bird", "are birds"), "flies": ("can fly", "can fly"),
            "water": ("lives in water", "live in water"), "shell": ("has a shell", "have a shell"),
            "two legs": ("has two legs", "have two legs"), "barks": ("barks", "bark"),
            "no legs": ("has no legs", "have no legs"),
        },
    },
    "birthdays": {
        "items": {
            "January": {"winter", "J"}, "July": {"summer", "J"}, "April": {"spring"},
            "October": {"autumn"}, "December": {"winter"}, "August": {"summer"},
            "March": {"spring"}, "June": {"summer", "J"},
        },
        "has": lambda p, it: f"{p} was born in {it}",
        "article": lambda it: it,
        "intro": "were born in different months:",
        "props": {
            "winter": ("was born in winter", "was not born in winter"),
            "summer": ("has a birthday in summer", "does not have a birthday in summer"),
            "spring": ("was born in spring", "was not born in spring"),
            "autumn": ("was born in autumn", "was not born in autumn"),
            "J": ("was born in a month that starts with J", "was born in a month that doesn't start with J"),
        },
        "neg_item": lambda p, it: f"{p} was not born in {it}",
        "the": lambda it: it, "noun": "months",
        "facts": {
            "winter": ("is a winter month", "are winter months"),
            "summer": ("is a summer month", "are summer months"),
            "spring": ("is a spring month", "are spring months"),
            "autumn": ("is an autumn month", "are autumn months"),
            "J": ("starts with J", "start with J"),
        },
    },
}


def plural(it):
    if it == "goldfish":
        return "goldfish"
    if it.endswith("y"):
        return it[:-1] + "ies"
    return it + "s"


def join_and(xs):
    return ", ".join(xs[:-1]) + " and " + xs[-1] if len(xs) > 1 else xs[0]


def build_puzzle(rng, n, allow_direct):
    """Return (theme, people, items, truth dict person->item, clue sentences)."""
    for _ in range(500):
        tname = rng.choice(list(THEMES))
        th = THEMES[tname]
        items = rng.sample(list(th["items"]), n)
        people = rng.sample(NAMES, n)
        truth = dict(zip(people, rng.sample(items, n)))
        props = {it: th["items"][it] for it in items}
        useful = [pr for pr in th["props"] if 0 < sum(pr in props[it] for it in items) < n]
        # candidate clues: (sentence, predicate on an assignment dict, weight)
        cands = []
        for p in people:
            for pr in useful:
                if pr in props[truth[p]]:
                    cands.append((f"{p} {th['props'][pr][0]}", lambda a, p=p, pr=pr: pr in props[a[p]], 3, pr))
                else:
                    cands.append((f"{p} {th['props'][pr][1]}", lambda a, p=p, pr=pr: pr not in props[a[p]], 2, pr))
            for it in items:
                if truth[p] != it:
                    cands.append((th["neg_item"](p, it), lambda a, p=p, it=it: a[p] != it, 1, None))
                elif allow_direct:
                    cands.append((th["has"](p, it), lambda a, p=p, it=it: a[p] == it, 1, None))
        for p, q in permutations(people, 2):
            if p < q:
                for pr in useful:
                    if pr in props[truth[p]] and pr in props[truth[q]]:
                        cands.append((f"{p} and {q} both {th['props'][pr][0].replace('has ', 'have ', 1).replace('owns ', 'own ', 1).replace('was ', 'were ', 1).replace('plays ', 'play ', 1).replace('blows ', 'blow ', 1).replace('presses ', 'press ', 1).replace('uses ', 'use ', 1)}",
                                      lambda a, p=p, q=q, pr=pr: pr in props[a[p]] and pr in props[a[q]], 2, pr))
        rng.shuffle(cands)
        cands.sort(key=lambda c: -c[2] - rng.random() * 2)
        all_assign = [dict(zip(people, perm)) for perm in permutations(items)]
        chosen, alive = [], all_assign
        for c in cands:
            nxt = [a for a in alive if c[1](a)]
            if len(nxt) < len(alive):
                chosen.append(c)
                alive = nxt
            if len(alive) == 1:
                break
        if len(alive) != 1:
            continue
        # drop clues that are not needed
        for c in list(chosen):
            rest = [x for x in chosen if x is not c]
            if sum(all(x[1](a) for x in rest) for a in all_assign) == 1:
                chosen = rest
        if len(chosen) > n + 1:
            continue
        # present clues in a mixed but readable order
        rng.shuffle(chosen)
        facts = []
        for pr in th["facts"]:
            if any(c[3] == pr for c in chosen):
                have = [th["the"](it) for it in items if pr in props[it]]
                verb = th["facts"][pr][0 if len(have) == 1 else 1]
                facts.append(f"Only {join_and(have)} {verb}.")
        return th, people, items, truth, [(c[0], c[1]) for c in chosen], facts
    raise RuntimeError("could not build a puzzle")


def solve(people, items, clues):
    """Answer check: every matching that the shown clues allow (brute force)."""
    return [a for a in (dict(zip(people, perm)) for perm in permutations(items))
            if all(test(a) for _, test in clues)]


def statement_check(th, people, items, clues, choices, want_true):
    """check(i): the statement in option i is certainly true (or certainly false)."""
    meaning = {th["has"](p, it): (p, it) for p in people for it in items}
    sols = solve(people, items, clues)

    def check(i):
        p, it = meaning[choices[i]]
        holds = [a[p] == it for a in sols]
        return all(holds) if want_true else not any(holds)
    return check


def _intro(th, people, items, clues, facts):
    text = f"{join_and(people)} {th['intro']} {join_and([th['article'](i) for i in items])}.\n\n"
    if facts:
        text += f"About these {th['noun']}:\n" + "\n".join(f"- {f}" for f in facts) + "\n\nClues:\n"
    return text + "\n".join(f"- {c[0]}." for c in clues)


def _ruled_out(clues, people, items, p, it):
    """Why "p has it" is wrong: the one clue that rules it out by itself, if there is one."""
    could = [a for a in (dict(zip(people, perm)) for perm in permutations(items)) if a[p] == it]
    for text, test in clues:
        if not any(test(a) for a in could):
            return f'miss the clue "{text}"'
    return "check each clue on its own, not all of them together"


def _solution(th, truth):
    return "The only possible matching: " + "; ".join(f"{p} – {it}" for p, it in truth.items()) + "."


@variant(difficulty=1, rungs=("easier", "aligned"),
         key_idea="Use one clue at a time to cross out who cannot have it, and keep going until only one person is left.")
def who_has(rng, harder):
    """Find who has one particular thing (or say it can't be determined - but it always can)."""
    th, people, items, truth, clues, facts = build_puzzle(rng, 5 if harder else 4, allow_direct=False)
    target = rng.choice(items)
    owner = next(p for p, it in truth.items() if it == target)
    q = th["has"]("Who", target) + "?"
    sol = _solution(th, truth)
    # Sometimes drop a clue so that the owner can no longer be determined.
    if rng.random() < 0.2:
        assigns = [dict(zip(people, perm)) for perm in permutations(items)]
        for c in rng.sample(clues, len(clues)):
            rest = [x for x in clues if x is not c]
            sols = [a for a in assigns if all(x[1](a) for x in rest)]
            owners = sorted({next(p for p in people if a[p] == target) for a in sols})
            if len(owners) > 1:
                clues, owner = rest, None
                sol = ("The clues allow more than one answer: "
                       + " or ".join(th["has"](o, target) for o in owners)
                       + ". So it is impossible to determine.")
                break
    others = [p for p in people if p != owner]
    opts = rng.sample(others, 3 if owner else 4) + ([owner] if owner else [])
    rng.shuffle(opts)
    choices = opts + ["Impossible to determine"]
    ans = choices.index(owner) if owner else 4
    def check(i):
        owners = {p for a in solve(people, items, clues) for p in people if a[p] == target}
        return len(owners) > 1 if i == 4 else owners == {choices[i]}
    possible = {p for a in solve(people, items, clues) for p in people if a[p] == target}
    labels = {i: "stop before using all the clues" if i == 4 else
              "pick one of the people it could be, but the clues allow more than one" if c in possible else
              _ruled_out(clues, people, items, c, target) for i, c in enumerate(choices) if i != ans}
    choices = Choices(choices, labels)
    return Question(text=_intro(th, people, items, clues, facts), after_figure=q, choices=choices,
                    answer=ans, solution=sol, check=check)


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Work out the whole matching from the clues first, then check each statement against it.")
def which_true(rng, harder):
    """Exactly one of five statements is true."""
    th, people, items, truth, clues, facts = build_puzzle(rng, 5 if harder else 4, allow_direct=False)
    p = rng.choice(people)
    correct = th["has"](p, truth[p])
    wrong = [(th["has"](x, it), _ruled_out(clues, people, items, x, it)) for x in people for it in items if truth[x] != it]
    choices, ai = text_choices(correct, wrong, rng)
    return Question(text=_intro(th, people, items, clues, facts), after_figure="Which statement is true?",
                    choices=choices, answer=ai, solution=_solution(th, truth),
                    check=statement_check(th, people, items, clues, choices, want_true=True))


@variant(difficulty=3, rungs=("aligned", "harder"),
         key_idea="Work out who has what from the clues first, then check each statement against your matching.")
def which_not_true(rng, harder):
    """The original: four true statements and one false one."""
    n = 5 if harder else 4
    th, people, items, truth, clues, facts = build_puzzle(rng, n, allow_direct=False)
    true_st = [th["has"](p, truth[p]) for p in people]
    trues = rng.sample(true_st, 4)
    # the false statement swaps two people's things - a tempting mistake
    p, q = rng.sample(people, 2)
    false = th["has"](p, truth[q])
    opts = trues + [false]
    rng.shuffle(opts)
    return Question(text=_intro(th, people, items, clues, facts),
                    after_figure="Which statement is <b>not</b> true?",
                    choices=Choices(opts, {i: "think this statement is false, but the clues prove it"
                                           for i, o in enumerate(opts) if o != false}),
                    answer=opts.index(false), solution=_solution(th, truth),
                    check=statement_check(th, people, items, clues, opts, want_true=False))

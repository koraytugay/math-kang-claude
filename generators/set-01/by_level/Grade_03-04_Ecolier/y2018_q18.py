"""2018 Q18 (Ecolier, Grade 3-4) - a dragon whose heads grow back.

Original: In order to slay a dragon, Mathias has to cut off all of its heads. As soon as he has cut
off 3 heads, a new one grows back immediately. After Mathias has cut off 13 heads the dragon is dead.
How many heads did the dragon have initially?
(A) 8  (B) 9  (C) 10  (D) 11  (E) 12.
A new head grows after the 3rd, 6th, 9th and 12th cut: 4 new heads. 13 heads were cut off, 4 of them
were new, so 13 - 4 = 9 were there at the start.  Answer: B (answer key).

Core skill: count the new heads exactly (one after every full group of 3 cuts: list the cut numbers
3, 6, 9, 12, ...) and take them away from all the heads cut off. Traps: adding the new heads instead,
missing the one after the last full group, or dividing 13 by 3.

Rule used everywhere (the contest's): the new head grows straight after every 3rd cut, so the
dragon can only die on a cut that is not a 3rd cut; the number of cuts is never a multiple of 3.
Only the contest story (variant dragon) keeps the contest case where the heads run out for a moment
just before a new one grows (after the 12th cut with 9 heads); the other variants avoid it.
"""
from kangaroo import Question, anim, numeric_choices, value_check, variant

META = {
    "source": "set-01/by_level/Grade_03-04_Ecolier/2018 Q18",
    "skill": "Things that grow back: list the cuts after which a new one grows (3rd, 6th, 9th, ...), "
             "count them, and take them away from everything cut off",
    "topics": ["logic", "arithmetic", "patterns"],
    "keywords": ["dragon heads", "growing back", "working backwards"],
    "sticker": ("🐲", "Head chopper"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),
    "version": 2,
}

def nth(i):
    return f"{i}th" if 10 <= i % 100 <= 20 else f"{i}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(i % 10, 'th') }"


def cuts_to_kill(h, k, g):
    """Simulate: cut one head; after every k-th cut g heads grow; dead when no head is left."""
    heads, cuts = h, 0
    while True:
        heads -= 1
        cuts += 1
        if cuts % k == 0:
            heads += g
        if heads == 0:
            return cuts


def start_for(n, k, g):
    """Brute force: the starting number that dies after exactly n cuts."""
    return next((h for h in range(1, n + 1) if cuts_to_kill(h, k, g) == n), None)


def empty_too_early(h, k, g):
    """True if the heads run out for a moment just before new ones grow (reads two ways)."""
    heads = h
    for c in range(1, cuts_to_kill(h, k, g) + 1):
        heads -= 1
        if heads == 0 and c % k == 0:
            return True
        if c % k == 0:
            heads += g
    return False


def pick_cuts(rng, k, lo, hi, g=1, strict=True):
    """A number of cuts the dragon can die on; strict: never empty for a moment before that."""
    ok = [n for n in range(lo, hi + 1) if n % k and start_for(n, k, g)]
    if strict:
        ok = [n for n in ok if not empty_too_early(start_for(n, k, g), k, g)]
    return rng.choice(ok)


def growth_list(n, k):
    return ", ".join(nth(i) for i in range(k, n, k))


def backward_mistakes(n, k, g, thing):
    r = (n - 1) // k
    m = [(n + r * g, f"add the new {thing} instead of taking them away"),
         (n, f"forget the new {thing}"),
         (n - (r - 1) * g, f"miss the new {thing[:-1] if g == 1 else thing} after the last full group of {k}"),
         (n - (r + 1) * g, f"count one new {thing[:-1]} too many" if g == 1 else f"count one group of new {thing} too many"),
         (n // k, f"divide by {k}")]
    if g > 1:
        m.append((n - r, f"count only one new {thing[:-1]} each time"))
    return m


def dragon_text(n, k, g, hero):
    grow = "a new one grows" if g == 1 else f"{g} new ones grow"
    return (f"To beat a dragon, {hero} has to cut off all of its heads. As soon as he has cut off "
            f"{k} heads, {grow} back immediately. After {hero} has cut off {n} heads the dragon "
            f"is beaten.")


# ---------------------------------------------------------------- the animation (practice website)
def animate_heads(h, n, k, g, thing, end, begin=None, eat=False):
    """h heads at the start, n cuts, g new ones after every k-th cut. New heads are red. The heads that were cut off lie in rows
    of k: so every full row brought new ones."""
    r = (n - 1) // k
    cols, rows = max(k, 5), -(-n // k)
    top = max(1, -(-h // 10))
    W, H = 11, 1.25 * top + 1.6 + rows * 0.92
    sc = anim.Scene(W, H, scale=min(40, 330 / H), margin=8)
    s = min(40, 330 / H)
    face, low = ("🍬" if eat else "🐲"), rows * 0.92 + 0.5
    left_x = (W - k) / 2
    for i in range(n):
        sc.actor(f"slot{i}", [anim.rect(-0.45, -0.41, 0.9, 0.82, fill="#eceef1", width=0.5)],
                 x=left_x + i % k + 0.5, y=low - 0.95 - (i // k) * 0.92)
    total = h + r * g
    assert total == n
    # places at the top: the heads from the start fill the row, new ones come in where there is room
    place = lambda i: (0.55 + i % 10 * 1.1, H - 0.6 - i // 10 * 1.2)                              # noqa: E731
    for i in range(total):
        new = i >= h
        sc.actor(f"h{i}", [anim.poly(anim.disc(0, 0, 0.46), fill="#f7b3ad" if new else "#dff0d8", width=0.8), anim.text(0, 0, face, 0.62 * s)],
                 x=place(i if not new else 0)[0], y=place(i if not new else 0)[1], o=0 if new else 1)
    sc.step(begin or f"These are the {h} {thing} from the start.")
    free, alive, cut, new = [], list(range(h)), 0, h
    spot = {i: place(i) for i in range(h)}
    while cut < n:
        phases, first = [], cut
        for _ in range(min(k, n - cut)):
            i = alive.pop(0)
            free.append(spot[i])
            phases.append([anim.move(f"h{i}", x=left_x + cut % k + 0.5, y=low - 0.95 - (cut // k) * 0.92)])
            cut += 1
        if cut % k == 0 and new < total:
            grown = []
            for _ in range(g):
                spot[new] = free.pop(0)
                x, y = spot[new]
                grown.append(new)
                alive.append(new)
                new += 1
            phases.append([anim.move(f"h{i}", x=spot[i][0], y=spot[i][1]) for i in grown])
            phases.append([anim.move([f"h{i}" for i in grown], o=1)])
            more = "a new one comes" if g == 1 else f"{g} new ones come"
            sc.step(f"{k} {thing} are {'eaten' if eat else 'cut off'}: one full row. At once {more} (red).", *phases, ms=450)
        else:
            sc.step(f"The last {cut - first}: now there are none left.", *phases, ms=450)
    sc.step(end)
    return sc.data


HEROES = ["Mathias", "Leo", "Jonas", "Felix", "Max"]


@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Write down the cut numbers after which a head grows back, count them, and take the new heads away from all the heads cut off.")
def dragon(rng, harder):
    """The original question with other numbers."""
    k = rng.choice([3, 4]) if harder else 3
    n = pick_cuts(rng, k, 20, 30, strict=False) if harder else pick_cuts(rng, k, 10, 17, strict=False)
    r = (n - 1) // k
    ans = n - r
    text = dragon_text(n, k, 1, rng.choice(HEROES))
    ask = "How many heads did the dragon have at the start?"
    sol = (f"A new head grows after the {growth_list(n, k)} cut: {r} new heads. "
           f"{n} heads were cut off and {r} of them were new, so {n} − {r} = {ans} were there at the start.")
    choices, a = numeric_choices(ans, backward_mistakes(n, k, 1, "heads"), rng, lo=1)
    scene = animate_heads(ans, n, k, 1, "heads", f"{n} heads were cut off. {r} of them are red, those were new: {n} - {r} = {ans} heads at "
                          "the start.", "Watch the dragon's heads. Every head that is cut off goes into the rows below.")
    return Question(text=text, animation=scene,
                    after_figure=ask, choices=choices, answer=a, solution=sol,
                    check=value_check(choices, start_for(n, k, 1)))


@variant(difficulty=1, rungs=("easier", "aligned"),
         key_idea="Write down the cut numbers after which a head grows back, count them, and take the new heads away from all the heads cut off.")
def small_dragon(rng, harder):
    """Fewer cuts: only 2 or 3 heads grow back."""
    k = 3
    n = pick_cuts(rng, k, 9, 14) if harder else pick_cuts(rng, k, 5, 8)
    r = (n - 1) // k
    ans = n - r
    hero = rng.choice(HEROES)
    text = (f"{hero} fights a small dragon. Each time he has cut off {k} heads, one new head grows back. "
            f"He cuts off {n} heads in total, and then the dragon has no heads left.")
    ask = "How many heads did the dragon have at the start?"
    sol = (f"New heads grow after the {growth_list(n, k)} cut: {r} new head{'s' if r > 1 else ''}. "
           f"So {n} − {r} = {ans} heads were there at the start.")
    choices, a = numeric_choices(ans, backward_mistakes(n, k, 1, "heads"), rng, lo=1)
    scene = animate_heads(ans, n, k, 1, "heads", f"{n} heads were cut off. {r} of them {'is' if r == 1 else 'are'} red, "
                          f"{'that one was' if r == 1 else 'those were'} new: {n} - {r} = {ans} heads at the start.",
                          "Watch the dragon's heads. Every head that is cut off goes into the rows below.")
    return Question(text=text, animation=scene,
                    after_figure=ask, choices=choices, answer=a, solution=sol,
                    check=value_check(choices, start_for(n, k, 1)))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Act it out in groups: after each group of cuts one head comes back, so each full group only takes away one head less than it cuts.")
def how_many_cuts(rng, harder):
    """Turned round: the dragon's heads are known, how many cuts does it take?"""
    k = rng.choice([3, 4]) if harder else 3
    h = rng.choice([h for h in (range(14, 23) if harder else range(7, 13)) if not empty_too_early(h, k, 1)])
    n = cuts_to_kill(h, k, 1)
    r = (n - 1) // k
    hero = rng.choice(HEROES)
    text = (f"A dragon has {h} heads. {hero} cuts them off one by one. As soon as he has cut off "
            f"{k} heads, a new one grows back immediately.")
    ask = "How many heads does he cut off before the dragon has no heads left?"
    sol = (f"Each new head must be cut off too. {r} heads grow back (after the {growth_list(n, k)} cut), "
           f"so he cuts {h} + {r} = {n} heads.")
    mistakes = [(h, "forget the heads that grow back"),
                (h + h // k, f"count new heads only for the {h} heads from the start"),
                (n + 1, "count one new head too many"),
                (n - 1, "miss the new head after the last full group"),
                (h - h // k, "take the new heads away instead of adding them"),
                (h * k, f"multiply by {k}")]
    choices, a = numeric_choices(n, mistakes, rng, lo=1)
    # independent check: cuts = start heads + heads grown, and the last cut is not one that makes a head grow
    good = next(c for c in range(h, 3 * h) if c % k and c == h + c // k)
    scene = animate_heads(h, n, k, 1, "heads", f"The {h} green ones were there at the start, and {r} red ones grew back: {h} + {r} = {n} "
                          "heads are cut off.")
    return Question(text=text, animation=scene,
                    after_figure=ask, choices=choices, answer=a, solution=sol,
                    check=value_check(choices, good))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Write down after which sweets a new one comes, count them, and take them away from all the sweets eaten.")
def sweets(rng, harder):
    """The same idea in another story: a bag that gets refilled."""
    k = rng.choice([4, 5]) if harder else rng.choice([3, 4])
    n = pick_cuts(rng, k, 20, 32) if harder else pick_cuts(rng, k, 10, 18)
    r = (n - 1) // k
    ans = n - r
    name = rng.choice(["Mia", "Emma", "Lina", "Sara"])
    text = (f"{name} eats sweets from a bag. Each time she has eaten {k} sweets, Grandma puts 1 new "
            f"sweet into the bag right away. {name} eats {n} sweets in total, and then the bag is empty.")
    ask = "How many sweets were in the bag at the start?"
    sol = (f"A new sweet comes after the {growth_list(n, k)} sweet: {r} new sweets. "
           f"{n} − {r} = {ans} were in the bag at the start.")
    choices, a = numeric_choices(ans, backward_mistakes(n, k, 1, "sweets"), rng, lo=1)
    scene = animate_heads(ans, n, k, 1, "sweets", f"{n} sweets were eaten. {r} of them {'is' if r == 1 else 'are'} red, those came later: "
                          f"{n} - {r} = {ans} sweets at the start.", "Watch the sweets. Every sweet that is eaten goes into the rows below.", eat=True)
    return Question(text=text, animation=scene,
                    after_figure=ask, choices=choices, answer=a, solution=sol,
                    check=value_check(choices, start_for(n, k, 1)))


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Count how many times heads grow back, multiply by how many grow each time, and take that away from all the heads cut off.")
def two_heads_grow(rng, harder):
    """Twist: 2 new heads grow each time."""
    k = rng.choice([5, 6]) if harder else rng.choice([4, 5])   # every 3 with 2 heads: always empty for a moment
    n = pick_cuts(rng, k, 24, 36, g=2) if harder else pick_cuts(rng, k, 9, 20, g=2)
    r = (n - 1) // k
    ans = n - 2 * r
    text = dragon_text(n, k, 2, rng.choice(HEROES))
    ask = "How many heads did the dragon have at the start?"
    sol = (f"Heads grow back after the {growth_list(n, k)} cut: {r} times, 2 heads each time, "
           f"so {2 * r} new heads. {n} − {2 * r} = {ans} were there at the start.")
    choices, a = numeric_choices(ans, backward_mistakes(n, k, 2, "heads"), rng, lo=1)
    scene = animate_heads(ans, n, k, 2, "heads", f"{n} heads were cut off. {2 * r} of them are red, those were new: {n} - {2 * r} = {ans} "
                          "heads at the start.", "Watch the dragon's heads. Every head that is cut off goes into the rows below.")
    return Question(text=text, animation=scene,
                    after_figure=ask, choices=choices, answer=a, solution=sol,
                    check=value_check(choices, start_for(n, k, 2)))

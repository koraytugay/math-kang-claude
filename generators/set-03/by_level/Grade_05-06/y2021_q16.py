"""2021 Q16 (Canada, Grade 5-6) - tokens placed in turns on two piles: which piles are not possible?

Original: Ronja had four white tokens and Wanja had four dark tokens. They played a game, taking turns to place one
token at a time on top of one of the two piles of previously placed tokens. Ronja started first. Which of the
configurations would not be possible to create?
[Five pairs of piles, from bottom to top: (A) WDDD WWDW  (B) WWDD DWDW  (C) WDDW DWWD  (D) WDWW DWDD  (E) WWDW DDDW]
Answer (given by the parent): E. Wanja placed the last token, so a dark token must be on top of a pile. In E both
top tokens are white.

Core skill: work backwards. Take the tokens off from the top, in the opposite order: dark, white, dark, white, ...
If you get stuck, the piles are not possible. Traps: thinking a pile cannot have several tokens of one colour in a
row, starting from the bottom without trying both piles.

`check` plays the game forward in every possible way and keeps all the piles that can come out.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from functools import lru_cache
from itertools import product

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q16",
    "skill": "Work backwards: take the tokens off from the top, in turns, starting with the player who was last",
    "topics": ["logic", "working backwards"],
    "keywords": ["two piles", "taking turns", "take it apart from the top"],
    "sticker": ("♟️", "Pile builder"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

DARK = colors.Color(0.25, 0.25, 0.25)
NAME = {"W": "white", "D": "dark"}
OTHER = {"W": "D", "D": "W"}


# ---------------------------------------------------------------- the game
@lru_cache(maxsize=None)
def played(n, start):
    """Every pair of piles after n tokens, played forward."""
    states, col = {("", "")}, start
    for _ in range(n):
        states = {s for a, b in states for s in ((a + col, b), (a, b + col))}
        col = OTHER[col]
    return frozenset(states)


def last_colour(n, start):
    return start if n % 2 else OTHER[start]


def apart(piles, start):
    """Take the tokens off from the top. -> how many can be taken off before you are stuck."""
    n = sum(map(len, piles))
    states, col = {piles}, last_colour(n, start)
    for k in range(n):
        nxt = {s for a, b in states for s in ([(a[:-1], b)] if a and a[-1] == col else []) +
               ([(a, b[:-1])] if b and b[-1] == col else [])}
        if not nxt:
            return k
        states, col = nxt, OTHER[col]
    return n


@lru_cache(maxsize=None)
def arrangements(h1, h2, start):
    """(possible, not possible) pairs of piles with the right number of tokens of each colour."""
    n = h1 + h2
    first = (n + 1) // 2
    good, bad = [], []
    for t in product("WD", repeat=n):
        if t.count(start) == first:
            p = ("".join(t[:h1]), "".join(t[h1:]))
            (good if apart(p, start) == n else bad).append(p)
    return good, bad


def draw(piles, letters=None, s=11.0):
    h = max(map(len, piles))
    f = Fig(6, h, scale=s, margin=3)
    f.line((0, 0), (6, 0), width=1)
    k = 0
    for j, p in enumerate(piles):
        for i, c in enumerate(p):
            f.rect(0.2 + 3.1 * j, i, 2.5, 1, fill=colors.white if c == "W" else DARK, width=0.8)
            if c == "D" and i + 1 < len(p) and p[i + 1] == "D":
                f.line((0.22 + 3.1 * j, i + 1), (2.68 + 3.1 * j, i + 1), width=0.9, color=colors.white)
            if letters:
                x, y = f.p(1.45 + 3.1 * j, i + 0.5)
                f.text(1.45 + 3.1 * j, i + 0.5, letters[k], size=11)
                f.d.contents[-1].fillColor = colors.white if c == "D" else colors.black
                k += 1
    return f.drawing()


# ---------------------------------------------------------------- the animation (practice website)
FILL = {"W": "#fff", "D": "#555"}


def _off(piles, start):
    """The longest way to take tokens off from the top, in turns: [pile, pile, ...]."""
    best = []

    def go(a, b, col, way):
        nonlocal best
        if len(way) > len(best):
            best = way
        if len(best) == sum(map(len, piles)):
            return
        if a and a[-1] == col:
            go(a[:-1], b, OTHER[col], way + [0])
        if b and b[-1] == col:
            go(a, b[:-1], OTHER[col], way + [1])
    go(*piles, last_colour(sum(map(len, piles)), start), [])
    return best


def animate_apart(piles, start, stop=None, letters=None):
    """Take the tokens off from the top and lay them in a row. stop: only so many (which one was the last / before it)."""
    n, h = sum(map(len, piles)), max(map(len, piles))
    sc = anim.Scene(max(8, 1.35 * n + 0.2), h + 3.1, scale=min(44, 460 / (1.35 * n + 0.2)), margin=8)
    mid = max(8, 1.35 * n + 0.2) / 2
    at, k = {}, 0
    sc.actor("floor", [anim.rect(mid - 3.2, 2.1, 6.4, 0.08, fill="#222", width=0)])
    for i in range(n):                                       # the row: from the last token back to the first
        sc.actor(f"slot{i}", [anim.rect(0, 0, 1.2, 0.75, fill="#eceef1", width=0.6)], x=0.15 + 1.35 * i, y=0.7)
    sc.actor("words", [anim.text(0.75, 0.3, "last", 13), anim.text(0.15 + 1.35 * (n - 1) + 0.6, 0.3, "first", 13)])
    for j, p in enumerate(piles):
        for i, c in enumerate(p):
            name = f"t{j}{i}"
            at[j, i] = name
            sc.actor(name, [anim.rect(-1.25, 0, 2.5, 0.96, fill=FILL[c])]
                     + ([anim.poly(anim.disc(0, 0.48, 0.36), fill="#fff", width=0.8), anim.text(0, 0.48, letters[k], 16)]
                        if letters else []), x=mid + (-1.55, 1.55)[j], y=2.2 + i)
            k += 1
    col = last_colour(n, start)
    sc.step(f"{NAME[start][0].upper() + NAME[start][1:]} started, and they took turns. There are {n} tokens, so the last one was "
            f"{NAME[col]}. Now go backwards!")
    way, left = _off(piles, start), [len(piles[0]), len(piles[1])]
    for t, j in enumerate(way[:stop]):
        left[j] -= 1
        words = ["The last token", "The token before it"][t] if t < 2 else "The one before that"
        other = piles[1 - j][left[1 - j] - 1] if left[1 - j] else None
        both = other == col and stop is None
        sc.step(f"{words} was {NAME[col]}. " + ("Both on top are " + NAME[col] + ": take this one first." if both else
                f"There is a {NAME[col]} one on top: take it off."),
                [anim.move(at[j, left[j]], x=0.75 + 1.35 * t, y=0.7, sx=0.48, sy=0.78, hop=0.8)])
        col = OTHER[col]
    return sc, way, at, left, col


def animate_piles(piles, start):
    sc, way, at, left, col = animate_apart(piles, start)
    if len(way) == sum(map(len, piles)):
        sc.step("All the tokens are gone, always in turns. So these piles can be made!")
    else:
        tops = [at[j, left[j] - 1] for j in (0, 1) if left[j]]
        sc.step(f"Now we need a {NAME[col]} token on top, but there is none"
                + (", whichever way you try" if len(way) > 1 else "") + ". So these piles cannot be made!",
                [anim.move(tops, by=(0, 0), hop=0.5)])
    sc.ending(f"{piles} {start}")
    return sc.data


def animate_last(piles, start, back, letters, spot):
    sc, way, at, left, col = animate_apart(piles, start, stop=back, letters=letters)
    sc.step(f"So this token was placed {'last' if back == 1 else 'just before the last one'}.", [anim.move(at[spot], hop=0.4, by=(0, 0))])
    sc.ending(f"{piles} {spot}")
    return sc.data


def why_ok(piles):
    """The trap in a pair of piles that is possible."""
    for p in piles:
        for c in "WD":
            if c * 3 in p:
                return f"think a pile cannot have three {NAME[c]} tokens on top of each other, but it can"
    if piles[0][0] == piles[1][0]:
        return f"think the two bottom tokens cannot both be {NAME[piles[0][0]]}, but they can"
    if piles[0][-1] == piles[1][-1]:
        return f"think the two top tokens cannot both be {NAME[piles[0][-1]]}, but they can"
    return "stop too early: these piles can be taken apart token by token, in turns"


def why_bad(piles, start):
    n = sum(map(len, piles))
    k = apart(piles, start)
    last = last_colour(n, start)
    if k == 0:
        return f"miss that the last token was {NAME[last]}, but no {NAME[last]} token is on top"
    return f"stop too early: after taking off {k} token{'s' if k > 1 else ''} you get stuck"


def stuck_text(name, piles, start):
    n = sum(map(len, piles))
    k, last = apart(piles, start), last_colour(n, start)
    if k == 0:
        return (f"The last token was {NAME[last]}, so a {NAME[last]} token must be on top of a pile. "
                f"In {name} there is none")
    need = last if k % 2 == 0 else OTHER[last]
    return (f"Take the tokens of {name} off from the top, in turns, {NAME[last]} first. After {k} token"
            f"{'s' if k > 1 else ''} you need a {NAME[need]} one, but there is none on top, whichever way you try")


def story(h1, h2, start):
    n = h1 + h2
    first, second = (n + 1) // 2, n // 2
    words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
    w, d = (first, second) if start == "W" else (second, first)
    tok = lambda k, c: f"{words[k]} {c} token{'s' if k > 1 else ''}"
    who = "Ronja" if start == "W" else "Wanja"
    return (f"Ronja had {tok(w, 'white')} and Wanja had {tok(d, 'dark')}. They played a game, taking turns to place one "
            f"token at a time on top of one of two piles. {who} started first.")


def pick(rng, h1, h2, start, want_bad):
    """Five pairs of piles; one is not possible (want_bad) or one is possible."""
    good, bad = arrangements(h1, h2, start)
    one, four = (bad, good) if want_bad else (good, bad)
    norm = lambda p: tuple(sorted(p)) if h1 == h2 else p
    while True:
        opts = [rng.choice(one)] + rng.sample(four, 4)
        if len({norm(p) for p in opts}) == 5:
            break
    odd = opts[0]
    rng.shuffle(opts)
    ai = opts.index(odd)
    N = "ABCDE"[ai]
    forward = played(h1 + h2, start)
    n = h1 + h2
    last = last_colour(n, start)
    if want_bad:
        lab = {i: why_ok(p) for i, p in enumerate(opts) if i != ai}
        text = story(h1, h2, start) + "\n\nWhich of the piles would <b>not</b> be possible to create?"
        sol = stuck_text(N, odd, start) + ", so these piles are not possible. The others can be taken apart."
        check = lambda i: opts[i] not in forward
    else:
        lab = {i: why_bad(p, start) for i, p in enumerate(opts) if i != ai}
        text = story(h1, h2, start) + "\n\nWhich of the piles <b>can</b> they create?"
        sol = (f"Take the tokens off from the top, in turns. The last token was {NAME[last]}, so start with a {NAME[last]} "
               f"one, then {NAME[OTHER[last]]}, and so on. Only {N} can be taken apart completely; with the others "
               "you get stuck.")
        check = lambda i: opts[i] in forward
    scene = animate_piles(odd, start)
    return Question(text=text, animation=scene,
                    choices=Choices(list("ABCDE"), lab), choice_figures=[draw(p) for p in opts],
                    answer=ai, solution=sol, check=check)


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="Only a token on top of a pile can be the last one; then ask whose turn was last.")
def last_token(rng, harder):
    """Which token was placed last (harder: second to last)?"""
    n, back = (5, 1) if not harder else (6, 2)
    while True:
        start = rng.choice("WD")
        h = rng.choice([2, 3])
        good, _ = arrangements(h, n - h, start)
        piles = rng.choice(good)
        # which place can the token that was `back` from the end have? (all games that end in these piles)
        ends = {((), piles)}
        col = last_colour(n, start)
        for _ in range(back):
            ends = {(off + ((j, len(p[j]) - 1),), tuple(q[:-1] if m == j else q for m, q in enumerate(p)))
                    for off, p in ends for j in (0, 1) if p[j] and p[j][-1] == col}
            col = OTHER[col]
        ends = {e for e in ends if e[1] in played(n - back, start)}
        if len(ends) == 1:
            break
    order = next(iter(ends))[0]
    spots = [(j, i) for j in (0, 1) for i in range(len(piles[j]))]
    letters = list("123456"[:n])
    rng.shuffle(letters)
    target = spots.index(order[-1])
    shown = [i for i in range(n)]
    if n == 6:
        shown.remove(rng.choice([i for i in range(n) if i != target]))
    shown.sort(key=lambda k: letters[k])
    ai = shown.index(target)
    tcol = piles[order[-1][0]][order[-1][1]]
    lab = {}
    for i, k in enumerate(shown):
        j, h_ = spots[k]
        if k == target:
            continue
        if back == 2 and spots[k] == order[0]:
            lab[i] = "pick the last token, not the one before it"
        elif piles[j][h_] != tcol:
            lab[i] = f"forget whose turn it was: this token had to be {NAME[tcol]}"
        else:
            lab[i] = "pick a token that has another token on top of it"
    first, second = (n + 1) // 2, n // 2
    w, d = (first, second) if start == "W" else (second, first)
    text = (f"Ronja had {w} white tokens and Wanja had {d} dark tokens. They took turns to place one token at a time on top "
            f"of one of two piles. {'Ronja' if start == 'W' else 'Wanja'} started first. The picture shows the piles at "
            f"the end.\n\nWhich token was placed {'last' if back == 1 else 'second to last (just before the last one)'}?")
    last = last_colour(n, start)
    sol = f"{n} tokens in turns, the first is {NAME[start]}, so the last one is {NAME[last]}. "
    if back == 1:
        sol += f"The last token is on top of a pile, and the only {NAME[last]} one there is token {letters[target]}."
    else:
        sol += (f"That is token {letters[spots.index(order[0])]}, on top of a pile. Take it off: the token before it is "
                f"{NAME[tcol]} and is on top now, so it is token {letters[target]}.")

    def check(i):
        j, h_ = spots[shown[i]]
        ok = False
        for turns in product((0, 1), repeat=n):        # every game: the pile each token goes to
            p, col, log = ["", ""], start, []
            for t in turns:
                log.append((t, len(p[t])))
                p[t] += col
                col = OTHER[col]
            ok |= tuple(p) == piles and log[-back] == (j, h_)
        return ok

    scene = animate_last(piles, start, back, letters, order[-1])
    return Question(text=text, animation=scene, figure=draw(piles, letters, s=17), answer=ai, solution=sol, check=check,
                    choices=Choices([letters[k] for k in shown], lab))


@variant(difficulty=1, key_idea="Look at the top tokens first: the last player's colour must be on top of a pile.")
def small_not(rng, harder):
    """Small piles: one is not possible."""
    return pick(rng, *((3, 2) if not harder else (3, 3)), rng.choice("WD"), True)


@variant(difficulty=2, key_idea="Take each pair of piles apart from the top, one colour after the other, until nothing is left.")
def small_can(rng, harder):
    """Small piles: only one is possible."""
    return pick(rng, *rng.choice([(4, 2), (2, 4)] if not harder else [(4, 3), (3, 4)]), rng.choice("WD"), False)


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="Work backwards: take tokens off from the top in turns, starting with the last player's colour.")
def contest(rng, harder):
    """The contest question: four tokens each, two piles of four."""
    return pick(rng, 4, 4, "W", True)


@variant(difficulty=3, key_idea="Work backwards from the top: whose token was the last one, and whose was the one before?")
def uneven(rng, harder):
    """Piles of different heights, and the other player may start."""
    return pick(rng, *rng.choice([(5, 3), (3, 5)]), rng.choice("WD"), True)

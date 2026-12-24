"""2003 Q17 - a bar code of 17 black and white bars.

Original: A bar code is formed using 17 black and white bars (the first and last
bars are black). The black bars are wide or narrow. The number of white bars is
3 more than the number of wide black bars. The number of narrow black bars is:
A 1  B 2  C 3  D 4  E 5.
Black and white alternate: 9 black, 8 white. Wide = 8 - 3 = 5, narrow = 9 - 5 = 4.
Answer: D.

Core skill: in an alternating row that starts and ends with the same colour there
is one more of that colour (like fence posts and gaps); then split a group into
two parts using a "3 more than" clue. (Nice fact: the narrow bars are always
"3 + 1", however long the code is.)
"""
from reportlab.lib import colors

from kangaroo import Fig, Question, anim, numeric_choices, value_check, variant
from kangaroo.solve import only

META = {
    "source": "set-03/by_level/Grade_03-04/2003 Q17",
    "skill": "Alternating rows: starts and ends the same, so one more of that kind; then split a group",
    "topics": ["counting", "logic", "patterns"],
    "keywords": ["bar code", "alternating rows"],
    "sticker": ("🦓", "Bar code reader"),   # earned when this skill is solid (website)
    "version": 3,
}

NAMES = ["Mia", "Leo", "Sara", "Tom", "Nina", "Omar"]


def barcode_pic(rng):
    """A small sample bar code with dots in the middle (just to show what is meant)."""
    f = Fig(16, 5, scale=5.5, margin=3)
    x = 0.0
    for part in range(2):
        for _ in range(4):
            w = rng.choice([0.6, 1.4])
            f.rect(x, 0, w, 5, fill=colors.black, width=0.1)
            x += w + 0.7
        if part == 0:
            for k in range(5):
                f.circle(x + 0.3 + k * 0.6, 2.5, 0.12, fill=colors.black, width=0.1)
            x += 3.6
    return f.drawing()


def lay_out(n):
    """Answer checks: actually lay out n bars, black first, taking turns -> (#black, #white)."""
    row = ["black" if i % 2 == 0 else "white" for i in range(n)]
    return row.count("black"), row.count("white")


def wide_narrow(n, d):
    """Try every number of wide black bars; keep the one with d more white bars than wide ones."""
    black, white = lay_out(n)
    wide = only(w for w in range(black + 1) if white - w == d)
    return wide, black - wide


def _code(rng, harder, lo, hi):
    n = rng.choice(range(lo + 4, hi + 10, 2) if harder else range(lo, hi, 2))
    black, white = (n + 1) // 2, (n - 1) // 2
    d = rng.randint(1, white - 1)
    return n, black, white, d


# ---------------------------------------------------------------- the animation (practice website)
def animate_pairs(n, colours, words, d=None, parts=None, ask=None):
    """Lay out n things taking turns, put them in pairs, then use the clue.
    colours, words: of the first and the second kind; d: how many more of the second kind than of the big / wide
    first kind; parts: names of the two sorts of the first kind; ask: 0 or 1, the sort or kind that is asked for."""
    one, two = (n + 1) // 2, n // 2                                     # first kind, second kind
    cols = 10
    rows = -(-one // cols)
    W = 2.6 * cols
    sc = anim.Scene(W, rows * 3.0, scale=440 / W, margin=12)
    where = lambda i: (2.6 * (i // 2 % cols) + (i % 2) * 1.05, 3.0 * (rows - 1 - i // 2 // cols))                      # noqa: E731
    first = [f"b{i}" for i in range(0, n, 2)]
    second = [f"b{i}" for i in range(1, n, 2)]
    for i in range(n):
        x, y = where(i)
        sc.actor(f"b{i}", [anim.rect(0, 0, 0.9, 2.3, fill=colours[i % 2], width=1.2)], x=x - (0 if i % 2 == 0 else 0.13), y=y)
    (a1, a), (b1, b) = words                                           # one, many
    sc.step(f"{n} {'bars' if 'bar' in a1 else 'beads' if 'bead' in a1 else 'pieces'}, taking turns. Look at them in pairs: one {a1} and one {b1}.")
    if n % 2:
        sc.step(f"There are {two} pairs, and one {a1} is left over at the end. So {two} {b} and {two} + 1 = {one} {a}.",
                [anim.move(first[-1], by=(0.5, 0))])
    else:
        sc.step(f"It ends with a {b1}, so nothing is left over: {two} pairs. That is {one} {a} and {two} {b}.")
    if d is None:
        sc.step(f"So there are {two if ask else one} {b if ask else a}.")
        sc.ending(f"{n} {ask}")
        return sc.data
    big = two - d
    sc.step(f"Use the clue: there are {d} more {b} than {parts[0]}. {two} - {d} = {big} {parts[0]} (green).",
            [anim.move(second[big:], o=0.25)], [anim.move(first[:big], f="#58b368")] if big else [])
    if ask == 1:
        sc.step(f"All the others of the {one} {a} are {parts[1]} (orange): {one} - {big} = {one - big}.", [anim.move(first[big:], f="#f0a040", sx=0.45)])
    sc.ending(f"{n} {d} {ask}")
    return sc.data


BARS = (("#222222", "#ffffff"), (("black bar", "black bars"), ("white bar", "white bars")))


@variant(difficulty=1, rungs=("easier", "aligned"),
         key_idea="When a row starts and ends with black, there is one more black bar than white; count them first.")
def narrow_bars(rng, harder):
    """The original."""
    n, black, white, d = _code(rng, harder, 9, 21)
    wide = white - d
    narrow = black - wide
    text = (f"A bar code is made of {n} black and white bars, black and white taking turns. The first "
            f"and the last bar are black. Each black bar is either wide or narrow. There are {d} more "
            f"white bars than wide black bars.")
    after = "How many narrow black bars are there?"
    sol = (f"Black is at both ends, so there are {black} black and {white} white bars. "
           f"Wide: {white} − {d} = {wide}. Narrow: {black} − {wide} = {narrow}.")
    mistakes = [(d, "forget that there is one more black bar than white bars"),
                (wide, "give the wide bars, not the narrow ones"),
                (d + 2, "count two more black bars than white bars"), (black - d, f"take {d} away from the black bars"),
                (black, "count all the black bars"), (white, "count the white bars")]
    choices, ai = numeric_choices(narrow, mistakes, rng, lo=0)
    scene = animate_pairs(n, *BARS, d, ("wide black bars", "narrow"), 1)
    return Question(animation=scene, text=text, figure=barcode_pic(rng), after_figure=after, choices=choices, answer=ai,
                    solution=sol,
                    check=value_check(choices, wide_narrow(n, d)[1]))


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="A fence that starts and ends with a post has one more post than boards.")
def fence(rng, harder):
    """Posts and boards: one more post than boards."""
    n = rng.choice(range(11, 41, 2) if harder else range(7, 25, 2))
    posts = (n + 1) // 2
    ask = rng.choice(["posts", "boards"])
    ans = posts if ask == "posts" else posts - 1
    name = rng.choice(NAMES)
    text = (f"{name} builds a straight fence from {n} pieces: posts and boards take turns, and the "
            f"fence starts and ends with a post.")
    after = f"How many {ask} are there?"
    sol = (f"Post, board, post, ..., post: there is one more post than boards. "
           f"{n} = {posts} + {posts - 1}, so {posts} posts and {posts - 1} boards.")
    mistakes = ([(posts - 1, "give the boards instead of the posts"), (posts + 1, "count two more posts than boards")]
                if ask == "posts" else
                [(posts, "give the posts instead of the boards"), (posts - 2, "count two more posts than boards")]
                ) + [(n, "count all the pieces"), (n + 1, "count all the pieces and one more post")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    scene = animate_pairs(n, ("#a8743c", "#f2dfc0"), (("post", "posts"), ("board", "boards")), ask=0 if ask == "posts" else 1)
    return Question(animation=scene, text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, lay_out(n)[0] if ask == "posts" else lay_out(n)[1]))


@variant(difficulty=2, rungs=("easier", "aligned"),
         key_idea="Find how many black and white bars there are first: starting and ending with black means one more black.")
def wide_bars(rng, harder):
    """Ask for the wide bars instead - now the length really matters."""
    n, black, white, d = _code(rng, harder, 11, 25)
    wide = white - d
    text = (f"A bar code is made of {n} black and white bars taking turns, with a black bar at each "
            f"end. Each black bar is wide or narrow. There are {d} more white bars than wide black bars.")
    after = "How many wide black bars are there?"
    sol = f"There are {black} black and {white} white bars. Wide: {white} − {d} = {wide}."
    mistakes = [(black - d, f"take {d} away from the black bars instead of the white ones"),
                (white + d, f"add the {d} instead of taking it away"), (d + 1, "give the narrow bars, not the wide ones"),
                (white, "count all the white bars"), (black, "count all the black bars")]
    choices, ai = numeric_choices(wide, mistakes, rng, lo=0)
    scene = animate_pairs(n, *BARS, d, ("wide black bars", "narrow"), 0)
    return Question(animation=scene, text=text, figure=barcode_pic(rng), after_figure=after, choices=choices, answer=ai,
                    solution=sol,
                    check=value_check(choices, wide_narrow(n, d)[0]))


@variant(difficulty=2, rungs=("easier", "aligned"),
         key_idea="Starting and ending with red means one more red bead than blue; find those numbers before you use the clue.")
def necklace(rng, harder):
    """Same structure, different story: beads on a string."""
    n, red, blue, d = _code(rng, harder, 11, 25)
    big = blue - d
    small = red - big
    ask_small = rng.random() < 0.5
    name = rng.choice(NAMES)
    text = (f"{name} threads {n} beads on a string: red and blue take turns, and the string starts and "
            f"ends with a red bead. Each red bead is big or small. There are {d} more blue beads than "
            f"big red beads.")
    after = f"How many {'small' if ask_small else 'big'} red beads are there?"
    ans = small if ask_small else big
    sol = (f"There are {red} red and {blue} blue beads. Big red: {blue} − {d} = {big}. "
           + (f"Small red: {red} − {big} = {small}." if ask_small else ""))
    mistakes = ([(d, "forget that there is one more red bead than blue beads"), (big, "give the big beads, not the small ones"),
                 (small + 1, "count two more red beads than blue beads"), (red, "count all the red beads")]
                if ask_small else
                [(small, "give the small beads, not the big ones"), (red - d, f"take {d} away from the red beads instead of the blue ones"),
                 (blue + d, f"add the {d} instead of taking it away"), (blue, "count all the blue beads")])
    choices, ai = numeric_choices(ans, mistakes, rng, lo=0)
    scene = animate_pairs(n, ("#d9483b", "#cfe0f7"), (("red bead", "red beads"), ("blue bead", "blue beads")), d, ("big red beads", "small"), 1 if ask_small else 0)
    return Question(animation=scene, text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, wide_narrow(n, d)[1 if ask_small else 0]))


@variant(difficulty=3, rungs=("harder", "harder"),
         key_idea="Look at both ends: starting black and ending white means the bars come in pairs, as many black as white.")
def ends_differ(rng, harder):
    """Twist: starts black but ends white - now there are as many black bars as white."""
    n = rng.choice(range(14, 32, 2) if harder else range(10, 22, 2))
    black = white = n // 2
    d = rng.randint(1, white - 1)
    wide = white - d
    narrow = black - wide
    text = (f"A bar code is made of {n} black and white bars taking turns. It starts with a black bar "
            f"and ends with a <b>white</b> bar. Each black bar is wide or narrow. There are {d} more "
            f"white bars than wide black bars.")
    after = "How many narrow black bars are there?"
    sol = (f"Starting black and ending white, the bars come in pairs: {black} black and {white} white. "
           f"Wide: {white} − {d} = {wide}. Narrow: {black} − {wide} = {narrow}.")
    mistakes = [(d + 1, "think there is one more black bar, as if the code ended black"),
                (wide, "give the wide bars, not the narrow ones"), (d - 1, "think there is one more white bar than black"),
                (black, "count all the black bars")]
    choices, ai = numeric_choices(narrow, mistakes, rng, lo=0)
    scene = animate_pairs(n, *BARS, d, ("wide black bars", "narrow"), 1)
    return Question(animation=scene, text=text, after_figure=after, choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, wide_narrow(n, d)[1]))

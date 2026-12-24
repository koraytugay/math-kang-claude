"""2023 Q24 (Canada, Grade 5-6) - stakes along a track: add stakes so that all sections are equal.

Original: Four stakes are placed along a 120 m track, as shown. [A line with a stake at each end and two in
between: sections of 24 m, 30 m and 66 m.]
What is the smallest number of stakes that should be added so that the track is divided into sections of equal
length?  (A) 12  (B) 15  (C) 17  (D) 20  (E) 37
Answer: C = 17 (no answer key for this exam; solved by us, confirmed by the parent). The longest length that
fits into 24, 30 and 66 is 6 m, so there are 120 / 6 = 20 sections, which need 21 stakes. 4 are already there,
so 17 are added.

Core skill: the equal sections must fit exactly into every section you see, so find the longest length that
goes into all of them (the fewer the sections, the fewer the stakes). Then stakes = sections + 1, and take
away the stakes that are already there. Traps: counting sections instead of stakes (20), forgetting the stakes
already there (21), a length that fits but is too short (3 m: 37).

Steps (parent, 2026-12-16: grade 4 kids, keep it easier): one section with the length given, two sections
with the length given, finding the longest length that fits, two sections without the length, then two
aligned ones like the contest (stakes to add; stakes there will be).

`check` tries every section length from 1 m up, keeps the ones that put a stake on every stake that is
already there, and counts the stakes for each.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from functools import reduce
from math import gcd

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import numeric_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q24",
    "skill": "Find the longest length that fits exactly into every section; the track then has one more stake "
             "than sections, and some stakes are already there",
    "topics": ["arithmetic", "patterns"],
    "keywords": ["stakes on a track", "equal sections", "longest length that fits"],
    "sticker": ("🚧", "Track marker"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}

WORDS = {2: "Two", 3: "Three", 4: "Four", 5: "Five"}


# ---------------------------------------------------------------- independent search
def best(parts):
    """(fewest stakes added, all stakes then, section length), trying every length from 1 m up."""
    marks = [0]
    for p in parts:
        marks.append(marks[-1] + p)
    total = marks[-1]
    options = []
    for d in range(1, total + 1):
        if total % d == 0 and all(m % d == 0 for m in marks):
            stakes = total // d + 1
            options.append((stakes - len(marks), stakes, d))
    return min(options)


def stakes_for(parts, d):
    """Stakes added when every section is cut into pieces of d m (counted piece by piece)."""
    return sum(p // d - 1 for p in parts)


# ---------------------------------------------------------------- building
def make_parts(rng, n, g_choices, k_lo, k_hi):
    """n section lengths, all multiples of g, with g the longest length that fits all of them."""
    while True:
        g = rng.choice(g_choices)
        ks = [rng.randint(k_lo, k_hi) for _ in range(n)]
        if len(set(ks)) == n and reduce(gcd, ks) == 1:
            parts = [g * k for k in ks]
            return parts, g


def track(parts):
    total = sum(parts)
    f = Fig(total, total * 0.22, max_px=230, margin=8)
    u = total / 100
    h = 14 * u
    y0 = 7 * u
    f.line((0, y0), (total, y0), width=0.9)
    x = 0
    for p in [0] + parts:
        x += p
        f.line((x, y0), (x, y0 + h), width=1.1)
    x = 0
    for p in parts:
        f.line((x + 0.8 * u, 2.5 * u), (x + p - 0.8 * u, 2.5 * u), width=0.5)
        for tip, s in ((x + 0.8 * u, 1), (x + p - 0.8 * u, -1)):
            f.poly([(tip, 2.5 * u), (tip + s * 2 * u, 3.4 * u), (tip + s * 2 * u, 1.6 * u)], fill=None, width=0.5)
        f.text(x + p / 2, -0.8 * u, f"{p} m", size=9)
        x += p
    return f.drawing()


def intro(parts):
    n = len(parts) + 1
    word = WORDS.get(n, str(n))
    return f"{word} stakes are placed along a {sum(parts)} m track, as shown."


def add_mistakes(parts, d):
    """Wrong answers for 'how many stakes to add' with sections of d m."""
    total, have = sum(parts), len(parts) + 1
    secs = total // d
    right = secs + 1 - have
    mist = [(secs + 1, "forget the stakes that are already there"),
            (secs, "count the sections, not the stakes"),
            (secs - have, "count the sections, not the stakes, and then take away the stakes already there"),
            (right + 2, "add new stakes at both ends of the track too"),
            (right - 1, "forget that a stake goes at the end of the track"),
            (max(parts) // d - 1, "add stakes only in the longest section"),
            (min(parts) // d - 1, "add stakes only in the shortest section")]
    for p in (2, 3, 5):
        if d % p == 0:
            mist.append((total // (d // p) + 1 - have, f"use sections of {d // p} m: they fit, but are not the "
                                                        "longest"))
            break
    return [(v, lab) for v, lab in mist if v >= 0 and v != right]


# ---------------------------------------------------------------- the animation (practice website)
def animate_track(parts, d, ask, given=False):
    """Find the length that fits into every section (or take the given one), then put the stakes.
    ask: add | all | length."""
    total, small, have = sum(parts), min(parts), len(parts) + 1
    s = 440 / total
    sc = anim.Scene(total, 92 / s, scale=s, margin=14)
    px = lambda v: v / s                                                                                                # noqa: E731
    y, starts = px(34), [sum(parts[:i]) for i in range(len(parts))]
    sc.actor("line", [anim.poly(anim.bar((0, y), (total, y), px(3)), fill="#444", width=0)])
    for i, (x, p) in enumerate(zip(starts, parts)):
        sc.actor(f"m{i}", [anim.text(0, 0, f"{p} m", 17)], x=x + p / 2, y=px(8))

    def tiles(name, c):
        """Pieces of c m along every section; what does not fit is red."""
        out = []
        for i, (x, p) in enumerate(zip(starts, parts)):
            for k in range(p // c):
                out.append(sc.actor(f"{name}{i}_{k}", [anim.rect(0, 0, c, px(14), fill="#ffd08a" if k % 2 == 0 else "#bcd8f8", width=1)], x=x + k * c, y=y, o=0))
            if p % c:
                out.append(sc.actor(f"{name}{i}_r", [anim.rect(0, 0, p % c, px(14), fill="#e0402f", width=1)], x=x + p - p % c, y=y, o=0))
        return out
    longer = [c for c in range(d + 1, small + 1) if small % c == 0]
    tries = [] if given else sorted({longer[0], longer[-1]}, reverse=True) if longer else []
    packs = {c: tiles(f"t{c}_", c) for c in [*tries, d]}
    new = [x for i, p in enumerate(parts) for x in range(starts[i] + d, starts[i] + p, d)]
    stake = lambda x, c: [anim.rect(x - px(2.5), y, px(5), px(46), fill=c, width=0.8)]                                   # noqa: E731
    for x in new:
        sc.actor(f"n{x}", stake(0, "#f08a24"), x=x, y=px(26), o=0)
    for x in [*starts, total]:
        sc.actor(f"s{x}", stake(0, "#222222"), x=x)
    lens = ", ".join(f"{p} m" for p in parts[:-1]) + (" and " if len(parts) > 1 else "") + f"{parts[-1]} m"
    before = None
    if given:
        sc.step(f"The track is {total} m long. {have} stakes are there already (black).")
    else:
        sc.step(f"One length must fit exactly into {lens}. The longer it is, the fewer stakes you need.")
    for c in tries:
        bad = next(p for p in parts if p % c)
        sc.step(f"{'Try' if before is None else 'Next try:'} {c} m. It fits into {small} m, but not into {bad} m: something is left over (red).",
                ([anim.move(before, o=0)] if before else []) + [anim.move(packs[c], o=1)])
        before = packs[c]
    fit = ", ".join(f"{p} = {p // d} × {d}" for p in parts)
    sc.step((f"Cut it into pieces of {d} m" if given else f"Now {d} m: it fits everywhere" if tries else f"The shortest section is {d} m, and {d} m fits everywhere") + f": {fit}.",
            ([anim.move(before, o=0)] if before else []) + [anim.move(packs[d], o=1)])
    if ask == "length":
        sc.step(f"So the longest length is {d} m.")
        return sc.data
    sc.step("Put a new stake (orange) wherever two pieces meet and there is no stake yet.", *[[anim.move(f"n{x}", o=1, y=0)] for x in new], ms=max(200, min(600, 5000 // len(new))))
    secs = total // d
    say = f"{total} ÷ {d} = {secs} pieces. There is always one more stake than pieces: {secs + 1} stakes."
    sc.step(say + (f" {have} were there already: {secs + 1} - {have} = {secs + 1 - have} new ones." if ask == "add" else ""))
    return sc.data


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="A stake goes at the end of every small section, but the last one is already there.")
def one_section(rng, harder):
    """One section with a stake at each end: put a stake every d m."""
    d = rng.choice([2, 3, 4, 5, 10])
    k = rng.randint(3, 6) if not harder else rng.randint(6, 10)
    parts = [d * k]
    right = k - 1
    mist = [(k + 1, "count the two stakes already at the ends as new ones"),
            (k, "count the sections, not the new stakes"),
            (k - 2, "take away one stake too many"),
            (d * k, "count the metres, not the stakes"),
            (2 * (k - 1), "put two stakes at each place"),
            (d, "give the length of a section, not the number of stakes")]
    choices, ai = numeric_choices(right, [(v, l) for v, l in mist if v != right and v >= 0], rng)
    text = (f"Two stakes are placed at the ends of a {d * k} m track, as shown. Peter wants to divide the track "
            f"into sections of {d} m.\n\nHow many stakes should he add?")
    sol = (f"{d * k} m ÷ {d} m = {k} sections. {k} sections need {k + 1} stakes (one more than the sections), "
           f"and 2 are already there: {k + 1} − 2 = {right}.")
    scene = animate_track(parts, d, "add", given=True)
    return Question(animation=scene, text=text, figure=track(parts), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, stakes_for(parts, d)))


@variant(difficulty=1,
         key_idea="Cut each section into the small pieces; every piece adds a stake except the last one in each section.")
def two_given(rng, harder):
    """Two sections, the length of the equal sections is given."""
    d = rng.choice([2, 3, 5] if not harder else [3, 4, 6])
    parts, _ = make_parts(rng, 2, [d], 2, 5 if not harder else 8)
    right = stakes_for(parts, d)
    choices, ai = numeric_choices(right, add_mistakes(parts, d), rng)
    total = sum(parts)
    text = (intro(parts) + f" Peter wants to divide the track into sections of {d} m.\n\n"
            "How many stakes should he add?")
    sol = (f"{total} m ÷ {d} m = {total // d} sections, which need {total // d + 1} stakes. "
           f"3 are already there: {total // d + 1} − 3 = {right}.")
    scene = animate_track(parts, d, "add", given=True)
    return Question(animation=scene, text=text, figure=track(parts), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, stakes_for(parts, d)))


@variant(difficulty=2,
         key_idea="The length must fit exactly into every section: try the lengths that fit the shortest section.")
def longest_length(rng, harder):
    """What is the longest length the equal sections can have?"""
    parts, g = make_parts(rng, 3 if harder else 2, [2, 3, 4, 5, 6], 2, 6)
    small = min(parts)
    mist = [(small, "use the shortest section, but it does not fit into the others"),
            (sum(parts), "take the whole track as one section"),
            (max(parts) - small, "take the difference between two sections")]
    mist += [(g // p, "pick a length that fits, but not the longest one") for p in (2, 3) if g % p == 0][:1]
    mist += [(g * p, "pick a length that fits only some sections") for p in (2, 3)]
    mist += [(1, "pick 1 m: it always fits, but it is not the longest")]
    mist = [(v, l) for v, l in mist if v != g]
    choices, ai = numeric_choices(g, mist, rng, unit="m")
    text = (intro(parts) + " Peter wants to add stakes so that the track is divided into sections of equal "
            "length.\n\nWhat is the longest length these equal sections can have?")
    sol = (f"The length must fit exactly into {', '.join(f'{p} m' for p in parts[:-1])} and {parts[-1]} m. "
           f"The longest one that does is {g} m ({', '.join(f'{p} = {p // g} × {g}' for p in parts)}).")
    scene = animate_track(parts, g, "length")
    return Question(animation=scene, text=text, figure=track(parts), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, best(parts)[2]))


@variant(difficulty=2,
         key_idea="First find the longest length that fits into both sections, then count the stakes.")
def two_sections(rng, harder):
    """Two sections, the length is not given: the contest question with one section less."""
    parts, g = make_parts(rng, 2, [2, 3, 4, 5, 6], 2, 7)
    right = stakes_for(parts, g)
    choices, ai = numeric_choices(right, add_mistakes(parts, g), rng)
    total = sum(parts)
    text = (intro(parts) + "\n\nWhat is the smallest number of stakes that should be added so that the track is "
            "divided into sections of equal length?")
    sol = (f"The longest length that fits into {parts[0]} m and {parts[1]} m is {g} m. {total} ÷ {g} = "
           f"{total // g} sections need {total // g + 1} stakes; 3 are already there: {right}.")
    scene = animate_track(parts, g, "add")
    return Question(animation=scene, text=text, figure=track(parts), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, best(parts)[0]))


def contest_parts(rng):
    return make_parts(rng, 3, [3, 4, 5, 6], 2, 9)


@variant(difficulty=3,
         key_idea="Find the longest length that fits into every section, count the stakes, then take away the ones already there.")
def contest(rng, harder):
    """The contest question: three sections."""
    parts, g = contest_parts(rng)
    right = stakes_for(parts, g)
    choices, ai = numeric_choices(right, add_mistakes(parts, g), rng)
    total = sum(parts)
    text = (intro(parts) + "\n\nWhat is the smallest number of stakes that should be added so that the track is "
            "divided into sections of equal length?")
    sol = (f"The longest length that fits into {parts[0]}, {parts[1]} and {parts[2]} m is {g} m. "
           f"{total} ÷ {g} = {total // g} sections need {total // g + 1} stakes (one more than the sections). "
           f"4 are already there: {total // g + 1} − 4 = {right}.")
    scene = animate_track(parts, g, "add")
    return Question(animation=scene, text=text, figure=track(parts), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, best(parts)[0]))


@variant(difficulty=3,
         key_idea="Find the longest length that fits into every section; the track has one more stake than sections.")
def all_stakes(rng, harder):
    """How many stakes will the track have in the end?"""
    parts, g = contest_parts(rng)
    total = sum(parts)
    right = total // g + 1
    mist = [(right - 1, "count the sections, not the stakes"),
            (right - 4, "take away the stakes that are already there"),
            (right + 4, "add the 4 stakes that are there to all the stakes"),
            (right - 5, "count the sections and take away the stakes already there"),
            (right - 2, "leave out the stakes at the two ends of the track")]
    for p in (2, 3, 5):
        if g % p == 0:
            mist.append((total // (g // p) + 1, f"use sections of {g // p} m: they fit, but are not the longest"))
            break
    choices, ai = numeric_choices(right, mist, rng)
    text = (intro(parts) + " Stakes are added so that the track is divided into sections of equal length, using "
            "as few stakes as possible.\n\nHow many stakes will be on the track then, counting the 4 that are "
            "already there?")
    sol = (f"The longest length that fits into {parts[0]}, {parts[1]} and {parts[2]} m is {g} m. "
           f"{total} ÷ {g} = {total // g} sections, and there is one more stake than sections: {right}.")
    scene = animate_track(parts, g, "all")
    return Question(animation=scene, text=text, figure=track(parts), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, best(parts)[1]))

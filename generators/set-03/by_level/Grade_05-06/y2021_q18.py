"""2021 Q18 (Canada, Grade 5-6) - two trains on a single track: where do they meet?

Original: There is a single train track between points X and Y [a line with 6 equal sections]. A train company wants
one train to leave from X and one train to leave from Y at the same time daily. Moving with constant speed it takes
180 minutes for a train to make a trip from X to Y and 60 minutes from Y to X. They want to build a double track to
avoid a crash. Where should the double track be?  [(A)-(E): the double track in section 1, 2, 3, 4 or 5 from X]
Answer (given by the parent): B. The train from Y is 3 times as fast. When they meet, the train from X has gone 1 part
of the way and the train from Y 3 parts: 1/4 of 6 sections = 1 and a half sections from X, in section 2.

Core skill: in the same time, a train that needs 3 times as long goes only a third as far. Share the track into
1 + 3 = 4 equal parts, or go forward step by step for both trains. Traps: they meet in the middle, mixing up the fast
and the slow train, taking 1/3 of the way instead of 1/4.

`check` moves both trains in tiny steps until they meet.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from fractions import Fraction

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import Choices, numeric_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q18",
    "skill": "In the same time the faster train goes more sections: move both trains step by step until they meet",
    "topics": ["time", "logic", "fractions"],
    "keywords": ["trains meeting", "double track", "fast and slow"],
    "sticker": ("🚆", "Train planner"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}


def tracks(n, doubles=(), numbered=False, ends=("X", "Y")):
    """The single track with n sections; below it one track (A), (B), ... for each double section."""
    plan = [None] + list(doubles)
    f = Fig(2 * n + 2.2, 1.7 * len(doubles) + 1.2, scale=14, margin=6)
    y = 1.7 * len(doubles) + 0.6
    for k, dbl in enumerate(plan):
        x0 = 1.6
        if dbl is not None:
            f.text(0, y, f"({'ABCDE'[k - 1]})", size=11)
        f.text(x0 - 0.6, y - 0.3, ends[0], size=11, italic=True)
        f.text(x0 + 2 * n + 0.6, y - 0.3, ends[1], size=11, italic=True)
        for s in range(1, n + 1):
            a = x0 + 2 * (s - 1)
            if s == dbl:
                for q in (0.42, -0.42):
                    f.polyline([(a, y), (a + 0.5, y + q), (a + 1.5, y + q), (a + 2, y)], width=1.4)
            else:
                f.line((a, y), (a + 2, y), width=1.4)
            if numbered:
                f.text(a + 1, y - 0.55, str(s), size=9)
        for s in range(n + 1):
            f.circle(x0 + 2 * s, y, 0.13, fill=colors.black)
        y -= 1.7
    return f.drawing()


def meet(n, tx, ty):
    """How many sections from X they meet (exact)."""
    return Fraction(n * ty, tx + ty)


def simulate(n, tx, ty):
    """Move both trains in steps of 1/60 minute until they have passed each other. -> section number."""
    a, b, t = Fraction(0), Fraction(n), 0
    while a < b:
        t += 1
        a, b = Fraction(n * t, 60 * tx), n - Fraction(n * t, 60 * ty)
    return int(Fraction(n * t, 60 * tx) - Fraction(1, 10 ** 6)) + 1


def pick(rng, ratios, sizes, base):
    """(sections, minutes from X, minutes from Y), meeting well inside a section."""
    while True:
        n, (p, q), t = rng.choice(sizes), rng.choice(ratios), rng.choice(base)
        m = meet(n, p * t, q * t)
        if Fraction(1, 5) < m - int(m) < Fraction(4, 5):
            return n, p * t, q * t


def section_labels(n, tx, ty, options, slow, fast):
    """What went wrong for each section that is not the right one."""
    m = meet(n, tx, ty)
    right = int(m) + 1
    lab = {}
    lo, hi = min(tx, ty), max(tx, ty)
    third = Fraction(n * lo, hi)
    third = int(third if tx > ty else n - third) + 1
    for i, s in enumerate(options):
        if s == right:
            continue
        if s == n + 1 - right:
            lab[i] = f"mix up which {slow} is faster"
        elif 2 * s in (n, n + 1, n + 2):
            lab[i] = "think they meet in the middle, but one of them is faster"
        elif s == third:
            lab[i] = f"forget that both {fast} move until they meet"
        else:
            lab[i] = f"pick a place where the two {fast} are not at the same time"
    return lab


def options(rng, n, right):
    """Five sections in order, with the right one."""
    keep = [s for s in range(1, n + 1) if s != right]
    drop = rng.sample(keep, n - 5)
    return [s for s in range(1, n + 1) if s not in drop]


def parts_text(n, tx, ty, who_x, who_y):
    k = max(tx, ty) // min(tx, ty)
    slow, fast = (who_x, who_y) if tx > ty else (who_y, who_x)
    m = meet(n, tx, ty)
    from_slow = m if tx > ty else n - m
    right = int(m) + 1
    end = "X" if tx > ty else "Y"
    a = int(from_slow)
    size = f"a bit more than {a} section{'s' if a != 1 else ''}" if a else "less than one section"
    return (f"The {fast} is {k} times as fast as the {slow}, so in the same time it goes {k} times as far. Share the way "
            f"into 1 + {k} = {k + 1} equal parts: they meet 1 part from {end}. One part is {n} ÷ {k + 1}, {size}, "
            f"so they meet in section {right} from X.")


# ---------------------------------------------------------------- the animation (practice website)
LINE, UP, DOWN = 1.9, 1.0, -0.65                      # height of the track; the two go above and below it


def _track_scene(n, right=None):
    """X ... Y with numbered sections; the section where it ends is there already, but invisible."""
    sc = anim.Scene(2 * n + 1.6, 3.6, scale=470 / (2 * n + 1.6), margin=8)
    if right:
        sc.actor("here", [anim.rect(_at(right - 1), LINE - 0.12, 2, 0.75, fill="#ffe27a", width=0)], o=0)
    dot = lambda x: anim.rect(x - 0.07, LINE - 0.12, 0.14, 0.24, fill="#222")                 # noqa: E731
    sc.actor("track", [anim.rect(_at(0), LINE - 0.03, 2 * n, 0.06, fill="#222", width=0)]
             + [dot(_at(s)) for s in range(n + 1)]
             + [anim.text(_at(s + 0.5), LINE + 0.35, s + 1, size=15) for s in range(n)]
             + [anim.text(_at(0) - 0.5, LINE, "X", size=19), anim.text(_at(n) + 0.5, LINE, "Y", size=19)])
    return sc


def _at(sections):
    """x of the point this many sections from X."""
    return 0.8 + 2 * float(sections)


def _rider(sc, name, face, sections, y, to_right):
    """Emoji look to the left, so the one going right is mirrored."""
    return sc.actor(name, [anim.text(0, 0, face, size=34, mirror=to_right)], x=_at(sections), y=LINE + y)


def animate_meeting(n, tx, ty, who_x, who_y, faces):
    """Both go at the same time, each at its own speed, until they meet. faces: (slow, fast)."""
    k, m = max(tx, ty) // min(tx, ty), meet(n, tx, ty)
    right, slow_x = int(m) + 1, tx > ty
    sc = _track_scene(n, right)
    part = Fraction(n, k + 1)
    for i in range(k + 1):                            # the equal parts: 1 for the slow one, k for the fast one
        mine = (i == 0) if slow_x else (i == k)
        sc.actor(f"part{i}", [anim.rect(_at(i * part), 0.1, 2 * float(part), 0.35, fill="#9cc7f5" if mine else "#f4a09a")],
                 o=0)
    a = _rider(sc, "a", faces[0 if slow_x else 1], 0, UP, True)
    b = _rider(sc, "b", faces[1 if slow_x else 0], n, DOWN, False)
    slow, fast = (who_x, who_y) if slow_x else (who_y, who_x)
    big = lambda s: s[0].upper() + s[1:]                                                      # noqa: E731
    sc.step(f"{big(who_x)} needs {tx} minutes for the whole way, {who_y} needs {ty} minutes. "
            f"So {fast} is {k} times as fast.")
    sc.step(f"In the same time {slow} goes 1 part (blue) and {fast} goes {k} parts (red). "
            f"So share the way into 1 + {k} = {k + 1} equal parts.",
            [anim.move([f"part{i}" for i in range(k + 1)], o=1)])
    sc.step("Now both start at the same time. Watch who gets farther!",
            [anim.move(a, x=_at(m)), anim.move(b, x=_at(m))], ms=4500)
    sc.step(f"They meet in section {right} from X.", [anim.move("here", o=1)])
    return sc.data


def animate_steps(n, a, b, k):
    """Every 10 minutes both trains move on by whole sections."""
    sc = _track_scene(n)
    x, y = _rider(sc, "a", "🚂", 0, UP, True), _rider(sc, "b", "🚂", n, DOWN, False)
    sc.step(f"The trains start at the same time. Between them there are {n} sections.")
    for j in range(1, k + 1):
        left = n - j * (a + b)
        sc.step(f"After {10 * j} minutes: {a} + {b} = {a + b} sections closer. "
                + (f"{left} sections are left between them." if left else "Nothing is left between them."),
                [anim.move(x, x=_at(j * a)), anim.move(y, x=_at(n - j * b))])
    sc.step(f"They meet after {10 * k} minutes.")
    return sc.data


def animate_one(n, per, done, t):
    """One train: a mark with the minutes at the end of every section."""
    sc = _track_scene(n, done + 1)
    for s in range(1, done + 1):
        sc.actor(f"t{s}", [anim.text(0, 0, per * s, size=17)], x=_at(s), y=LINE - 0.55, o=0)
    train = _rider(sc, "a", "🚂", 0, UP, True)
    sc.step(f"The whole trip takes {per * n} minutes and there are {n} sections: one section takes "
            f"{per * n} ÷ {n} = {per} minutes.")
    sc.step(f"After {per * done} minutes {done} {'section is' if done == 1 else 'sections are'} finished.",
            *[[anim.move(train, x=_at(s)), anim.move(f"t{s}", o=1)] for s in range(1, done + 1)])
    sc.step(f"{t} minutes is a bit more, so the train is already in the next section.",
            [anim.move(train, x=_at(Fraction(t, per)))])
    sc.step(f"After {t} minutes the train is in section {done + 1}.", [anim.move("here", o=1)])
    return sc.data


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="First find how many minutes the train needs for one section, then count the sections.")
def one_train(rng, harder):
    """Where is one train after some minutes?"""
    n = 5 if not harder else 6
    per = rng.choice([10, 12, 15, 20, 30] if not harder else [12, 15, 20, 25, 30])
    done = rng.randint(1, n - 2)
    t = per * done + rng.choice([m for m in range(per) if m % 5 == 0 and 0.2 * per < m < 0.8 * per] or [per // 2])
    right = done + 1
    opts = options(rng, n, right)
    lab = {}
    for i, s in enumerate(opts):
        if s == done:
            lab[i] = "give the last section it has finished; it is already in the next one"
        elif s == n + 1 - right:
            lab[i] = "count the sections from Y, but the train starts at X"
        elif s != right:
            lab[i] = "count with the wrong number of minutes for one section"
    text = (f"A train goes from X to Y with constant speed. The whole trip takes {per * n} minutes. The {n} sections of the "
            f"track are equally long.\n\nIn which section is the train {t} minutes after it left X?")
    sol = (f"One section takes {per * n} ÷ {n} = {per} minutes. After {per * done} minutes the train has finished "
           f"{done} section{'s' if done > 1 else ''}, so after {t} minutes it is in section {right}.")

    def check(i):
        s = int(opts[i])
        return (s - 1) * per < t < s * per

    return Question(text=text, figure=tracks(n, numbered=True), choices=Choices([f"section {s}" for s in opts], lab),
                    answer=opts.index(right), solution=sol, check=check, animation=animate_one(n, per, done, t))


@variant(difficulty=1, key_idea="Every 10 minutes both trains move: add the sections they go together.")
def sections_per_step(rng, harder):
    """Both trains step by step: when do they meet?"""
    while True:
        a, b = rng.choice([(1, 2), (1, 3), (2, 1), (3, 1), (1, 1)] if not harder else [(1, 2), (2, 1), (2, 3), (3, 2), (1, 3)])
        k = rng.randint(2, 3 if not harder else 4)
        n = (a + b) * k
        right = 10 * k
        hi = max(a, b)
        mist = [(10 * n, "count 10 minutes for every section"), (10 * (k - 1), "stop one step too early"),
                (10 * (k + 1), "go one step too far"), (k, "count the steps, not the minutes"),
                (n, "count the sections, not the minutes")]
        if n % hi == 0:
            mist.append((10 * n // hi, "let only one of the trains move"))
        if 5 <= n <= 12 and len({v for v, _ in mist} - {right}) >= 4:
            break
    choices, ai = numeric_choices(right, mist, rng, unit="minutes")
    sec = lambda v: f"{v} section{'s' if v > 1 else ''}"
    text = (f"The track between X and Y has {n} sections, all equally long. Two trains start at the same time, one from X "
            f"and one from Y.\n\n- The train from X goes {sec(a)} every 10 minutes.\n- The train from Y goes {sec(b)} "
            "every 10 minutes.\n\nAfter how many minutes do the trains meet?")
    sol = (f"Every 10 minutes the trains get {a} + {b} = {a + b} sections closer. {n} ÷ {a + b} = {k} steps of 10 minutes, "
           f"so they meet after {right} minutes.")
    t, x, y = 0, 0, n
    while x < y:
        t, x, y = t + 10, x + a, y - b
    return Question(text=text, figure=tracks(n), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, t if x == y else -1), animation=animate_steps(n, a, b, k))


@variant(difficulty=2, key_idea="One train goes twice as far in the same time: share the track into 1 + 2 equal parts.")
def twice_as_fast(rng, harder):
    """One train is twice as fast, and the text says so."""
    n, tx, ty = pick(rng, [(2, 1), (1, 2)], [5] if not harder else [5, 7], [15, 20, 25, 30, 35, 40, 45, 50, 60])
    right = int(meet(n, tx, ty)) + 1
    opts = options(rng, n, right)
    fast, slow = ("X", "Y") if tx < ty else ("Y", "X")
    text = (f"The track between X and Y has {n} sections, all equally long. Two trains start at the same time, one from X "
            f"and one from Y.\n\n- The train from X needs {tx} minutes to Y.\n- The train from Y needs {ty} minutes to X.\n"
            f"- So the train from {fast} goes 2 sections while the train from {slow} goes 1 section.\n\nIn which section "
            "do the trains meet?")
    return Question(text=text, figure=tracks(n, numbered=True), answer=opts.index(right),
                    choices=Choices([f"section {s}" for s in opts],
                                    section_labels(n, tx, ty, opts, "train", "trains")),
                    solution=parts_text(n, tx, ty, "train from X", "train from Y"),
                    animation=animate_meeting(n, tx, ty, "the train from X", "the train from Y", "🚂🚂"),
                    check=lambda i: opts[i] == simulate(n, tx, ty))


# ---------------------------------------------------------------- aligned variants
ALIGNED = [(3, 1), (1, 3), (3, 1), (1, 3), (2, 1), (1, 2), (4, 1), (1, 4)]


@variant(difficulty=3, key_idea="Compare how far each train goes in the same time, and share the track into that many equal parts.")
def contest(rng, harder):
    """The contest question."""
    n, tx, ty = pick(rng, ALIGNED, [5, 6, 7], [20, 30, 40, 45, 60])
    right = int(meet(n, tx, ty)) + 1
    opts = options(rng, n, right)
    ai = opts.index(right)
    text = ("There is a single train track between points X and Y, as shown at the top. A train company wants one train to "
            "leave from X and one train to leave from Y at the same time daily. Moving with constant speed it takes "
            f"{tx} minutes for a train to make a trip from X to Y and {ty} minutes from Y to X. They want to build a "
            "double track in one section, so that the trains can pass each other.\n\nWhere should the double track be?")
    return Question(text=text, figure=tracks(n, opts), answer=ai,
                    choices=Choices(list("ABCDE"), section_labels(n, tx, ty, opts, "train", "trains")),
                    solution=parts_text(n, tx, ty, "train from X", "train from Y") + f" That is picture {'ABCDE'[ai]}.",
                    animation=animate_meeting(n, tx, ty, "the train from X", "the train from Y", "🚂🚂"),
                    check=lambda i: opts[i] == simulate(n, tx, ty))


@variant(difficulty=3, key_idea="The one who needs less time goes farther before they meet: compare how far both go in the same time.")
def walker_cyclist(rng, harder):
    """The same with a walker and a cyclist on a path."""
    n, tx, ty = pick(rng, ALIGNED, [5, 6, 7], [10, 15, 20, 30])
    right = int(meet(n, tx, ty)) + 1
    opts = options(rng, n, right)
    x, y = ("Leo walks", "Ana cycles") if tx > ty else ("Leo cycles", "Ana walks")
    text = (f"A straight path from X to Y is divided into {n} equal sections. {x} from X to Y in {tx} minutes. {y} from Y to X "
            f"in {ty} minutes. They start at the same time and always keep the same speed.\n\nIn which section do they meet?")
    k = max(tx, ty) // min(tx, ty)
    fast, slow = ("Ana", "Leo") if tx > ty else ("Leo", "Ana")
    end = "X" if tx > ty else "Y"
    sol = (f"{fast} is {k} times as fast as {slow} and goes {k} times as far in the same time. Share the path into 1 + {k} = "
           f"{k + 1} equal parts: they meet 1 part ({n} ÷ {k + 1} sections) from {end}. That is in section {right}.")
    return Question(text=text, figure=tracks(n, numbered=True), answer=opts.index(right),
                    choices=Choices([f"section {s}" for s in opts],
                                    section_labels(n, tx, ty, opts, "one", "of them")),
                    solution=sol, check=lambda i: opts[i] == simulate(n, tx, ty),
                    animation=animate_meeting(n, tx, ty, "Leo", "Ana", "🚶🚴"))

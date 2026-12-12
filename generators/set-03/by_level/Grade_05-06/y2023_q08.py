"""2023 Q8 (Canada, Grade 5-6) - stairs going round a tower: how many steps can you not see?

Original: Claude climbs from the bottom to the top of the cylindrical tower shown. The steps are all equal
sized. Nine steps are visible. How many steps are not visible?  (A) 9  (B) 10  (C) 11  (D) 12  (E) 13
[Picture: a round tower with 21 rows; the steps are black and go up to the right round the tower: 2 at the
bottom on the right, 6 across the whole front in the middle, 1 at the top on the left.]
Answer: D = 12. No answer key for this exam: solved by us. The front half of the tower holds 6 steps, and the
stairs go round the back twice between the pieces we see, so 2 x 6 = 12 (also 21 rows - 9 steps).

Core skill: the stairs go on behind the tower in the same way, so every trip round the back hides as many
steps as one whole crossing of the front. Kids answer what they can see, or count only one trip.

In our drawing every step is exactly one brick wide and one row high, so no step is half hidden.
`check` counts the rows of the drawn tower and the black steps in the drawing.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
import math

from reportlab.lib import colors

from kangaroo import Fig, Question, variant
from kangaroo.choices import numeric_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q8",
    "skill": "The stairs go on round the back in the same way: find how many steps one whole crossing of the "
             "front holds, then see how often the stairs go behind the tower",
    "topics": ["spatial", "patterns", "counting"],
    "keywords": ["spiral stairs", "hidden steps", "round tower"],
    "sticker": ("🌀", "Stair spotter"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "aligned", "aligned"),
    "version": 1,
}

NAMES = ["Mia", "Leo", "Nina", "Sam", "Emma", "Ravi", "Zoe", "Ben"]
WORDS = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven",
         "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen"]
DARK = colors.Color(0.1, 0.1, 0.1)
BRICK = colors.Color(0.9, 0.9, 0.9)


class Tower:
    """A round tower with one step in every row. Angles are in degrees, 0 = straight at us, the front half
    is -90..90. A step is 180 / per_half degrees wide. The stairs start in front (`bottom` steps reach the right
    edge), go round the back `trips` times and end in front (`top` steps from the left edge)."""

    def __init__(self, per_half, bottom, trips, top):
        self.p, self.bottom, self.trips, self.top = per_half, bottom, trips, top
        self.w = 180 / per_half
        self.rows = bottom + trips * per_half + (trips - 1) * per_half + top
        self.start = 90 - bottom * self.w

    def angle(self, row):
        """Where the step of this row begins (-180..180)."""
        return (self.start + row * self.w + 180) % 360 - 180

    def front(self, row):
        return math.cos(math.radians(self.angle(row) + self.w / 2)) > 0

    def black(self):
        """The steps that are drawn: rows whose step is on the front."""
        return [r for r in range(self.rows) if self.front(r)]

    def draw(self):
        R, e, h = 50, 13, 7.5
        H = self.rows * h
        f = Fig(2 * R, H + 2 * e, scale=1, margin=4)

        def pt(deg, level):
            a = math.radians(deg)
            return R + R * math.sin(a), e + level * h - e * math.cos(a)

        def arc(a, b, level):
            return [pt(a + (b - a) * i / 8, level) for i in range(9)]

        edge = [-90 + i * self.w for i in range(self.p + 1)]
        body = [q for a, b in zip(edge, edge[1:]) for q in arc(a, b, 0)]
        body += [q for a, b in reversed(list(zip(edge, edge[1:]))) for q in arc(b, a, self.rows)]
        f.poly(body, fill=BRICK, width=0.6)
        for r in self.black():
            a = self.angle(r)
            f.poly(arc(a, a + self.w, r) + arc(a + self.w, a, r + 1), fill=DARK, width=0.6)
        for level in range(self.rows):
            f.polyline([q for a, b in zip(edge, edge[1:]) for q in arc(a, b, level)], width=0.6)
        for a in edge:
            f.line(pt(a, 0), pt(a, self.rows), width=0.6)
        top = [(R + R * math.cos(math.radians(t)), e + H + e * math.sin(math.radians(t))) for t in range(0, 360, 6)]
        f.poly(top, fill=colors.white, width=0.8)
        return f.drawing()


def intro(name):
    return (f"{name} climbs from the bottom to the top of the round tower shown. The black steps go round and "
            "round the tower. The steps are all equal sized.")


def said(n):
    return f"{WORDS[n]} steps are visible." if n < len(WORDS) else f"{n} steps are visible."


def times(n):
    return {1: "once", 2: "twice"}.get(n, f"{n} times")


def why(t):
    return (f"One whole crossing of the front holds {t.p} steps, so every trip round the back hides {t.p} steps "
            f"too. The stairs go behind the tower {times(t.trips)}")


def hidden_choices(t, rng):
    """Options for 'how many steps are hidden?'."""
    seen, hid, k = t.bottom + (t.trips - 1) * t.p + t.top, t.trips * t.p, t.trips
    each = "in each trip round the back" if k > 1 else "behind the tower"
    mist = [(seen, "count the steps you can see, not the hidden ones"),
            (seen + hid, "count all the steps, not only the hidden ones"),
            (hid - k, f"leave out one step {each}"),
            (hid + k, f"count one step too many {each}"),
            (2 * hid, "count a whole turn for the back, not only half a turn")]
    if k > 1:
        mist.append((t.p, "count only one of the trips round the back"))
    mist += [(hid - 1, "miss one hidden step"), (hid + 1, "count one hidden step twice")]
    seen_values = {hid}
    mist = [(v, lab) for v, lab in mist if not (v in seen_values or seen_values.add(v))]
    return numeric_choices(hid, mist[:6], rng)


def total_choices(t, rng):
    """Options for 'how many steps altogether?'."""
    seen, hid, k = t.bottom + (t.trips - 1) * t.p + t.top, t.trips * t.p, t.trips
    total = seen + hid
    mist = [(seen, "count only the steps you can see"),
            (hid, "count only the steps you cannot see"),
            (total - k, "leave out one step behind the tower for every trip round the back"),
            (total + k, "count one step too many behind the tower for every trip round the back"),
            (seen + 2 * hid, "count a whole turn for the back, not only half a turn")]
    if k > 1:
        mist.append((seen + t.p, "count only one of the trips round the back"))
    mist += [(total - 1, "miss one step"), (total + 1, "count one step twice")]
    seen_values = {total}
    mist = [(v, lab) for v, lab in mist if not (v in seen_values or seen_values.add(v))]
    return numeric_choices(total, mist[:6], rng)


def two_trips(rng, harder):
    """A tower like the contest's: the stairs go round the back twice."""
    p = rng.choice([6, 7] if harder else [4, 5, 6])
    return Tower(p, rng.randint(1, 3), 2, rng.randint(1, 3))


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="The back of a round tower holds as many steps as the whole front from one edge to the other.")
def one_trip(rng, harder):
    """One trip round the back; a whole crossing of the front is drawn at the bottom."""
    p = rng.choice([6, 7] if harder else [4, 5, 6])
    t = Tower(p, p, 1, rng.randint(1, 3))
    choices, ai = hidden_choices(t, rng)
    text = (intro(rng.choice(NAMES)) + f" {said(t.p + t.top)}\n\nHow many steps are <b>not</b> visible?")
    sol = why(t) + f": {t.p} hidden steps."
    return Question(text=text, figure=t.draw(), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, t.rows - len(t.black())))


@variant(difficulty=2,
         key_idea="Look at how often the stairs disappear behind the tower, and how many steps fit back there each time.")
def hidden_steps(rng, harder):
    """The contest question."""
    t = two_trips(rng, harder)
    choices, ai = hidden_choices(t, rng)
    text = intro(rng.choice(NAMES)) + f" {said(len(t.black()))}\n\nHow many steps are <b>not</b> visible?"
    sol = why(t) + f": {t.trips} × {t.p} = {t.trips * t.p} hidden steps."
    return Question(text=text, figure=t.draw(), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, t.rows - len(t.black())))


@variant(difficulty=2,
         key_idea="Add the steps you can see to the steps hiding behind the tower, one trip at a time.")
def all_steps(rng, harder):
    """How many steps altogether?"""
    t = two_trips(rng, harder)
    choices, ai = total_choices(t, rng)
    name = rng.choice(NAMES)
    text = intro(name) + f"\n\nHow many steps does {name} climb altogether?"
    seen, hid = len(t.black()), t.trips * t.p
    sol = why(t) + (f", so {hid} steps are hidden. {seen} steps can be seen: "
                    f"{seen} + {hid} = {seen + hid} steps.")
    return Question(text=text, figure=t.draw(), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, t.rows))


@variant(difficulty=3,
         key_idea="From the opposite side you see exactly the steps that were hidden before.")
def other_side(rng, harder):
    """The view from behind: the hidden steps are now the visible ones."""
    t = two_trips(rng, harder)
    choices, ai = hidden_choices(t, rng)
    name, friend = rng.sample(NAMES, 2)
    text = (intro(name) + f" {said(len(t.black()))}\n\n{friend} looks at the tower from exactly the opposite "
            f"side. How many steps can {friend} see?")
    sol = (f"From the opposite side, {friend} sees exactly the steps that are hidden here. " + why(t)
           + f": {t.trips} × {t.p} = {t.trips * t.p} steps.")
    behind = sum(1 for r in range(t.rows) if not t.front(r))
    return Question(text=text, figure=t.draw(), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, behind))

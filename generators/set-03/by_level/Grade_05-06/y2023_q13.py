"""2023 Q13 (Canada, Grade 5-6) - a digital clock seen in a mirror.

Original: When I look in a mirror, I can see the image of my digital clock standing on the table behind me,
as shown (the mirror shows 12:15). What image will I see when I look in the mirror 30 minutes later?
(A) 12:22  (B) 12:55  (C) 15:15  (D) 15:55  (E) 21:21 (all drawn as seven-segment displays).
The mirror turns the order of the digits around and flips each digit (2 and 5 swap, 1 moves to the other
side of its box), so 12:15 in the mirror is really 21:51. 30 minutes later it is 22:21, and the mirror shows
that as 15:55.  Answer: D (answer key; the parent confirmed it).

Core skill: undo the mirror first (turn the order of the digits around AND flip each digit), do the clock
sum on the real time, then mirror the answer again. Kids add 30 minutes to the picture as it looks, or
undo only half of the mirror (reverse the order but forget to flip, or the other way round).

Times use only digits that are still digits in a mirror (0, 1, 2, 5, 8), like the contest. `check` reads
every option back from its drawn segments, flipped left to right (kangaroo.segdisplay.read_mirrored).

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
from kangaroo import Question, anim, variant
from kangaroo import segdisplay as sd
from kangaroo.choices import Choices, numeric_choices, text_choices, value_check
from kangaroo.figures import row

META = {
    "source": "set-03/by_level/Grade_05-06/2023 Q13",
    "skill": "Undo the mirror first: turn the order of the digits around and flip each digit (2 and 5 swap), "
             "work with the real time, then mirror the answer again",
    "topics": ["time", "spatial"],
    "keywords": ["mirror clock", "digital clock", "mirror image"],
    "sticker": ("🪞", "Mirror reader"),   # earned when this skill is solid (website)
    "rungs": ("easier", "aligned", "aligned", "aligned"),
    "version": 2,
}

INTRO = ("When I look in a mirror, I can see the image of my digital clock standing on the table behind me, "
         "as shown.")
LETTERS = "ABCDE"
DAY = 24 * 60


def hm(t):
    t %= DAY
    return t // 60, t % 60


def fmt(t):
    h, m = hm(t)
    return f"{h:02d}:{m:02d}"


def disp(t):
    return sd.time_display(*hm(t))


def friendly(t):
    h, m = hm(t)
    return h >= 10 and sd.friendly(h, m)


def mins(h, m):
    return h * 60 + m


def plain_time(display):
    """The time a display shows when read as it looks (None if a box is not a digit or it is no time)."""
    r = sd.read_plain(display, loose=True)
    if r is None or r[0] > 23 or r[1] > 59:
        return None
    return mins(*r)


def pick_time(rng, deltas, sign=1):
    """A real time and a step such that the clock shows digits before and after, and the mirror images
    look like real times too (like the contest's 12:15, which is really 21:51)."""
    ts = [t for t in range(10 * 60, DAY) if looks_real(t)]
    while True:
        t, d = rng.choice(ts), rng.choice(deltas)
        if looks_real(t + sign * d) and sd.mirror(disp(t)) != disp(t):
            return t, d


def looks_real(t):
    return friendly(t) and plain_time(sd.mirror(disp(t))) is not None


def duration(d):
    if d % 60 == 0:
        return f"{d // 60} hour{'s' if d > 60 else ''}"
    return f"{d} minutes" if d < 60 else f"1 hour and {d - 60} minutes"


def undo_text(img, t):
    return (f"The mirror turns the order of the digits around and flips each digit (2 and 5 swap places), "
            f"so {sd.as_text(img)} in the mirror is really {fmt(t)}.")


def picture_options(rng, right, wrong):
    """right: a display; wrong: [(display, label)]. Keeps the first 4 different ones. -> opts, labels, ai"""
    seen, opts = {right}, []
    for w, lab in wrong:
        if w not in seen:
            seen.add(w)
            opts.append((w, lab))
    if len(opts) < 4:
        raise ValueError("not enough different wrong pictures")
    opts = opts[:4] + [(right, None)]
    rng.shuffle(opts)
    ai = next(i for i, o in enumerate(opts) if o[1] is None)
    return [o[0] for o in opts], {i: o[1] for i, o in enumerate(opts) if o[1]}, ai


def retry(fn):
    for _ in range(300):
        try:
            return fn()
        except ValueError:
            continue
    raise RuntimeError("no question found")


# ---------------------------------------------------------------- the animation (practice website)
class Clocks:
    """Clock pictures under each other; turn(k) turns picture k over like a page, left to right."""

    def __init__(self, displays):
        self.sc = anim.Scene(sd.W + 0.4, 2.1 * len(displays), scale=58, margin=10)
        self.y = [2.1 * (len(displays) - 1 - k) + 0.2 for k in range(len(displays))]
        for k, disp in enumerate(displays):
            o = 1 if k == 0 else 0
            self.sc.actor(f"box{k}", [anim.rect(0.1, -0.05, sd.W + 0.2, sd.H + 0.05)]
                          + [anim.rect(0.2 + sd.COLON_X - 0.07, y - 0.07, 0.14, 0.14, fill="#111") for y in (0.55, 1.15)],
                          y=self.y[k], o=o)
            for j, (x, g) in enumerate(zip(sd.CELL_X, disp)):
                slots = sd._slots(-0.5)                 # drawn around the middle of the digit, so it can flip
                bar = lambda p, q: [(min(p[0], q[0]) - 0.055, min(p[1], q[1]) - 0.055),       # noqa: E731
                                    (max(p[0], q[0]) + 0.055, min(p[1], q[1]) - 0.055),
                                    (max(p[0], q[0]) + 0.055, max(p[1], q[1]) + 0.055),
                                    (min(p[0], q[0]) - 0.055, max(p[1], q[1]) + 0.055)]
                self.sc.actor(f"d{k}{j}", [anim.poly(*[bar(*ln) for ln in slots.values()], fill="#e4e4e4", width=0),
                                           anim.poly(*[bar(*slots[s]) for s in sorted(g)], fill="#111", width=0)],
                              x=0.2 + x + 0.5, y=self.y[k], o=o)

    def turn(self, *ks):
        return [anim.move(f"d{k}{j}", x=0.2 + sd.W - (x + 0.5), sx=-1) for k in ks for j, x in enumerate(sd.CELL_X)]

    def show(self, k):
        return [anim.move([f"box{k}"] + [f"d{k}{j}" for j in range(4)], o=1)]


TURN_OVER = "Turn the picture over from left to right, like a page. The order turns around and every digit flips."


def animate_read(t, later=0, again=False):
    """The mirror picture, turned back into the real time; later: some minutes on; again: and into the mirror."""
    img, t2 = sd.mirror(disp(t)), t + later
    c = Clocks([img] + [disp(t2)] * bool(later))
    c.sc.step("This is what the mirror shows. We cannot read the time like this.")
    c.sc.step(TURN_OVER, c.turn(0))
    c.sc.step(f"Now we can read the real time: {fmt(t)}.")
    if later:
        c.sc.step(f"{duration(abs(later)).capitalize()} {'later' if later > 0 else 'earlier'} the real time is {fmt(t2)}.",
                  c.show(1))
    if again:
        c.sc.step("What does the mirror show then? Turn this one over too.", c.turn(1))
        c.sc.step(f"This is the mirror picture of {fmt(t2)}.")
    return c.sc.data


def animate_show(t):
    c = Clocks([disp(t)])
    c.sc.step(f"The clock shows {fmt(t)}. A mirror swaps left and right.")
    c.sc.step(TURN_OVER, c.turn(0))
    c.sc.step(f"This is the mirror picture of {fmt(t)}.")
    return c.sc.data


def animate_two(t, d):
    c = Clocks([sd.mirror(disp(t)), sd.mirror(disp(t + d))])
    c.sc.step("This is the first picture in the mirror.")
    c.sc.step("And this is the second one.", c.show(1))
    c.sc.step(TURN_OVER, c.turn(0), c.turn(1))
    c.sc.step(f"The real times are {fmt(t)} and {fmt(t + d)}.")
    c.sc.step(f"From {fmt(t)} to {fmt(t + d)} is {d} minutes.")
    return c.sc.data


# ---------------------------------------------------------------- variants
@variant(difficulty=1,
         key_idea="To read a clock in a mirror, read it from right to left and flip every digit: a 2 becomes a 5 and a 5 becomes a 2.")
def real_time(rng, harder):
    """What time is it really? (only undo the mirror)"""
    def build():
        t, _ = pick_time(rng, [0])
        img = sd.mirror(disp(t))
        wrong = [(sd.as_text(img), "read the time just as it looks in the mirror"),
                 (sd.as_text(sd.flip_only(img)), "flip each digit but keep them in the same order"),
                 (sd.as_text(sd.reverse_only(img)), "turn the order around but forget to flip each digit"),
                 (sd.as_text(img)[3:] + ":" + sd.as_text(img)[:2], "swap the two sides of the clock but keep each side as it looks"),
                 (sd.as_text(sd.upside_down(sd.reverse_only(img))), "turn the picture upside down instead of flipping it")]
        wrong = [(w, lab) for w, lab in wrong if "?" not in w and w != fmt(t)]
        choices, ai = text_choices(fmt(t), wrong, rng)
        return t, img, choices, ai
    t, img, choices, ai = retry(build)
    text = INTRO + "\n\nWhat time does the clock really show?"
    sol = undo_text(img, t)
    real = sd.read_mirrored(img)
    return Question(text=text, figure=sd.draw(img), choices=choices, answer=ai, solution=sol,
                    check=lambda i: choices[i] == f"{real[0]:02d}:{real[1]:02d}", animation=animate_read(t))


@variant(difficulty=1,
         key_idea="A mirror turns the order of the digits around and flips each digit too.")
def what_mirror_shows(rng, harder):
    """The clock shows a time: what do you see in the mirror?"""
    def build():
        t, _ = pick_time(rng, [0])
        c = disp(t)
        wrong = [(sd.reverse_only(c), "turn the order around but forget to flip each digit"),
                 (sd.flip_only(c), "flip each digit but keep them in the same order"),
                 (c, "draw the clock just as it is"),
                 (sd.upside_down(c), "flip it upside down instead of left to right"),
                 (sd.upside_down(sd.reverse_only(c)), "turn the clock upside down instead of flipping it")]
        return t, c, picture_options(rng, sd.mirror(c), wrong)
    t, c, (opts, labels, ai) = retry(build)
    text = (f"My digital clock shows {fmt(t)}. It stands on the table behind me, and I look at it in a mirror."
            "\n\nWhat do I see in the mirror?")
    sol = (f"The mirror turns the order of the digits around and flips each digit (2 and 5 swap places, "
           f"1 moves to the other side of its box). So {fmt(t)} looks like picture {LETTERS[ai]}.")
    real = sd.read_plain(c)
    return Question(text=text, choices=Choices([f"clock {L}" for L in LETTERS], labels),
                    choice_figures=[sd.draw(o, max_px=60) for o in opts], answer=ai, solution=sol,
                    check=lambda i: sd.read_mirrored(opts[i]) == real, animation=animate_show(t))


@variant(difficulty=2, rungs=("easier", "easier"),
         key_idea="First find the real time behind the mirror, then add the minutes to the real time.")
def real_time_later(rng, harder):
    """What time will the clock really show 30 minutes later? (undo the mirror, then add)"""
    def build():
        t, d = pick_time(rng, [30, 60, 90] if harder else [30])
        img = sd.mirror(disp(t))
        wrong = []
        seen_t = plain_time(img)
        if seen_t is not None:
            wrong.append((fmt(seen_t + d), f"add {duration(d)} to the time as it looks in the mirror"))
        wrong += [(fmt(t), f"forget to add the {duration(d)}"),
                  (fmt(t - d), f"go back {duration(d)} instead of forward"),
                  (sd.as_text(sd.mirror(disp(t + d))), "write the new time as the mirror would show it")]
        h, m = hm(t)
        if m + d % 60 >= 60:
            wrong.append((f"{h + d // 60:02d}:{m + d % 60:02d}", "forget that 60 minutes make one hour"))
        wrong = [(w, lab) for w, lab in wrong if "?" not in w and w != fmt(t + d)]
        choices, ai = text_choices(fmt(t + d), wrong, rng)
        return t, d, img, choices, ai
    t, d, img, choices, ai = retry(build)
    text = INTRO + f"\n\nWhat time will the clock really show {duration(d)} later?"
    sol = undo_text(img, t) + f" {duration(d).capitalize()} later it is {fmt(t + d)}."
    real = sd.read_mirrored(img)
    target = fmt(mins(*real) + d)
    return Question(text=text, figure=sd.draw(img), choices=choices, answer=ai, solution=sol,
                    check=lambda i: choices[i] == target, animation=animate_read(t, d))


def mirror_later(rng, harder, sign):
    """The contest question: the mirror image some minutes later (sign +1) or earlier (sign -1)."""
    deltas = [30, 50, 70, 90] if harder else [30]
    word = "later" if sign > 0 else "earlier"
    go = "forward" if sign < 0 else "back"

    def build():
        t, d = pick_time(rng, deltas, sign)
        t2 = t + sign * d
        img = sd.mirror(disp(t))
        wrong = []
        seen_t = plain_time(img)
        if seen_t is not None:
            wrong.append((disp(seen_t + sign * d), f"{'add' if sign > 0 else 'take'} {duration(d)} "
                                                   f"{'to' if sign > 0 else 'from'} the time as it looks in the mirror"))
        wrong += [(disp(t2), "forget that the mirror flips the new time too"),
                  (sd.reverse_only(disp(t2)), "turn the order around but forget to flip each digit"),
                  (sd.flip_only(disp(t2)), "flip each digit but keep them in the same order"),
                  (sd.mirror(disp(t - sign * d)), f"go {go} {duration(d)} instead"),
                  (img, f"forget to {'add' if sign > 0 else 'take away'} the {duration(d)}")]
        return t, d, t2, img, picture_options(rng, sd.mirror(disp(t2)), wrong)
    t, d, t2, img, (opts, labels, ai) = retry(build)
    if sign > 0:
        text = INTRO + f"\n\nWhat image will I see when I look in the mirror {duration(d)} later?"
    else:
        text = (INTRO + f" This is what I see now.\n\n"
                f"What image did I see when I looked in the mirror {duration(d)} earlier?")
    sol = (undo_text(img, t) + f" {duration(d).capitalize()} {word} it is {fmt(t2)}. "
           f"In the mirror {fmt(t2)} looks like {sd.as_text(sd.mirror(disp(t2)))}: picture {LETTERS[ai]}.")
    real = sd.read_mirrored(img)
    target = hm(mins(*real) + sign * d)

    return Question(text=text, figure=sd.draw(img), choices=Choices([f"clock {L}" for L in LETTERS], labels),
                    choice_figures=[sd.draw(o, max_px=60) for o in opts], answer=ai, solution=sol,
                    check=lambda i: sd.read_mirrored(opts[i]) == target,
                    animation=animate_read(t, sign * d, again=True))


@variant(difficulty=2,
         key_idea="Undo the mirror, add the minutes to the real time, then mirror the new time again.")
def mirror_image_later(rng, harder):
    return mirror_later(rng, harder, +1)


@variant(difficulty=3,
         key_idea="Undo the mirror, go back in time on the real clock, then mirror that time again.")
def mirror_image_earlier(rng, harder):
    return mirror_later(rng, harder, -1)


@variant(difficulty=3,
         key_idea="Turn both mirror pictures into real times first, then count the minutes from one to the other.")
def how_long(rng, harder):
    """Two mirror pictures: how many minutes passed?"""
    def build():
        t, d = pick_time(rng, [20, 30, 40, 50, 70, 80] if harder else [20, 30, 40])
        a, b = sd.mirror(disp(t)), sd.mirror(disp(t + d))
        mist = []
        pa, pb = plain_time(a), plain_time(b)
        if pa is not None and pb is not None:
            mist.append((abs(pb - pa), "subtract the times as they look in the mirror"))
        h1, m1 = hm(t)
        h2, m2 = hm(t + d)
        mist += [((h2 * 100 + m2) - (h1 * 100 + m1), "subtract the clock numbers as if an hour had 100 minutes"),
                 (d + 60, "count one hour too many"),
                 (abs(m2 - m1), "subtract only the minutes and forget the hour"),
                 (60 - d, "count the minutes the wrong way round the hour")]
        mist = [(v, lab) for v, lab in mist if v > 0 and v != d]
        if len({v for v, _ in mist}) < 4:
            raise ValueError("too few mistakes")
        return t, d, a, b, mist
    t, d, a, b, mist = retry(build)
    choices, ai = numeric_choices(d, mist, rng, unit="minutes")
    text = ("I look at my digital clock in a mirror: it stands on the table behind me. First I see the left "
            "picture in the mirror, later the right picture.\n\nHow many minutes passed?")
    sol = (undo_text(a, t) + f" And {sd.as_text(b)} in the mirror is really {fmt(t + d)}. "
           f"From {fmt(t)} to {fmt(t + d)} is {d} minutes.")
    ra, rb = sd.read_mirrored(a), sd.read_mirrored(b)
    passed = (mins(*rb) - mins(*ra)) % DAY
    return Question(text=text, figure=row([sd.draw(a), sd.draw(b)], gap=30), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, passed), animation=animate_two(t, d))

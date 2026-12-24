"""2020 Q12 (IKMC, Class 3-4 Ecolier) - a fence of 1 metre poles: rails and posts, one more post than metres.

Original: Lonneke builds a fence using 1 metre long poles. The picture shows a 4 metres long fence.
How many poles does Lonneke need to build a 10 metres long fence?
(A) 22  (B) 30  (C) 33  (D) 40  (E) 42      Answer key (Ecolier row): E.
Figure: two rows of rails (at the top and in the middle), 4 poles each, and 5 posts, each made of
2 poles one above the other: 8 + 10 = 18 poles.

Solution: a 10 metre fence has 2 rows of 10 rails = 20 poles, and 11 posts of 2 poles = 22 poles:
42 poles.

Core skill: split the fence into parts that grow in the same way (rails: one per metre in each row;
posts: one MORE than the metres) and count each part for the new length. Traps: scaling up the
picture (18 poles for 4 m, so 45 for 10 m), forgetting the extra post at the end (40), counting a
post as one pole.

Answer checks build the fence as a set of 1 metre pieces on a grid (the same pieces the picture
draws) and count them, or try every length.
"""
from reportlab.lib import colors

from kangaroo import Fig, Question, anim, numeric_choices, value_check, variant

META = {
    "source": "set-02/by_level/Class_03-04_Ecolier/2020 Q12",
    "skill": "Split the fence into rails and posts: each row of rails has one pole per metre, and there is one "
             "more post than metres",
    "topics": ["patterns", "counting", "arithmetic"],
    "keywords": ["fence poles", "one more post", "growing fence"],
    "sticker": ("🪵", "Fence builder"),   # earned when this skill is solid (website)
    "rungs": ("aligned", "aligned", "harder", "harder"),   # vs the original; some variants rate themselves
    "version": 5,
}

NAMES = ["Lonneke", "Mia", "Leo", "Anna", "Tom", "Sara", "Ben", "Zoe"]
WOOD = colors.Color(0.89, 0.81, 0.69)


def m(n):
    return f"{n} {'metre' if n == 1 else 'metres'}"


# ------------------------------------------------------------------ the fence
def fence(L, rails, high):
    """The fence as a set of 1 metre pieces: ('post', x, y) from (x, y) up to (x, y+1), and
    ('rail', x, y) from (x, y) to (x+1, y). Posts at x = 0..L, `high` poles tall; rails in the top
    `rails` rows (at heights high, high-1, ...)."""
    posts = {("post", x, y) for x in range(L + 1) for y in range(high)}
    rows = {("rail", x, high - r) for x in range(L) for r in range(rails)}
    return posts | rows


def poles(L, rails, high):
    return len(fence(L, rails, high))


def figure(L, rails, high, max_px=None):
    f = Fig(L, high + 0.6, max_px=max_px or 38 * L, margin=8)
    t = 0.07
    for kind, x, y in sorted(fence(L, rails, high)):
        if kind == "post":
            f.rect(x - t, y + 0.6 + 0.012, 2 * t, 0.976, fill=WOOD, width=0.8)
    for kind, x, y in sorted(fence(L, rails, high)):
        if kind == "rail":
            f.rect(x - 0.04, y + 0.6 - t, 1.08, 2 * t, fill=WOOD, width=0.8)
    f.line((0, 0.25), (L, 0.25), width=0.7)
    f.line((0, 0.15), (0, 0.35), width=0.7)
    f.line((L, 0.15), (L, 0.35), width=0.7)
    f.text(L / 2, 0.0, m(L), size=10)
    return f.drawing()


def ladder_pic(H, max_px=None):
    """A ladder H metres tall: two sides of H poles each, and a rung (one pole) every metre, top and
    bottom too. Drawn from the same pieces as fence(H, 2, 1), turned upright: rails -> sides, posts -> rungs."""
    f = Fig(1.9, H + 0.2, max_px=max_px or 34 * (H + 0.2), margin=8)
    t = 0.07
    for kind, x, y in sorted(fence(H, 2, 1)):
        if kind == "rail":                      # a side piece: from height x to x+1, on the left (y=1) or right (y=0)
            f.rect(0.1 + (1 - y) - t, x + 0.1 + 0.012, 2 * t, 0.976, fill=WOOD, width=0.8)
    for kind, x, y in sorted(fence(H, 2, 1)):
        if kind == "post":                      # a rung at height x
            f.rect(0.1 - 0.04, x + 0.1 - t, 1.08, 2 * t, fill=WOOD, width=0.8)
    f.line((1.55, 0.1), (1.55, H + 0.1), width=0.7)
    f.line((1.45, 0.1), (1.65, 0.1), width=0.7)
    f.line((1.45, H + 0.1), (1.65, H + 0.1), width=0.7)
    f.text(1.75, H / 2 + 0.1, m(H), anchor="start", size=10)
    return f.drawing()


def pole_pic():
    f = Fig(1, 0.14, max_px=40, margin=3)
    f.rect(0, 0, 1, 0.14, fill=WOOD, width=0.8)
    return f.drawing()


def shape_words(rails, high):
    r = {1: "one row of rails", 2: "two rows of rails", 3: "three rows of rails"}[rails]
    return r, f"posts {high} {'pole' if high == 1 else 'poles'} high"


def count_mistakes(L, rails, high, L0):
    right = poles(L, rails, high)
    shown = poles(L0, rails, high)
    out = [(rails * L + high * L, "forget the extra post at the end"),
           (rails * L + (L + 1), "count each post as one pole")]
    if shown * L % L0 == 0:
        out.append((shown * L // L0, "scale up the picture, as if the poles grew in step with the length"))
    out.append((rails * L + high * (L + 2), "add one post too many"))
    out.append((right - rails, "count one rail too few in each row"))
    return [x for x in out if x[0] != right]


def solve_text(L, rails, high):
    rails_n, posts_n = rails * L, high * (L + 1)
    return (f"A fence of {m(L)} has {rails} {'row' if rails == 1 else 'rows'} of {L} rails = {rails_n} poles, and "
            f"{L + 1} posts (one more than the metres) of {high} {'pole' if high == 1 else 'poles'} = {posts_n} "
            f"poles. Together {rails_n + posts_n} poles.")


# ---------------------------------------------------------------- the animation (practice website)
def animate_fence(L, rails, high, ask, upright=False, start=0, have=0):
    """Build the fence metre by metre: the first post, then for every metre the rails and one more post.
    start: metres that stand already; upright: the same as a ladder; ask: total | long | more."""
    t = 0.11
    w, h = L + 0.4, high + 0.4
    if upright:
        w, h = h, w
    off = max(0, 0.75 * h - w) / 2                                      # a ladder stands in the middle
    w += 2 * off
    sc = anim.Scene(w, h, scale=min(70, 460 / w, 400 / h), margin=12)
    turned = lambda x, y, a, b: anim.rect(off + y, x, b, a, fill="#fff", width=1) if upright else anim.rect(x, y, a, b, fill="#fff", width=1)  # noqa: E731
    RAIL, POST, OLD = "#f0a850", "#5a94e0", "#d9c7a5"

    def piece(kind, x, y):
        """In the ladder the 'rails' are the sides and the 'posts' the rungs."""
        o = 0.2
        sh = turned(o + x - t, o + y + 0.02, 2 * t, 0.96) if kind == "post" else turned(o + x + 0.06, o + y - t, 0.88, 2 * t)
        fill = OLD if (x <= start if kind == "post" else x < start) and start else POST if kind == "post" else RAIL
        return {**sh, "f": fill}
    parts = {}
    for kind, x, y in sorted(fence(L, rails, high)):
        parts.setdefault((kind, x), []).append(piece(kind, x, y))
    for (kind, x), shapes in parts.items():
        sc.actor(f"{kind}{x}", shapes, o=1 if start and (x <= start if kind == "post" else x < start) else 0)
    post, rail = ("rung", "side poles") if upright else ("post", "rail" + ("s" if rails > 1 else ""))
    poles_ = lambda n: f"{n} pole{'' if n == 1 else 's'}"                                                               # noqa: E731
    per = rails + high
    if start:
        sc.step(f"The fence of {m(start)} stands already. Its last post is there too.")
    else:
        sc.step(f"Start with one {post} (blue): {poles_(high)}.", [anim.move("post0", o=1)])
    metre = lambda x: [anim.move(f"rail{x}", o=1), anim.move(f"post{x + 1}", o=1)]                                     # noqa: E731
    sc.step(f"One metre more: {rails} {rail} (orange) and one more {post} (blue). That is {rails} + {high} = {poles_(per)}.",
            [anim.move(f"rail{start}", o=1)], [anim.move(f"post{start + 1}", o=1)])
    rest = list(range(start + 1, L))
    done = {"total": f"Go on like this up to {m(L)}.", "more": f"Go on like this until it is {m(L)} long: {L} - {start} = {m(L - start)} more.",
            "long": f"Every metre more takes {poles_(per)}. Go on as long as the poles last."}[ask]
    sc.step(done, *[metre(x) for x in rest], ms=max(120, min(450, 4000 // max(1, len(rest)))))
    if ask == "total":
        sc.step(f"Orange: {L} metres, each with {rails} {rail}. {L} × {rails} = {L * rails}.")
        sc.step(f"Blue: one {post} more than metres, {L} + 1 = {L + 1}" + (f". {L + 1} × {high} = {(L + 1) * high}." if high > 1 else ".")
                + f" Together: {L * rails} + {(L + 1) * high} = {poles(L, rails, high)} poles.")
    elif ask == "more":
        n = L - start
        sc.step(f"{n} new metres, each with {poles_(per)}: {n} × {per} = {n * per} poles.")
    else:
        left = have - high - per * L
        sc.step(f"There are {have} poles. The first post takes {high}: {have} - {high} = {have - high} are left for the metres.")
        sc.step(f"{have - high} ÷ {per} = {L}" + (f", and {left} left over" if left else "") + f". So the fence is {m(L)} long.")
    return sc.data


# ------------------------------------------------------------------ questions
@variant(difficulty=1, rungs=("aligned", "harder"),
         key_idea="Split the fence into rails and posts: each row of rails has one pole per metre, and there is one more post than metres.")
def how_many_poles(rng, harder):
    """The contest question: the picture shows a short fence (2 rails, posts 2 high), how many for a longer one?"""
    L0 = rng.choice([3, 4, 5])
    if harder:
        L = rng.choice(range(15, 31))
    elif rng.random() < 0.4:
        L = 2 * L0                              # "double the picture" is the most tempting mistake
    else:
        L = rng.choice([x for x in range(7, 13) if x != L0])
    name = rng.choice(NAMES)
    ans = 2 * L + 2 * (L + 1)                  # rails + posts; the check counts the drawn pieces
    choices, ai = numeric_choices(ans, count_mistakes(L, 2, 2, L0), rng, lo=1)
    text = (f"{name} builds a fence using 1 metre long poles. The picture shows a fence that is {m(L0)} long."
            f"\n\nHow many poles does {name} need to build a fence that is {m(L)} long?")
    scene = animate_fence(L, 2, 2, "total")
    return Question(animation=scene, text=text, figure=figure(L0, 2, 2), choices=choices, answer=ai,
                    solution=f"The picture has {poles(L0, 2, 2)} poles. " + solve_text(L, 2, 2), difficulty=1,
                    check=value_check(choices, len(fence(L, 2, 2))))


@variant(difficulty=1, rungs=("easier", "easier"),
         key_idea="Count the rails and the posts separately: one rail per metre, and one more post than metres.")
def a_bit_longer(rng, harder):
    """Easier: one row of rails and posts one pole high, and only a little longer than the picture."""
    rails, high = (1, 2) if harder else (1, 1)
    L0 = rng.choice([3, 4])
    L = L0 + rng.choice([2, 3])
    name = rng.choice(NAMES)
    ans = rails * L + high * (L + 1)
    choices, ai = numeric_choices(ans, count_mistakes(L, rails, high, L0), rng, lo=1)
    text = (f"{name} builds a fence using 1 metre long poles. The picture shows a fence that is {m(L0)} long."
            f"\n\nHow many poles does {name} need to build a fence that is {m(L)} long?")
    scene = animate_fence(L, rails, high, "total")
    return Question(animation=scene, text=text, figure=figure(L0, rails, high), choices=choices, answer=ai,
                    solution=solve_text(L, rails, high), difficulty=1,
                    check=value_check(choices, len(fence(L, rails, high))))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Split any fence into rails and posts: each row of rails has one pole per metre, and there is one more post than metres.")
def other_fence(rng, harder):
    """A fence of another shape (3 rows of rails, posts 3 high, ...): the same split into rails and posts."""
    rails, high = rng.choice([(1, 2), (1, 3), (2, 3), (3, 3)])
    L0 = rng.choice([3, 4])
    L = rng.choice(range(16, 26) if harder else range(7, 13))
    name = rng.choice(NAMES)
    ans = rails * L + high * (L + 1)
    choices, ai = numeric_choices(ans, count_mistakes(L, rails, high, L0), rng, lo=1)
    text = (f"{name} builds a fence using 1 metre long poles. The picture shows a fence that is {m(L0)} long."
            f"\n\nHow many poles does {name} need to build a fence that is {m(L)} long?")
    scene = animate_fence(L, rails, high, "total")
    return Question(animation=scene, text=text, figure=figure(L0, rails, high), choices=choices, answer=ai,
                    solution=solve_text(L, rails, high), difficulty=2,
                    check=value_check(choices, len(fence(L, rails, high))))


@variant(difficulty=3,
         key_idea="Work out how many poles one metre more needs, then see how many metres the pile is enough for.")
def how_long(rng, harder):
    """Turned round: she has a pile of poles - how long is the longest fence she can build?"""
    rails, high = rng.choice([(2, 2), (1, 2), (2, 3)]) if harder else (2, 2)
    L0 = rng.choice([3, 4])
    L = rng.choice(range(9, 21))
    extra = rng.randint(1, rails + high - 1) if harder else 0
    have = poles(L, rails, high) + extra
    name = rng.choice(NAMES)
    per = rails + high
    shown = poles(L0, rails, high)
    mistakes = [(have // per, "share all the poles out per metre and forget the first post"),
                (have * L0 // shown, "scale down from the picture, as if the poles grew in step with the length"),
                (L + 1, "count the posts instead of the metres")]
    choices, ai = numeric_choices(L, mistakes, rng, lo=1, unit=("metre", "metres"))
    left = f", with {extra} {'pole' if extra == 1 else 'poles'} left over" if extra else ""
    text = (f"{name} builds a fence using 1 metre long poles. The picture shows a fence that is {m(L0)} long."
            f"\n\n{name} has {have} poles. How long is the longest fence like this that {name} can build?")
    sol = (f"The first post takes {high} {'pole' if high == 1 else 'poles'}; after that, every metre takes {rails} "
           f"rail{'s' if rails > 1 else ''} and one more post of {high}: {per} poles. ({have} - {high}) ÷ {per} = "
           f"{(have - high) // per}{left}, so {m(L)}.")
    best = max(x for x in range(1, have + 1) if len(fence(x, rails, high)) <= have)
    scene = animate_fence(L, rails, high, "long", have=have)
    return Question(animation=scene, text=text, figure=figure(L0, rails, high), choices=choices, answer=ai, solution=sol,
                    difficulty=3, check=value_check(choices, best))


@variant(difficulty=3,
         key_idea="Only the new part needs poles: count the rails and the posts for the extra metres.")
def make_it_longer(rng, harder):
    """Twist: the fence in the picture is already built - how many MORE poles to make it longer?"""
    rails, high = rng.choice([(2, 3), (3, 3)]) if harder else (2, 2)
    L0 = rng.choice([3, 4, 5])
    add = rng.choice(range(4, 9) if not harder else range(8, 16))
    L = L0 + add
    name = rng.choice(NAMES)
    ans = poles(L, rails, high) - poles(L0, rails, high)
    mistakes = [(ans + high, "add an extra post for the new part, as if it were a fence of its own"),
                (poles(L, rails, high), "count all the poles of the long fence"),
                (add * rails, "add only the rails")]
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    text = (f"{name} has built this fence with 1 metre long poles. It is {m(L0)} long."
            f"\n\nHow many <b>more</b> poles does {name} need to make it {m(L)} long?")
    per = rails + high
    sol = (f"The end post is already there, so each new metre needs {rails} rail{'s' if rails > 1 else ''} and one "
           f"new post of {high}: {per} poles. {add} more metres: {add} x {per} = {ans} poles.")
    new = fence(L, rails, high) - fence(L0, rails, high)
    scene = animate_fence(L, rails, high, "more", start=L0)
    return Question(animation=scene, text=text, figure=figure(L0, rails, high), choices=choices, answer=ai, solution=sol,
                    difficulty=3, check=value_check(choices, len(new)))


@variant(difficulty=2, rungs=("aligned", "harder"),
         key_idea="Each side of the ladder grows by one pole per metre, and the rungs are one more than the metres.")
def ladder(rng, harder):
    """The same idea in another place: a ladder - the sides grow by one pole per metre, and there is one
    more rung than metres."""
    H0 = rng.choice([2, 3])
    H = rng.choice(range(14, 26) if harder else [x for x in range(5, 11) if x != H0])
    name = rng.choice(NAMES)
    ans = 2 * H + (H + 1)
    shown = 3 * H0 + 1
    mistakes = [(3 * H, "forget the extra rung at the end"), (2 * H + H - 1, "leave out the top and the bottom rung"),
                (3 * H + 2, "count one rung too many")]
    if shown * H % H0 == 0:
        mistakes.append((shown * H // H0, "scale up the picture, as if the poles grew in step with the height"))
    choices, ai = numeric_choices(ans, mistakes, rng, lo=1)
    text = (f"{name} builds a ladder using 1 metre long poles: two sides and a rung every metre, with a rung at the "
            f"bottom and at the top. The picture shows a ladder that is {m(H0)} tall."
            f"\n\nHow many poles does {name} need for a ladder that is {m(H)} tall?")
    sol = (f"The two sides have {H} poles each: {2 * H}. The rungs are one more than the metres: {H + 1}. "
           f"Together {ans} poles.")
    scene = animate_fence(H, 2, 1, "total", upright=True)
    return Question(animation=scene, text=text, figure=ladder_pic(H0), choices=choices, answer=ai, solution=sol, difficulty=2,
                    check=value_check(choices, len(fence(H, 2, 1))))

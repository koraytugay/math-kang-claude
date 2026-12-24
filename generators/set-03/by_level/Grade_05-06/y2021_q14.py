"""2021 Q14 (Canada, Grade 5-6) - round tours: the tour around the outside.

Original: The map shows three bus stations at points A, B and C. A tour from station A to the Zoo and the Port and
back to A is 10 km long. A tour from station B to the Park and the Zoo and back to B is 12 km long. A tour from
station C to the Port and the Park and back to C is 13 km long. A tour from the Zoo to the Park and the Port and back
to the Zoo is 15 km long. How long is the shortest tour from A to B to C and back to A?
(A) 18 km (B) 20 km (C) 25 km (D) 35 km (E) 50 km
Answer (given by the parent): B. The three station tours together go over all the outside roads and over each road
between Zoo, Park and Port once: 10 + 12 + 13 - 15 = 20.

Core skill: add the small tours, then take away the roads in the middle, which are not part of the big tour.
Traps: adding everything (50), forgetting to take away the middle (35), looking for the length of every single road.

The maps are made from real road lengths; `check` uses them to look for the shortest round trip through the
stations on the network of roads.

Grade 5-6 question for grade 4 kids: no step is harder than the original (parent, 2026-12-12).
"""
import math

from reportlab.lib import colors

from kangaroo import Fig, Question, anim, variant
from kangaroo.choices import numeric_choices, value_check

META = {
    "source": "set-03/by_level/Grade_05-06/2021 Q14",
    "skill": "Add the small tours, then take away the roads in the middle that the big tour does not use",
    "topics": ["arithmetic", "perimeter", "logic"],
    "keywords": ["round tours", "map with roads", "around the outside"],
    "sticker": ("🚌", "Tour guide"),   # earned when this skill is solid (website)
    "rungs": ("easier", "easier", "aligned", "aligned"),
    "version": 2,
}


# ---------------------------------------------------------------- the map
def angle(a, b, c):
    """Angle between the sides a and b of a triangle whose third side is c."""
    return math.degrees(math.acos((a * a + b * b - c * c) / (2 * a * b)))


def fine(a, b, c):
    return a + b > c and b + c > a and a + c > b and min(angle(a, b, c), angle(b, c, a), angle(a, c, b)) > 32


def apex(p, q, dp, dq, away):
    """The point at distance dp from p and dq from q, on the other side of pq than `away`."""
    d = math.dist(p, q)
    t = (dp * dp - dq * dq + d * d) / (2 * d)
    h = math.sqrt(dp * dp - t * t)
    ux, uy = (q[0] - p[0]) / d, (q[1] - p[1]) / d
    pts = [(p[0] + ux * t - s * uy * h, p[1] + uy * t + s * ux * h) for s in (1, -1)]
    return max(pts, key=lambda r: math.dist(r, away))


class Map:
    """Zoo, Port, Park in the middle; A next to Zoo and Port, B next to Zoo and Park, C next to Port and Park."""
    ROADS = [("A", "Zoo"), ("A", "Port"), ("B", "Zoo"), ("B", "Park"), ("C", "Port"), ("C", "Park"),
             ("Zoo", "Port"), ("Zoo", "Park"), ("Port", "Park")]

    def __init__(self, rng, small=False):
        while True:
            L = {r: rng.randint(3, 6 if small else 8) for r in self.ROADS}
            self.L = L
            if not all(fine(*self.sides(t)) for t in ("A", "B", "C", "mid")):
                continue
            x, y, z = (L[r] for r in self.ROADS[6:])
            zoo, port = (0.0, 0.0), (float(x), 0.0)
            park = apex(zoo, port, y, z, (0, 99))
            pos = {"Zoo": zoo, "Port": port, "Park": park}
            pos["A"] = apex(zoo, port, L["A", "Zoo"], L["A", "Port"], park)
            pos["B"] = apex(zoo, park, L["B", "Zoo"], L["B", "Park"], port)
            pos["C"] = apex(port, park, L["C", "Port"], L["C", "Park"], zoo)
            self.pos = pos
            apart = min(math.dist(pos[a], pos[b]) for a, b in (("A", "B"), ("B", "C"), ("A", "C")))
            around = max(sum(self.at(t, p) for t in ts) for p, ts in
                         (("Zoo", ("A", "B", "mid")), ("Port", ("A", "C", "mid")), ("Park", ("B", "C", "mid"))))
            if apart > 3.5 and around < 300 and self.shortest() == self.outside():
                return

    def sides(self, t):
        R = self.ROADS
        return [self.L[r] for r in {"A": (R[0], R[1], R[6]), "B": (R[2], R[3], R[7]), "C": (R[4], R[5], R[8]),
                                    "mid": R[6:]}[t]]

    def tri(self, t):
        return {"A": ("A", "Zoo", "Port"), "B": ("B", "Zoo", "Park"), "C": ("C", "Port", "Park"),
                "mid": ("Zoo", "Port", "Park")}[t]

    def at(self, t, p):
        """The angle of triangle t at the point p."""
        q, r = [v for v in self.tri(t) if v != p]
        dist = lambda a, b: self.L.get((a, b)) or self.L[b, a]
        return angle(dist(p, q), dist(p, r), dist(q, r))

    def tour(self, t):
        return sum(self.sides(t))

    def outside(self):
        return sum(self.L[r] for r in self.ROADS[:6])

    def shortest(self, stops=("A", "B", "C"), roads=None):
        """The shortest round trip through the stops, on the network of roads (all shortest ways)."""
        pts = list(self.pos)
        d = {(a, b): 0 if a == b else 10 ** 6 for a in pts for b in pts}
        for (a, b), v in self.L.items():
            if roads is None or (a, b) in roads:
                d[a, b] = d[b, a] = v
        for k in pts:
            for a in pts:
                for b in pts:
                    d[a, b] = min(d[a, b], d[a, k] + d[k, b])
        return sum(d[a, b] for a, b in zip(stops, stops[1:] + stops[:1]))

    def draw(self, tris=("A", "B", "C", "mid"), tours=(), lengths=(), bend=0.09, names=True):
        roads = [r for r in self.ROADS if any(set(r) <= set(self.tri(t)) for t in tris)]
        pts = {p: self.pos[p] for r in roads for p in r}
        x0, y0 = min(p[0] for p in pts.values()), min(p[1] for p in pts.values())
        w, h = max(p[0] for p in pts.values()) - x0, max(p[1] for p in pts.values()) - y0
        f = Fig(w, h, max_px=165, margin=32)
        P = {k: (x - x0, y - y0) for k, (x, y) in pts.items()}
        for i, (a, b) in enumerate(roads):
            (ax, ay), (bx, by) = P[a], P[b]
            b_ = bend * (1 if i % 2 else -1)
            mx, my = (ax + bx) / 2 - b_ * (by - ay), (ay + by) / 2 + b_ * (bx - ax)
            f.polyline([((1 - t) ** 2 * ax + 2 * t * (1 - t) * mx + t * t * bx,
                         (1 - t) ** 2 * ay + 2 * t * (1 - t) * my + t * t * by) for t in (k / 16 for k in range(17))],
                       width=1.6 if bend else 1.2)
            if (a, b) in lengths:
                qx, qy = (ax + bx + 2 * mx) / 4, (ay + by + 2 * my) / 4
                s = f.scale
                f.rect(qx - 8 / s, qy - 6 / s, 16 / s, 12 / s, fill=colors.white, width=0.4)
                f.text(qx, qy, str(self.L[a, b]), size=9)
        for t in tours:
            tx, ty = (sum(P[p][k] for p in self.tri(t)) / 3 for k in (0, 1))
            if bend:
                f.circle(tx, ty, 9.5 / f.scale, width=0.7)
            f.text(tx, ty, str(self.tour(t)), size=11)
        if names:
            for k, (x, y) in P.items():
                f.circle(x, y, 2.6 / f.scale, fill=colors.black)
                # write the name in the widest gap between the roads at this point
                ways = sorted(math.atan2(P[q][1] - y, P[q][0] - x) for r in roads if k in r for q in r if q != k)
                gaps = [((b - a) % math.tau or math.tau, a) for a, b in zip(ways, ways[1:] + ways[:1])]
                wide, start = max(gaps)
                dx, dy, n = math.cos(start + wide / 2), math.sin(start + wide / 2), 1
                off = 10 if len(k) == 1 else 13
                anchor = "middle" if abs(dx) < 0.45 * n else ("start" if dx > 0 else "end")
                f.text(x + dx / n * off / f.scale * (0.7 if anchor != "middle" else 1),
                       y + dy / n * off / f.scale, k, anchor=anchor, size=10)
        return f.drawing()


STATIONS = "The map shows three bus stations at points A, B and C."


def tour_text(t, m):
    a, b, c = {"A": ("station A", "Zoo", "Port"), "B": ("station B", "Park", "Zoo"),
               "C": ("station C", "Port", "Park"), "mid": ("the Zoo", "Park", "Port")}[t]
    back = a.replace("station ", "")
    return f"A tour from {a} to the {b} and the {c} and back to {back} is {m.tour(t)} km long."


def usable(mist, right):
    return [(v, t) for v, t in mist if v > 0 and v != right]


def enough(mist, right):
    return len({v for v, _ in usable(mist, right)}) >= 4


# ---------------------------------------------------------------- the animation (practice website)
BLUE, RED, GREEN, ROAD = "#4c8fdc", "#e05a4a", "#3fa85a", "#b5b5b5"


class Drive:
    """The map with roads that change colour and a bus that drives along them."""

    def __init__(self, m, tris, tours, lengths=(), bend=0.09, names=True):
        self.m, self.names, self.bend = m, names, bend
        roads = [r for r in m.ROADS if any(set(r) <= set(m.tri(t)) for t in tris)]
        pts = {p: m.pos[p] for r in roads for p in r}
        x0, y0 = min(p[0] for p in pts.values()), min(p[1] for p in pts.values())
        w, h = max(p[0] for p in pts.values()) - x0, max(p[1] for p in pts.values()) - y0
        self.scale = s = min(330 / max(w, h), 60)
        self.sc = sc = anim.Scene(w, h, scale=s, margin=46)
        self.P = P = {k: (x - x0, y - y0) for k, (x, y) in pts.items()}
        self.way = {}
        for i, (a, b) in enumerate(roads):
            (ax, ay), (bx, by) = P[a], P[b]
            b_ = bend * (1 if i % 2 else -1)
            mx, my = (ax + bx) / 2 - b_ * (by - ay), (ay + by) / 2 + b_ * (bx - ax)
            line = [((1 - t) ** 2 * ax + 2 * t * (1 - t) * mx + t * t * bx, (1 - t) ** 2 * ay + 2 * t * (1 - t) * my + t * t * by)
                    for t in (k / 12 for k in range(13))]
            self.way[a, b], self.way[b, a] = line, line[::-1]
            sc.actor(self.road(a, b), [anim.poly(*[anim.bar(p, q, 5.5 / s) for p, q in zip(line, line[1:])], fill=ROAD, width=0)])
        for r in lengths:
            x, y = self.way[r][6]
            sc.actor("len" + self.road(*r), [anim.poly([(-12 / s, -9 / s), (12 / s, -9 / s), (12 / s, 9 / s), (-12 / s, 9 / s)], width=0.8),
                                            anim.text(0, 0, m.L[r], 14)], x=x, y=y)
        for t in tours:
            x, y = (sum(P[p][k] for p in m.tri(t)) / 3 for k in (0, 1))
            sc.actor("sum" + t, [anim.text(0, 0, m.tour(t), 18)], x=x, y=y)
        if names:
            for k, (x, y) in P.items():
                ways = sorted(math.atan2(P[q][1] - y, P[q][0] - x) for r in roads if k in r for q in r if q != k)
                wide, start = max(((b - a) % math.tau or math.tau, a) for a, b in zip(ways, ways[1:] + ways[:1]))
                off = (16 if len(k) == 1 else 24) / s
                sc.actor("at" + k, [anim.poly(anim.disc(0, 0, 4.5 / s), fill="#222", width=0),
                                    anim.text(math.cos(start + wide / 2) * off, math.sin(start + wide / 2) * off, k, 15)], x=x, y=y)
            sc.actor("bus", [anim.text(0, 0, "🚌", 24)], x=P["A"][0], y=P["A"][1])

    @staticmethod
    def road(a, b):
        return "r" + "".join(sorted((a, b)))

    def go(self, stops, colour=None):
        """Phases: the bus drives along the stops, the roads behind it get the colour."""
        out = []
        for a, b in zip(stops, stops[1:]):
            if self.names:
                line = self.way[a, b]
                out.append([anim.move("bus", x=line[6][0], y=line[6][1])])
                last = [anim.move("bus", x=line[12][0], y=line[12][1])]
            else:
                last = []
            out.append(last + ([anim.move(self.road(a, b), f=colour)] if colour else []))
        return out

    def paint(self, roads, colour):
        return [anim.move([self.road(*r) for r in roads], f=colour)]

    def jump(self, k):
        return [[anim.move("bus", x=self.P[k][0], y=self.P[k][1])]] if self.names else []


INNER = [("Zoo", "Port"), ("Zoo", "Park"), ("Port", "Park")]


def animate_station(m, t, x):
    d = Drive(m, ("A",), ("A",), [INNER[0]])
    d.sc.step(f"The bus drives the whole tour: {t} km.", *d.go(["A", "Zoo", "Port", "A"], BLUE), ms=600)
    d.sc.step(f"The road from the Zoo to the Port is {x} km. The way through the station does not use it.", d.paint([INNER[0]], RED))
    d.sc.step(f"Take it away: {t} - {x} = {t - x} km.", [anim.move([d.road(*INNER[0]), "len" + d.road(*INNER[0])], o=0.15)] +
              d.paint([("A", "Zoo"), ("A", "Port")], GREEN), *d.jump("Zoo"), *d.go(["Zoo", "A", "Port"]), ms=600)
    return d.sc.data


def animate_two_tours(m, a, b, x):
    d = Drive(m, ("A", "mid"), ("A", "mid"), [INNER[0]])
    d.sc.step(f"The first tour, from the station: {a} km.", *d.go(["A", "Zoo", "Port", "A"], BLUE), ms=600)
    d.sc.step(f"The second tour, from the Park: {b} km.", *d.jump("Park"), *d.go(["Park", "Zoo", "Port", "Park"], BLUE), ms=600)
    d.sc.step(f"Together {a} + {b} = {a + b} km. The road in the middle ({x} km) was in both tours, so it was counted 2 times.",
              d.paint([INNER[0]], RED))
    d.sc.step(f"The tour around the outside does not use it: take it away 2 times. {a + b} - {x} - {x} = {a + b - 2 * x} km.",
              [anim.move([d.road(*INNER[0]), "len" + d.road(*INNER[0])], o=0.15)] +
              d.paint([("A", "Zoo"), ("Zoo", "Park"), ("Port", "Park"), ("A", "Port")], GREEN), *d.jump("A"),
              *d.go(["A", "Zoo", "Park", "Port", "A"]), ms=600)
    return d.sc.data


def animate_big(m, known=False, shapes=False):
    """The three tours one after the other, then the roads in the middle go away."""
    d = Drive(m, ("A", "B", "C", "mid"), ("A", "B", "C") if known else ("A", "B", "C", "mid"), INNER if known else (),
              bend=0 if shapes else 0.09, names=not shapes)
    a, b, c, k = (m.tour(t) for t in ("A", "B", "C", "mid"))
    unit = "cm" if shapes else "km"
    loops = (["A", "Zoo", "Port", "A"], ["B", "Park", "Zoo", "B"], ["C", "Port", "Park", "C"])
    for i, (stops, v) in enumerate(zip(loops, (a, b, c))):
        say = (f"Go around {'one outer triangle' if i == 0 else 'the next outer triangle'}: {v} cm." if shapes else
               f"{'Drive the tour of the first station' if i == 0 else 'The tour of the next station'}: {v} km.")
        d.sc.step(say, *(d.jump(stops[0]) if i else []), *d.go(stops, BLUE), ms=500)
    lines = "sides" if shapes else "roads"
    d.sc.step(f"Together: {a} + {b} + {c} = {a + b + c} {unit}. That is all the outside {lines}, and also the {lines} in the middle (red).", d.paint(INNER, RED))
    if known:
        x, y, z = (m.L[r] for r in INNER)
        d.sc.step(f"The {lines} in the middle are {x} + {y} + {z} = {k} km.")
    away = [d.road(*r) for r in INNER] + (["len" + d.road(*r) for r in INNER] if known else [])
    d.sc.step((f"The {lines} in the middle are the middle {'triangle' if shapes else 'tour'}: {k} {unit}. " if not known else "")
              + f"The outside does not use them: {a + b + c} - {k} = {a + b + c - k} {unit}.",
              [anim.move(away, o=0.15)] + d.paint(m.ROADS[:6], GREEN), *d.jump("A"),
              *(d.go(["A", "Zoo", "B", "Park", "C", "Port", "A"]) if d.names else []), ms=500)
    return d.sc.data


# ---------------------------------------------------------------- easier variants
@variant(difficulty=1, key_idea="A tour goes over all its roads: take away the road you do not use.")
def through_station(rng, harder):
    """One tour and one road: how long is the way over the station?"""
    while True:
        m = Map(rng, small=not harder)
        t, x = m.tour("A"), m.L["Zoo", "Port"]
        right = t - x
        mist = [(t, "give the whole tour"), (t + x, "add the road from the Zoo to the Port, but not take it away"),
                (x, "give the short way, not the way through A"), (t - 2 * x, "take the road away twice"),
                (right - 1, "make a small mistake in the subtraction"), (2 * right, "go there and back")]
        if enough(mist, right):
            break
    choices, ai = numeric_choices(right, usable(mist, right), rng, unit="km")
    text = (f"A bus tour from station A to the Zoo, then to the Port and back to A is {t} km long. The road from the Zoo to "
            f"the Port is {x} km long.\n\nHow long is the way from the Zoo to the Port through A?")
    sol = (f"The tour is made of three roads. Without the road from the Zoo to the Port there are {t} − {x} = {right} km "
           "left: the two roads through A.")
    scene = animate_station(m, t, x)
    return Question(text=text, animation=scene,
                    figure=m.draw(("A",), ("A",), (("Zoo", "Port"),)), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, m.L["A", "Zoo"] + m.L["A", "Port"]))


@variant(difficulty=1, key_idea="The road in the middle is in both small tours, but the big tour does not use it at all.")
def two_tours(rng, harder):
    """Two tours that share a road: how long is the tour around both?"""
    while True:
        m = Map(rng, small=not harder)
        a, b, x = m.tour("A"), m.tour("mid"), m.L["Zoo", "Port"]
        right = a + b - 2 * x
        mist = [(a + b, f"forget to take away the {x} km road in the middle"),
                (a + b - x, "take the middle road away only once, but it is in both tours"),
                (a + b + x, "add the middle road once more"), (max(a, b), "give only the longer one of the two tours"),
                (a + b - 3 * x, "take the middle road away too often")]
        if enough(mist, right):
            break
    choices, ai = numeric_choices(right, usable(mist, right), rng, unit="km")
    text = (f"A tour from station A to the Zoo, the Port and back to A is {a} km long. A tour from the Park to the Zoo, the "
            f"Port and back to the Park is {b} km long. The road from the Zoo to the Port is {x} km long.\n\nHow long is the "
            "tour around the outside: from A to the Zoo, the Park, the Port and back to A?")
    sol = (f"Both tours use the road from the Zoo to the Port, but the outside tour does not. "
           f"{a} − {x} = {a - x} km through A and {b} − {x} = {b - x} km through the Park: {a - x} + {b - x} = {right} km.")
    true = sum(m.L[r] for r in (("A", "Zoo"), ("Zoo", "Park"), ("Port", "Park"), ("A", "Port")))
    scene = animate_two_tours(m, a, b, x)
    return Question(text=text, animation=scene,
                    figure=m.draw(("A", "mid"), ("A", "mid"), (("Zoo", "Port"),)), choices=choices,
                    answer=ai, solution=sol, check=value_check(choices, true))


def big_mistakes(m, unit_word):
    a, b, c, k = (m.tour(t) for t in ("A", "B", "C", "mid"))
    right = a + b + c - k
    if unit_word == "tours":
        return [(a + b + c + k, "add all four tours"),
                (a + b + c, "forget to take away the roads between the Zoo, the Park and the Port"),
                (a + b + c - 2 * k, "take away the roads in the middle twice"),
                (k + a, "add only two of the tours"),
                (a + b, "add only the tours of A and B"),
                (right - a, "forget the tour of station A")]
    return [(a + b + c + k, "add all four perimeters"), (a + b + c, "forget to take away the sides inside the figure"),
            (a + b + c - 2 * k, "take away the sides of the middle triangle twice"),
            (k + a, "add only two of the triangles"), (a + b, "add only two of the triangles"),
            (right - a, "forget one of the triangles")]


@variant(difficulty=2, key_idea="Cut the middle road off each station's tour; what is left is the outside.")
def middle_known(rng, harder):
    """The contest map, with the length of each middle road written on it."""
    while True:
        m = Map(rng, small=not harder)
        right = m.outside()
        mist = big_mistakes(m, "tours")
        if enough(mist, right):
            break
    a, b, c = (m.tour(t) for t in "ABC")
    x, y, z = m.sides("mid")
    choices, ai = numeric_choices(right, usable(mist, right), rng, unit="km")
    text = (STATIONS + " The numbers on the roads in the middle are their lengths in km.\n\n"
            + "\n".join("- " + tour_text(t, m) for t in "ABC")
            + "\n\nHow long is the tour from A to B to C and back to A around the outside of the map?")
    sol = (f"Take the middle road off each tour: {a} − {x} = {a - x} km through A, {b} − {y} = {b - y} km through B, "
           f"{c} − {z} = {c - z} km through C. Together {a - x} + {b - y} + {c - z} = {right} km.")
    scene = animate_big(m, known=True)
    return Question(text=text, animation=scene,
                    figure=m.draw(tours="ABC", lengths=Map.ROADS[6:]), choices=choices, answer=ai,
                    solution=sol, check=value_check(choices, m.shortest()))


# ---------------------------------------------------------------- aligned variants
@variant(difficulty=3, key_idea="Add the tours of the three stations, then take away the roads in the middle all at once.")
def contest(rng, harder):
    """The contest question."""
    while True:
        m = Map(rng)
        right = m.outside()
        mist = big_mistakes(m, "tours")
        if enough(mist, right):
            break
    a, b, c, k = (m.tour(t) for t in ("A", "B", "C", "mid"))
    choices, ai = numeric_choices(right, usable(mist, right), rng, unit="km")
    text = (STATIONS + "\n\n" + "\n".join("- " + tour_text(t, m) for t in ("A", "B", "C", "mid"))
            + "\n\nHow long is the shortest tour from A to B to C and back to A?")
    sol = (f"The tours of A, B and C together are {a} + {b} + {c} = {a + b + c} km. They use all the outside roads, and "
           f"also each of the three roads between the Zoo, the Park and the Port once: that is {k} km. "
           f"{a + b + c} − {k} = {right} km.")
    scene = animate_big(m)
    return Question(text=text, animation=scene,
                    figure=m.draw(tours=("A", "B", "C", "mid")), choices=choices, answer=ai, solution=sol,
                    check=value_check(choices, m.shortest()))


@variant(difficulty=3, key_idea="Sides inside the figure are not part of its perimeter: add the outer triangles, then take the inner sides away.")
def triangles(rng, harder):
    """The same idea with perimeters: four triangles make one figure."""
    while True:
        m = Map(rng)
        right = m.outside()
        mist = big_mistakes(m, "triangles")
        if enough(mist, right):
            break
    a, b, c, k = (m.tour(t) for t in ("A", "B", "C", "mid"))
    choices, ai = numeric_choices(right, usable(mist, right), rng, unit="cm")
    text = ("The figure is made of four triangles. The number in each triangle is its perimeter in cm.\n\nWhat is the "
            "perimeter of the whole figure?")
    sol = (f"The three outer triangles together have {a} + {b} + {c} = {a + b + c} cm. The sides they share with the middle "
           f"triangle are inside the figure, and together they are {k} cm. {a + b + c} − {k} = {right} cm.")
    scene = animate_big(m, shapes=True)
    return Question(text=text, animation=scene,
                    figure=m.draw(tours=("A", "B", "C", "mid"), bend=0, names=False), choices=choices,
                    answer=ai, solution=sol, check=value_check(choices, m.outside()))

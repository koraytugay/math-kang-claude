// Plays an animated solution (kangaroo/anim.py): actors with a state, steps with a caption and phases of moves.
// The child clicks through the steps: Next shows the next one (its moves run once), Previous goes back at once.
// While the moves of a step run, Next is disabled (the kids clicked it again and again, thinking nothing happened).
// Nothing plays by itself. The state after every step is worked out first, so the buttons jump between known states.
"use strict";

const Animate = (() => {
    const NS = "http://www.w3.org/2000/svg", PHASE = 600, FASTER = 0.65;
    const still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
    const ease = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);
    const node = (tag, attrs, parent) => {
        const e = document.createElementNS(NS, tag);
        for (const k in attrs) e.setAttribute(k, attrs[k]);
        parent?.append(e);
        return e;
    };

    // ---- a cube net that folds in 3D (Scene.net)
    const add = (a, b, k = 1) => a.map((v, i) => v + k * b[i]);
    const RAD = Math.PI / 180;
    /** Turn v around a unit axis (Rodrigues). */
    function spin(v, [x, y, z], deg) {
        const c = Math.cos(deg * RAD), s = Math.sin(deg * RAD), d = (x * v[0] + y * v[1] + z * v[2]) * (1 - c);
        return [v[0] * c + (y * v[2] - z * v[1]) * s + x * d, v[1] * c + (z * v[0] - x * v[2]) * s + y * d,
            v[2] * c + (x * v[1] - y * v[0]) * s + z * d];
    }
    /** The squares of a net in state s, far ones first: {i, front, pts, arrow} on the screen (y up), depth z. */
    function faces(cube, s) {
        const th = s.fold * 90 * RAD, at = [];
        const look = (p) => {
            let v = p;
            cube.turns.forEach(([axis, deg], i) => { v = spin(v, axis, deg * Math.max(0, Math.min(1, s.turn - i))); });
            const a = s.az * RAD, e = s.el * RAD;
            const x = v[0] * Math.cos(a) - v[1] * Math.sin(a), y = v[0] * Math.sin(a) + v[1] * Math.cos(a);
            return [x, y * Math.sin(e) + v[2] * Math.cos(e), v[2] * Math.sin(e) - y * Math.cos(e)];
        };
        return cube.cells.map((q, i) => {
            let f = { c: [0, 0, 0.5], r: [1, 0, 0], u: [0, 1, 0], n: [0, 0, 1] };     // the first square: on top
            if (q.p != null) {                          // the others hang on a square and fold down along that edge
                const p = at[q.p], [di, dj] = q.d;
                const out = add(p.r.map((v) => v * di), p.u, dj);
                const down = add(out.map((v) => v * Math.cos(th)), p.n, -Math.sin(th));
                f = { c: add(add(p.c, out, 0.5), down, 0.5), n: add(p.n.map((v) => v * Math.cos(th)), out, Math.sin(th)),
                    r: di ? down.map((v) => v * di) : p.r, u: dj ? down.map((v) => v * dj) : p.u };
            }
            at.push(f);
            const pt = (a, b) => look(add(add(f.c, f.r, a), f.u, b));
            const o = look([0, 0, 0]), n = look(f.n);
            let arrow = null;
            if (q.a) {
                const [ax, ay] = q.a;
                arrow = [[-0.32, -0.07], [0.08, -0.07], [0.08, -0.19], [0.34, 0], [0.08, 0.19], [0.08, 0.07], [-0.32, 0.07]]
                    .map(([k, l]) => pt(k * ax - l * ay, k * ay + l * ax));
            }
            return { i, front: n[2] - o[2] > 1e-6, z: look(f.c)[2], arrow,
                pts: [pt(-0.5, -0.5), pt(0.5, -0.5), pt(0.5, 0.5), pt(-0.5, 0.5)] };
        }).sort((a, b) => a.z - b.z);
    }
    function drawCube(g, cube, s) {
        const path = (pts) => "M" + pts.map(([x, y]) => `${(x * cube.u).toFixed(1)} ${(-y * cube.u).toFixed(1)}`).join("L") + "Z";
        g.replaceChildren();
        for (const f of faces(cube, s)) {
            node("path", { d: path(f.pts), fill: f.front ? cube.cells[f.i].f : "#efe9dc", stroke: "#222", "stroke-width": 1.5,
                "stroke-linejoin": "round" }, g);
            if (f.arrow && f.front) node("path", { d: path(f.arrow), fill: "#262626" }, g);
        }
    }

    /** The state of all actors at time t (0..1) of one phase that starts at `from`. */
    function during(from, phase, t) {
        const now = Object.fromEntries(Object.entries(from).map(([id, s]) => [id, { ...s }]));
        for (const m of phase) for (const id of m.a) {
            const s = from[id], n = now[id];
            if (m.about) {
                const rad = (m.deg * t * Math.PI) / 180, [cx, cy] = m.about, dx = s.x - cx, dy = s.y - cy;
                n.x = cx + dx * Math.cos(rad) - dy * Math.sin(rad);
                n.y = cy + dx * Math.sin(rad) + dy * Math.cos(rad);
                n.r = s.r + m.deg * t;
                continue;
            }
            const to = { ...(m.to || { x: s.x + m.by[0], y: s.y + m.by[1] }), ...(m.o == null ? {} : { o: m.o }) };
            for (const k in to) n[k] = k === "f" ? (t < 0.5 ? s.f : to.f) : s[k] + (to[k] - s[k]) * t;
            if (m.hop) n.y -= m.hop * 4 * t * (1 - t);
        }
        return now;
    }

    function mount(box, scene) {
        box.replaceChildren();
        const svg = node("svg", { viewBox: `0 0 ${scene.w} ${scene.h}`, class: "mk-anim__svg", role: "img" }, box);
        const parts = {};
        for (const a of scene.actors) {
            const g = node("g", {}, svg), texts = [];
            for (const s of a.s) {
                if (s.t != null) {
                    const e = node("text", { "text-anchor": "middle", "dominant-baseline": "central", "font-size": s.z }, g);
                    e.textContent = s.t;
                    texts.push([e, s]);
                } else node("path", { d: s.d, fill: s.f, stroke: "#222", "stroke-width": s.w, "stroke-linejoin": "round" }, g);
            }
            parts[a.id] = { g, texts, first: g.querySelector("path"), fill: a.s[0]?.f, cube: a.cube };
        }
        const draw = (states) => {
            for (const id in states) {
                const s = states[id], { g, texts, first, fill, cube } = parts[id];
                if (cube) drawCube(g, cube, s);
                g.setAttribute("transform", `translate(${s.x} ${s.y}) rotate(${s.r}) scale(${s.sx} ${s.sy})`);
                g.setAttribute("opacity", s.o);
                for (const [e, t] of texts) e.setAttribute("transform", `translate(${t.x} ${t.y}) rotate(${-s.r}) scale(${(t.m ? -1 : 1) * (Math.sign(s.sx) || 1)} ${Math.sign(s.sy) || 1})`);
                first?.setAttribute("fill", s.f || fill);
            }
        };
        const starts = [Object.fromEntries(scene.actors.map((a) => [a.id, a.at]))];
        for (const st of scene.steps) starts.push(st.do.reduce((s, ph) => during(s, ph, 1), starts.at(-1)));

        const say = document.createElement("div");
        say.className = "mk-anim__say";
        say.setAttribute("aria-live", "polite");
        const bar = document.createElement("div");
        bar.className = "kt-cluster mk-anim__bar";
        const button = (label, fn) => {
            const b = document.createElement("button");
            b.type = "button"; b.className = "kt-btn kt-btn--lg"; b.textContent = label; b.onclick = fn;
            bar.append(b);
            return b;
        };
        let at = 0, frame = 0;
        const last = scene.steps.length - 1;
        const halt = () => cancelAnimationFrame(frame);
        function show(i) {                                  // the caption and the finished picture of a step
            halt();
            at = i;
            say.textContent = scene.steps[i].say;
            back.disabled = at === 0;
            next.disabled = at === last;
            draw(starts[i + 1]);
        }
        function run(i) {                                   // the same, but its moves are played first
            show(i);
            const phases = scene.steps[i].do, ms = scene.steps[i].ms * FASTER || PHASE;
            if (still() || !phases.length) return;
            draw(starts[i]);
            const focused = document.activeElement === next;
            next.disabled = true;                           // until the moves are done
            let k = 0, from = starts[i], t0 = null;
            const tick = (now) => {
                t0 ??= now;
                const t = Math.min(1, (now - t0) / ms);
                draw(during(from, phases[k], ease(t)));
                if (t === 1) {
                    from = during(from, phases[k], 1); k++; t0 = null;
                    if (k === phases.length) {
                        next.disabled = at === last;
                        if (focused && !next.disabled) next.focus();       // keyboard: a disabled button loses the focus
                        return;
                    }
                }
                frame = requestAnimationFrame(tick);
            };
            frame = requestAnimationFrame(tick);
        }
        const back = button("Previous", () => show(Math.max(0, at - 1)));
        const next = button("Next", () => run(Math.min(last, at + 1)));
        box.append(say, bar);
        run(0);
        return { stop: halt };
    }
    return { mount, faces };
})();

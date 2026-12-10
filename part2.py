"""Часть 2. Свойства и связь с Риманом (неделя 13): сцены 2.1–2.6.

Черновик (480p):  manim -ql part2.py Arithmetic
"""

from manim import *

from lebesgue.common import *
from lebesgue.narration import NarratedScene


def signed_areas(ax: Axes, f, x_range=(0, 1)):
    """Площадь выше оси (f⁺, голубая) и ниже оси (f⁻, розовая)."""
    pos = ax.plot(lambda x: max(f(x), 0), x_range=list(x_range))
    neg = ax.plot(lambda x: min(f(x), 0), x_range=list(x_range))
    zero = ax.plot(lambda x: 0, x_range=list(x_range))
    a_pos = ax.get_area(pos, x_range=x_range, bounded_graph=zero, color=C_POS, opacity=0.55)
    a_neg = ax.get_area(neg, x_range=x_range, bounded_graph=zero, color=C_NEG, opacity=0.55)
    return a_pos, a_neg


class Arithmetic(NarratedScene):
    """2.1 Арифметика интегрируемых функций."""

    SCENE_ID = "2.1"

    def construct(self):
        part = ru(r"Часть 2. Свойства", font_size=64)
        with self.say("0"):
            self.play(Write(part), run_time=2)
            self.play(FadeOut(part), run_time=0.8)

        rows = VGroup(
            MathTex(r"f, g \text{ интегрируемы} \Rightarrow", font_size=42),
            MathTex(r"|f|,\quad c\,f,\quad f + g \text{ интегрируемы}", font_size=42),
        ).arrange(DOWN, buff=0.4)
        with self.say("A") as t:
            self.play(Write(rows[0]), run_time=1.2)
            self.play(Write(rows[1]), run_time=fit(t, 0.7, 1))

        f = lambda x: np.sin(2 * np.pi * x) + 0.3  # noqa: E731
        ax = make_axes(y_range=(-1, 1.5, 0.5), width=7, height=4.2, font_size=20).shift(DOWN * 0.3 + LEFT * 2.6)
        graph = ax.plot(f, color=C_FUNC, stroke_width=4)
        a_pos, a_neg = signed_areas(ax, f)
        l_pos = MathTex("f^+", color=C_POS, font_size=40).next_to(ax.c2p(0.25, 1.3), UP, buff=0.05)
        l_neg = MathTex("f^-", color=C_NEG, font_size=40).next_to(ax.c2p(0.75, -0.7), DOWN, buff=0.1)
        with self.say("B") as t:
            self.play(FadeOut(rows), run_time=0.5)
            self.play(Create(ax), Create(graph), run_time=1.5)
            self.play(FadeIn(a_pos), Write(l_pos), run_time=1)
            self.play(FadeIn(a_neg), Write(l_neg), run_time=1)
            zero_y = ax.c2p(0, 0)[1]
            self.play(Rotate(a_neg, PI, axis=RIGHT, about_point=np.array([a_neg.get_center()[0], zero_y, 0])),
                      l_neg.animate.next_to(ax.c2p(0.75, 0.75), UP, buff=0.05), run_time=fit(t, 0.7, 1))

        formulas = VGroup(
            MathTex("f", "=", "f^+", "-", "f^-", font_size=46),
            MathTex("|f|", "=", "f^+", "+", "f^-", font_size=46),
            MathTex(r"\int f", "=", r"\int f^+", "-", r"\int f^-", font_size=46),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(RIGHT * 4.0 + UP * 0.3)
        for fm in formulas:
            fm[2].set_color(C_POS)
            fm[4].set_color(C_NEG)
        with self.say("C") as t:
            self.play(Write(formulas[0]), run_time=1.2)
            self.play(Write(formulas[1]), run_time=1.2)
            self.play(Write(formulas[2]), run_time=fit(t, 0.7, 1))

        props = [r"линейность", r"аддитивность по множеству", r"монотонность", r"$\left|\int f\right| \le \int |f|$"]
        items = VGroup(*(
            VGroup(check_mark(size=0.35), ru(p, font_size=34)).arrange(RIGHT, buff=0.25) for p in props
        )).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(RIGHT * 3.3)
        with self.say("D") as t:
            self.play(FadeOut(VGroup(ax, graph, a_pos, a_neg, l_pos, l_neg)),
                      formulas.animate.scale(0.8).to_edge(LEFT, buff=0.6), run_time=0.8)
            per = max((t.get_remaining_duration() - 0.3) / 4, 0.5)
            for it in items:
                self.play(Create(it[0]), FadeIn(it[1], shift=0.2 * RIGHT), run_time=per)

        self.end_pause()


class AbsoluteContinuity(NarratedScene):
    """2.2 Абсолютная непрерывность."""

    SCENE_ID = "2.2"

    def construct(self):
        title = ru("Абсолютная непрерывность", font_size=44).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1.5)

        ax = make_axes(y_range=(0, 8, 2), width=7.5, height=5, font_size=20).shift(DOWN * 0.5 + LEFT * 2.2)
        g = lambda x: min(1 / np.sqrt(max(x, 1e-9)), 8)  # noqa: E731
        graph = ax.plot(lambda x: 1 / np.sqrt(x), x_range=[1 / 64, 1, 0.002], color=C_FUNC, stroke_width=4)
        graph.reverse_points()
        M = ValueTracker(3)
        m_line = always_redraw(lambda: VGroup(
            DashedLine(ax.c2p(0, M.get_value()), ax.c2p(1, M.get_value()), color=WHITE, stroke_width=2),
            MathTex("M = ?", font_size=32).next_to(ax.c2p(1, M.get_value()), RIGHT, buff=0.1),
        ))
        with self.say("A") as t:
            self.play(Create(ax), run_time=1)
            self.play(Create(graph), run_time=2)
            self.play(FadeIn(m_line), run_time=0.5)
            self.play(M.animate.set_value(14), run_time=fit(t, 0.8, 1.5), rate_func=rate_functions.ease_in_quad)
            self.remove(m_line)

        clipped = ax.plot(g, x_range=[0, 1, 0.002])
        area = ax.get_area(clipped, x_range=(0, 1), color=C_FUNC, opacity=0.3)
        total = MathTex(r"\int_0^1 \frac{dx}{\sqrt x} = 2", font_size=40).move_to(RIGHT * 2.3 + UP * 1.8, aligned_edge=LEFT)
        d = ValueTracker(0.25)
        seg = always_redraw(lambda: axis_segment(ax, 0, d.get_value()))
        dense = always_redraw(lambda: ax.get_area(clipped, x_range=(0, d.get_value()), color=C_FUNC, opacity=0.8))
        counter = always_redraw(lambda: VGroup(
            MathTex(r"\int_0^\delta = 2\sqrt\delta =", font_size=38),
            DecimalNumber(2 * np.sqrt(d.get_value()), num_decimal_places=2, font_size=38),
        ).arrange(RIGHT, buff=0.15).next_to(total, DOWN, buff=0.6).align_to(total, LEFT))
        dlab = always_redraw(lambda: MathTex(r"\delta = %.2f" % d.get_value(), color=C_SET, font_size=32)
                             .next_to(counter, DOWN, buff=0.3).align_to(counter, LEFT))
        with self.say("B") as t:
            self.play(FadeIn(area), Write(total), run_time=1.5)
            self.play(Create(seg), FadeIn(dense), FadeIn(counter), FadeIn(dlab), run_time=1)
            self.play(d.animate.set_value(0.01), run_time=fit(t, 0.9, 2))

        card = theorem_card(
            r"$\forall \varepsilon > 0\ \exists \delta > 0:$\\ $\mu(E) < \delta$",
            r"$\displaystyle\int_E |f| < \varepsilon$", width=5, font_size=30,
        ).move_to(RIGHT * 4.6 + DOWN * 2.1)
        with self.say("C") as t:
            self.play(FadeIn(card, shift=0.2 * UP), run_time=fit(t, 0.5, 1))

        self.end_pause()


class Chebyshev(NarratedScene):
    """2.3 Неравенство Чебышёва."""

    SCENE_ID = "2.3"

    def construct(self):
        title = ru("Неравенство Чебышёва", font_size=44).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1.5)

        f = lambda x: 2.2 * np.exp(-((x - 0.3) / 0.1) ** 2) + 1.6 * np.exp(-((x - 0.72) / 0.08) ** 2) + 0.2  # noqa: E731
        c = 1.0
        ax = make_axes(y_range=(0, 2.5, 0.5), width=6.8, height=4.4, font_size=20).shift(DOWN * 0.4 + LEFT * 3.2)
        graph = ax.plot(f, color=C_FUNC, stroke_width=4)
        line = DashedLine(ax.c2p(0, c), ax.c2p(1, c), color=WHITE, stroke_width=2)
        c_lab = MathTex("c", font_size=36).next_to(ax.c2p(1, c), RIGHT, buff=0.15)
        with self.say("A"):
            self.play(Create(ax), Create(graph), run_time=1.5)
            self.play(Create(line), Write(c_lab), run_time=1)

        pieces = level_set(f, c)
        cross = VGroup(*(Dot(ax.c2p(x, c), color=C_SET, radius=0.07) for a, b in pieces for x in (a, b)))
        segs = VGroup(*(axis_segment(ax, a, b) for a, b in pieces))
        set_lab = MathTex(r"\{f \ge c\}", color=C_SET, font_size=34).next_to(ax.x_axis, DOWN, buff=0.45)
        with self.say("B"):
            self.play(FadeIn(cross, scale=2), run_time=0.8)
            self.play(Create(segs), FadeIn(set_lab), run_time=1)

        rects = VGroup(*(block(ax, a, b, c, color=C_SET, opacity=0.45) for a, b in pieces))
        with self.say("C") as t:
            self.play(LaggedStart(*(GrowFromEdge(r, DOWN) for r in rects), lag_ratio=0.3), run_time=1.5)
            self.play(Indicate(graph, color=C_FUNC, scale_factor=1.0), run_time=fit(t, 0.6, 0.8))

        rx = RIGHT * 3.6
        l1 = MathTex(r"c \cdot \mu\{f \ge c\}", color=C_SET, font_size=40)
        le = MathTex(r"\le", font_size=40)
        l2 = MathTex(r"\int f", color=C_FUNC, font_size=40)
        row = VGroup(l1, le, l2).arrange(RIGHT, buff=0.3).move_to(rx + UP * 2.0)
        cap1 = ru("площадь прямоугольников", font_size=26, color=C_SET).next_to(l1, UP, buff=0.2)
        cap2 = ru("вся площадь", font_size=26, color=C_FUNC).next_to(l2, UP, buff=0.2)
        final = MathTex(r"\mu(\{f \ge c\} \cap E) \le \frac{1}{c} \int_E f", font_size=42).move_to(rx + UP * 0.3)
        box = SurroundingRectangle(final, color=YELLOW, buff=0.15)
        with self.say("D") as t:
            self.play(Write(l1), FadeIn(cap1), run_time=1.2)
            self.play(Write(l2), FadeIn(cap2), run_time=1)
            self.play(Write(le), run_time=0.6)
            self.play(TransformMatchingShapes(row.copy(), final), run_time=1.8)
            self.play(Create(box), run_time=fit(t, 0.6, 0.8))

        numbers = VGroup(MathTex(r"\int f = 2,\ c = 10:", font_size=38),
                         MathTex(r"\mu\{f \ge 10\} \le \frac{2}{10} = 0{,}2", font_size=38)).arrange(DOWN, buff=0.25)
        numbers.next_to(box, DOWN, buff=0.5)
        with self.say("E") as t:
            self.play(Write(numbers), run_time=fit(t, 0.8, 1.5))

        prob = MathTex(r"P(X \ge c) \le \frac{\mathbb{E} X}{c}", font_size=46)
        meas = VGroup(final, box)
        with self.say("F") as t:
            self.play(FadeOut(VGroup(ax, graph, line, c_lab, cross, segs, set_lab, rects, row, cap1, cap2, numbers)),
                      run_time=0.8)
            self.play(meas.animate.move_to(LEFT * 3.3), run_time=1)
            prob.move_to(RIGHT * 3.6)
            pbox = SurroundingRectangle(prob, color=YELLOW, buff=0.15)
            self.play(Write(prob), Create(pbox), run_time=1.5)
            arrows = VGroup(
                CurvedArrow(final.get_top() + UP * 0.2 + LEFT * 1.4, prob.get_top() + UP * 0.2 + LEFT * 0.9, angle=-PI / 4, color=C_SET),
                CurvedArrow(final.get_bottom() + DOWN * 0.2 + RIGHT * 0.9, prob.get_bottom() + DOWN * 0.2 + RIGHT * 0.3, angle=PI / 4, color=C_FUNC),
            )
            tags = VGroup(MathTex(r"\mu \to P", color=C_SET, font_size=34).next_to(arrows[0], UP, buff=0.1),
                          MathTex(r"\int \to \mathbb{E}", color=C_FUNC, font_size=34).next_to(arrows[1], DOWN, buff=0.1))
            self.play(Create(arrows), FadeIn(tags), run_time=fit(t, 0.8, 1))

        self.end_pause()


class ZeroIntegral(NarratedScene):
    """2.4 Нулевой интеграл."""

    SCENE_ID = "2.4"

    def construct(self):
        cheb = MathTex(r"\mu\{f \ge c\} \le \frac{1}{c} \int f", font_size=34).to_corner(UL, buff=0.4)
        cheb_box = SurroundingRectangle(cheb, color=YELLOW, buff=0.1)
        with self.say("0"):
            self.play(FadeIn(cheb), Create(cheb_box), run_time=1.2)

        claim = MathTex(r"f \ge 0,\ \int f = 0 \ \Rightarrow\ f = 0 \text{ п.в.}", font_size=46).move_to(UP * 2.2)
        with self.say("A") as t:
            self.play(Write(claim), run_time=fit(t, 0.7, 1.5))

        step = MathTex(r"c = \tfrac1n:\quad \mu\{f \ge \tfrac1n\} \le n \cdot 0 = 0", font_size=42).next_to(claim, DOWN, buff=0.5)
        lines = VGroup()
        for i in range(3):
            nl = NumberLine(x_range=[0, 1, 0.25], length=4.5, include_numbers=False, color=GREY_B)
            lab = MathTex(r"\{f \ge \tfrac1%d\}" % (i + 1), color=C_SET, font_size=30).next_to(nl, LEFT, buff=0.3)
            zero_lab = ru("мера 0", font_size=26, color=C_SET).next_to(nl, RIGHT, buff=0.3)
            dots = VGroup(*(Dot(nl.n2p(x), radius=0.04, color=C_SET) for x in np.random.default_rng(i).random(3)))
            lines.add(VGroup(lab, nl, dots, zero_lab))
        lines.arrange(DOWN, buff=0.35).next_to(step, DOWN, buff=0.5)
        with self.say("B") as t:
            self.play(Write(step), run_time=1.5)
            self.play(LaggedStart(*(FadeIn(l, shift=0.1 * UP) for l in lines), lag_ratio=0.3), run_time=fit(t, 0.8, 1))

        union = MathTex(r"\{f > 0\} = \bigcup_{n} \{f \ge \tfrac1n\}", font_size=44).move_to(DOWN * 0.3)
        union_cap = ru("счётное объединение множеств меры 0 имеет меру 0", font_size=32, color=C_SET).next_to(union, DOWN, buff=0.4)
        with self.say("C") as t:
            self.play(FadeOut(lines), step.animate.scale(0.8).next_to(claim, DOWN, buff=0.3), run_time=0.6)
            self.play(Write(union), run_time=1.5)
            self.play(FadeIn(union_cap), run_time=fit(t, 0.6, 0.8))

        ax = make_axes(x_range=(-1, 1, 0.5), y_range=(-1, 1, 0.5), width=6, height=3.6, font_size=18).shift(DOWN * 1.0)
        line = ax.plot(lambda x: x, x_range=[-1, 1], color=C_FUNC, stroke_width=4)
        tri_pos = Polygon(ax.c2p(0, 0), ax.c2p(1, 0), ax.c2p(1, 1), color=C_POS, fill_color=C_POS, fill_opacity=0.55, stroke_width=0)
        tri_neg = Polygon(ax.c2p(0, 0), ax.c2p(-1, 0), ax.c2p(-1, -1), color=C_NEG, fill_color=C_NEG, fill_opacity=0.55, stroke_width=0)
        p_lab = MathTex(r"+\tfrac12", color=C_POS, font_size=34).move_to(ax.c2p(0.7, 0.3))
        n_lab = MathTex(r"-\tfrac12", color=C_NEG, font_size=34).move_to(ax.c2p(-0.7, -0.3))
        zero = MathTex(r"\int_{-1}^{1} x\,dx = 0", font_size=40).next_to(ax, RIGHT, buff=0.3)
        nonzero = MathTex(r"f \ne 0", color=RED, font_size=44).next_to(ax.c2p(-0.5, 1), UP, buff=0.1)
        with self.say("D") as t:
            self.play(FadeOut(VGroup(union, union_cap, step)), run_time=0.6)
            self.play(Create(ax), Create(line), run_time=1.2)
            self.play(FadeIn(tri_pos), FadeIn(tri_neg), Write(p_lab), Write(n_lab), run_time=1.2)
            self.play(TransformFromCopy(VGroup(p_lab, n_lab), zero), run_time=1.5)
            self.play(Write(nonzero), run_time=fit(t, 0.7, 0.8))

        self.end_pause()


class IntegralProperty(NarratedScene):
    """2.5 Интегральное свойство."""

    SCENE_ID = "2.5"

    def construct(self):
        with self.say("0"):
            self.wait(0.5)

        claim = MathTex(r"\int_E f = \int_E g \ \ \forall E \iff f = g \text{ п.в.}", font_size=42).to_edge(UP, buff=0.4).shift(LEFT * 2)
        passport = RoundedRectangle(corner_radius=0.15, width=3.6, height=3.2, color=GREY_B).to_edge(RIGHT, buff=0.5).shift(DOWN * 0.2)
        photo_ax = Axes(x_range=[0, 1, 1], y_range=[0, 2, 2], x_length=1.4, y_length=1.0, tips=False,
                        axis_config={"color": GREY_B, "stroke_width": 1.5, "include_ticks": False})
        photo = VGroup(photo_ax, photo_ax.plot(DEMO_F, color=C_FUNC, stroke_width=3))
        frame_ph = SurroundingRectangle(photo, color=GREY_B, buff=0.1)
        ph = VGroup(frame_ph, photo).move_to(passport.get_corner(UL) + RIGHT * 1.0 + DOWN * 0.85)
        head = ru("паспорт $f$", font_size=28).next_to(ph, RIGHT, buff=0.25).align_to(ph, UP)
        lines = VGroup(*(MathTex(s, font_size=30) for s in (r"\int_{E_1} f = \dots", r"\int_{E_2} f = \dots", r"\dots")))
        lines.arrange(DOWN, buff=0.15, aligned_edge=LEFT).next_to(ph, DOWN, buff=0.25).align_to(ph, LEFT)
        with self.say("A") as t:
            self.play(Write(claim), run_time=2)
            self.play(Create(passport), FadeIn(ph), FadeIn(head), run_time=1.2)
            self.play(LaggedStart(*(FadeIn(l, shift=0.1 * RIGHT) for l in lines), lag_ratio=0.4), run_time=fit(t, 0.7, 1))

        ax = make_axes(y_range=(0, 2, 0.5), width=7, height=4, font_size=20).shift(DOWN * 0.8 + LEFT * 2.3)
        f = lambda x: 1 + 0.4 * np.sin(2 * np.pi * x)  # noqa: E731
        g = lambda x: 1 + 0.4 * np.cos(2 * np.pi * x)  # noqa: E731
        gf = ax.plot(f, color=C_FUNC, stroke_width=4)
        gg = ax.plot(g, color=C_LOWER, stroke_width=4)
        labs = VGroup(MathTex("f", color=C_FUNC, font_size=36).next_to(ax.c2p(0.25, 1.4), UP, buff=0.1),
                      MathTex("g", color=C_LOWER, font_size=36).next_to(ax.c2p(0.0, 1.4), UR, buff=0.1))
        seg_gt = axis_segment(ax, 1 / 8, 5 / 8)
        lab_gt = MathTex(r"\{f > g\}", color=C_SET, font_size=32).next_to(ax.c2p(3 / 8, 0), DOWN, buff=0.45)
        with self.say("B"):
            self.play(FadeOut(VGroup(passport, ph, head, lines)), claim.animate.scale(0.8).to_corner(UL, buff=0.3), run_time=0.6)
            self.play(Create(ax), Create(gf), Create(gg), FadeIn(labs), run_time=1.5)
            self.play(Create(seg_gt), FadeIn(lab_gt), run_time=0.8)

        gold = ax.get_area(gf, x_range=(1 / 8, 5 / 8), bounded_graph=gg, color=C_DIST, opacity=0.6)
        pos = MathTex(r"\int_{\{f>g\}} (f - g) > 0\ ?", font_size=34).move_to(RIGHT * 3.8 + UP * 1.3)
        cond = MathTex(r"\text{по условию} = 0", font_size=34).next_to(pos, DOWN, buff=0.3)
        verdict = MathTex(r"\mu\{f > g\} = 0", color=C_SET, font_size=38).next_to(cond, DOWN, buff=0.5)
        with self.say("C") as t:
            self.play(FadeIn(gold), Write(pos), run_time=1.5)
            self.play(Write(cond), run_time=1)
            x = cross_mark(size=0.5).next_to(pos, RIGHT, buff=0.1)
            self.play(Create(x), run_time=0.5)
            self.play(Write(verdict), run_time=fit(t, 0.7, 0.8))

        seg_lt = VGroup(axis_segment(ax, 0, 1 / 8), axis_segment(ax, 5 / 8, 1))
        gold2 = VGroup(ax.get_area(gg, x_range=(0, 1 / 8), bounded_graph=gf, color=C_DIST, opacity=0.6),
                       ax.get_area(gg, x_range=(5 / 8, 1), bounded_graph=gf, color=C_DIST, opacity=0.6))
        verdict2 = MathTex(r"\mu\{f < g\} = 0", color=C_SET, font_size=38).next_to(verdict, DOWN, buff=0.3)
        with self.say("D") as t:
            self.play(Create(seg_lt), FadeIn(gold2), run_time=1)
            self.play(Write(verdict2), run_time=1)
            self.play(FadeOut(VGroup(gold, gold2, seg_gt, seg_lt, lab_gt)), Transform(gg, gf.copy().set_color(C_LOWER)),
                      run_time=fit(t, 0.8, 1))

        ax2 = make_axes(x_range=(-1, 1, 0.5), y_range=(-1, 1, 0.5), width=6, height=3.6, font_size=18).shift(DOWN * 0.8)
        l1 = ax2.plot(lambda x: x, x_range=[-1, 1], color=C_FUNC, stroke_width=4)
        l0 = ax2.plot(lambda x: 0, x_range=[-1, 1], color=C_LOWER, stroke_width=6)
        cap = MathTex(r"\int_{-1}^1 x = \int_{-1}^1 0 = 0,\ \text{но } x \ne 0", font_size=38).next_to(ax2, UP, buff=0.3)
        with self.say("E") as t:
            self.play(FadeOut(VGroup(ax, gf, gg, labs, pos, cond, verdict, verdict2, x)), run_time=0.6)
            self.play(Create(ax2), Create(l1), Create(l0), run_time=1.2)
            self.play(Write(cap), run_time=fit(t, 0.7, 1))

        self.end_pause()


class RiemannLebesgue(NarratedScene, MovingCameraScene):
    """2.6 Риман и Лебег."""

    SCENE_ID = "2.6"

    def construct(self):
        title = ru(r"Риман $\Rightarrow$ Лебег", font_size=48).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1.5)

        card = theorem_card(
            r"$f$ интегрируема\\ по Риману на $[a, b]$",
            r"$f$ интегрируема по Лебегу,\\ $(L)\displaystyle\int f = (R)\int f$",
            width=11, font_size=36,
        )
        with self.say("A") as t:
            self.play(FadeIn(card, shift=0.2 * UP), run_time=fit(t, 0.4, 1.5))

        f = lambda x: 0.8 + 0.4 * np.sin(3 * x) + 0.3 * np.cos(7 * x)  # noqa: E731
        ax = make_axes(y_range=(0, 1.6, 0.5), width=7, height=4.6, font_size=20).shift(DOWN * 0.6 + LEFT * 2.9)
        graph = ax.plot(f, color=C_FUNC, stroke_width=4)
        n = ValueTracker(1)
        k = lambda: int(round(n.get_value()))  # noqa: E731

        def pieces(mode, m=None):
            m = k() if m is None else m
            edges = np.linspace(0, 1, 2 ** m + 1)
            out = []
            for a, b in zip(edges[:-1], edges[1:]):
                vals = [f(x) for x in np.linspace(a, b, 50)]
                out.append((a, b, min(vals) if mode == "inf" else max(vals)))
            return out

        low = always_redraw(lambda: step_blocks(ax, pieces("inf"), color=C_LOWER, opacity=0.35, stroke_width=2 if k() < 5 else 0))
        up = always_redraw(lambda: step_graph(ax, pieces("sup"), color=C_UPPER, stroke_width=4))
        names = VGroup(
            MathTex(r"\varphi_n = \inf\text{-ступенька}", color=C_LOWER, font_size=32),
            MathTex(r"\psi_n = \sup\text{-ступенька}", color=C_UPPER, font_size=32),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(RIGHT * 1.3 + UP * 2.2, aligned_edge=LEFT)
        with self.say("B") as t:
            self.play(FadeOut(card), run_time=0.5)
            self.play(Create(ax), Create(graph), run_time=1.5)
            self.play(FadeIn(low), Create(up), run_time=1.2)
            self.play(Write(names), run_time=fit(t, 0.7, 1))

        def L(m=None):
            return step_area(pieces("inf", m))

        def U(m=None):
            return step_area(pieces("sup", m))

        counters = always_redraw(lambda: VGroup(
            VGroup(MathTex(r"\int \varphi_n = L(f, T_n) =", color=C_LOWER, font_size=30),
                   DecimalNumber(L(), num_decimal_places=4, font_size=32)).arrange(RIGHT, buff=0.12),
            VGroup(MathTex(r"\int \psi_n = U(f, T_n) =", color=C_UPPER, font_size=30),
                   DecimalNumber(U(), num_decimal_places=4, font_size=32)).arrange(RIGHT, buff=0.12),
            MathTex(r"n = %d,\ 2^n = %d \text{ частей}" % (k(), 2 ** k()), font_size=30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).next_to(names, DOWN, buff=0.5).align_to(names, LEFT))
        with self.say("C") as t:
            self.play(FadeIn(counters), run_time=fit(t, 0.5, 0.8))

        with self.say("D") as t:
            per = max((t.get_remaining_duration() - 0.2) / 4, 0.6)
            for m in range(2, 6):
                self.play(n.animate.set_value(m), run_time=per * 0.5)
                self.wait(per * 0.5)

        xs = np.linspace(0, 1, 20001)
        R = float(np.trapezoid([f(x) for x in xs], xs))
        limit = MathTex(r"\to (R)\int f = %s" % f"{R:.4f}".replace(".", "{,}"), font_size=34).next_to(counters, DOWN, buff=0.35).align_to(counters, LEFT)
        with self.say("E") as t:
            self.play(Write(limit), run_time=fit(t, 0.6, 1))

        gold = always_redraw(lambda: gold_between(ax, pieces("inf"), pieces("sup"), opacity=0.7))
        mono = MathTex(r"\varphi_n \uparrow \varphi,\quad \psi_n \downarrow \psi", font_size=36).next_to(limit, DOWN, buff=0.4).align_to(limit, LEFT)
        diff = always_redraw(lambda: VGroup(
            MathTex(r"\int (\psi_n - \varphi_n) =", font_size=32),
            DecimalNumber(U() - L(), num_decimal_places=4, font_size=32),
        ).arrange(RIGHT, buff=0.12).next_to(mono, DOWN, buff=0.3).align_to(mono, LEFT))
        concl = MathTex(r"\psi - \varphi \ge 0,\ \int = 0 \Rightarrow \varphi = \psi \text{ п.в.}", font_size=34)
        concl.to_edge(UP, buff=0.35)
        with self.say("F") as t:
            self.play(Write(mono), run_time=1.2)
            self.play(FadeIn(gold), FadeIn(diff), run_time=1)
            self.play(n.animate.set_value(7), run_time=2)
            self.play(FadeOut(title), Write(concl), run_time=fit(t, 0.7, 1))

        frame = self.camera.frame
        bad_x = [0.18, 0.43, 0.71, 0.9]
        bad = VGroup(*(Dot(ax.c2p(x, 0), color=C_SET, radius=0.05) for x in bad_x))
        bad_lab = ru("мера 0", font_size=20, color=C_SET).next_to(ax.c2p(0.55, 0), DOWN, buff=0.35)
        completeness = theorem_card(
            r"полнота меры Лебега:", r"подмножество множества\\ меры 0 измеримо", width=6, font_size=26,
        )
        with self.say("G") as t:
            self.play(FadeOut(gold), FadeOut(diff), run_time=0.4)
            self.play(frame.animate.scale(0.6).move_to(ax.c2p(0.5, 0.6)), run_time=1.5)
            self.play(FadeIn(bad, scale=2), FadeIn(bad_lab), run_time=1)
            completeness[0].set_fill(BLACK, 0.85)
            completeness.scale(0.7).move_to(ax.c2p(0.5, 0.35))
            self.play(FadeIn(completeness), run_time=1)
            self.wait(max(t.get_remaining_duration() - 1.5, 0.3))
            self.play(frame.animate.scale(1 / 0.6).move_to(ORIGIN), run_time=1.2)

        left_ax = make_axes(y_range=(0, 1.2, 1), width=5.4, height=3, font_size=18).move_to(LEFT * 3.5 + DOWN * 0.3)
        right_ax = make_axes(y_range=(0, 1.2, 1), width=5.4, height=3, font_size=18).move_to(RIGHT * 3.5 + DOWN * 0.3)
        dl = VGroup(left_ax, dirichlet_picture(left_ax, q_max=25, dot_radius=0.014))
        dr = VGroup(right_ax, dirichlet_picture(right_ax, q_max=25, dot_radius=0.014))
        cap_l = VGroup(ru("Риман: нет", font_size=36), cross_mark(size=0.4)).arrange(RIGHT, buff=0.25).next_to(left_ax, UP, buff=0.4)
        cap_r = VGroup(ru(r"Лебег: $\int = 0$", font_size=36), check_mark(size=0.45)).arrange(RIGHT, buff=0.25).next_to(right_ax, UP, buff=0.4)
        divider = DashedLine(UP * 3, DOWN * 3.5, color=GREY_B)
        with self.say("H") as t:
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)
            self.play(FadeIn(title), run_time=0.4)
            self.play(Create(divider), FadeIn(dl), FadeIn(dr), run_time=1.2)
            self.play(FadeIn(cap_l), FadeIn(cap_r), run_time=fit(t, 0.6, 1))

        self.end_pause()

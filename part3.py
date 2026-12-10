"""Часть 3. Предельный переход под интегралом (неделя 14): сцены 3.1–3.8.

Черновик (480p):  manim -ql part3.py MainQuestion
"""

from manim import *

from lebesgue.common import *
from lebesgue.narration import NarratedScene

LIMIT_Q = r"\lim_{n\to\infty} \int f_n \overset{?}{=} \int \lim_{n\to\infty} f_n"


class MainQuestion(NarratedScene, MovingCameraScene):
    """3.1 Главный вопрос."""

    SCENE_ID = "3.1"

    def construct(self):
        part = ru("Часть 3. Предел под интегралом", font_size=58)
        q = MathTex(LIMIT_Q, font_size=56)
        with self.say("0") as t:
            self.play(Write(part), run_time=2)
            self.play(FadeOut(part), run_time=0.6)
            self.play(Write(q), run_time=fit(t, 0.8, 1.5))

        frame = self.camera.frame
        ax = make_axes(y_range=(0, 5, 1), width=10, height=5, font_size=20).shift(DOWN * 0.8)
        yu = ax.y_length / 5
        base_y = ax.c2p(0, 0)[1]
        n = ValueTracker(1)
        tw = always_redraw(lambda: tower(ax, n.get_value(), stroke_width=2))
        counter = MathTex(r"\int T_n = 1{,}000", font_size=40)
        n_lab = MathTex("n = 1", font_size=40)

        def follow(fr):
            top = base_y + n.get_value() * yu
            h = max(8.0, (top - base_y) + 2.5 + 1.0)
            fr.set_height(h)
            fr.move_to(np.array([0, base_y - 1.0 + h / 2 - 0.3, 0]))

        with self.say("A") as t:
            self.play(q.animate.scale(0.6).to_edge(UP, buff=0.2), run_time=0.8)
            self.play(Create(ax), FadeIn(tw), run_time=1)
            counter.to_corner(UR, buff=0.4)
            n_lab.next_to(counter, DOWN, buff=0.3)
            self.play(FadeIn(counter), FadeIn(n_lab), FadeOut(q), run_time=0.6)
            h0 = counter.height
            hn = n_lab.height
            counter.add_updater(lambda m: m.set_height(h0 * frame.height / 8).move_to(
                frame.get_corner(UR) + np.array([-1.7, -0.6, 0]) * frame.height / 8))
            n_lab.add_updater(lambda m: m.become(MathTex(f"n = {int(n.get_value())}", font_size=40))
                              .set_height(hn * frame.height / 8).move_to(
                frame.get_corner(UR) + np.array([-1.7, -1.4, 0]) * frame.height / 8))
            self.add(frame)
            frame.add_updater(follow)
            self.play(n.animate.set_value(50), run_time=max(min(8, t.get_remaining_duration() - 0.3), 3),
                      rate_func=rate_functions.ease_in_quad)

        frame.remove_updater(follow)
        zero_dot = Dot(ax.c2p(0, 0), color=C_SET, radius=0.04)
        zero_lab = ru("мера 0", font_size=12, color=C_SET).next_to(zero_dot, DOWN, buff=0.12).shift(RIGHT * 0.25)
        limit_note = MathTex(r"\text{а предел даёт } 0", font_size=40, color=C_SET)
        with self.say("B") as t:
            self.play(frame.animate.set_height(8).move_to(ORIGIN), run_time=1.5)
            counter.clear_updaters()
            n_lab.clear_updaters()
            self.play(frame.animate.scale(0.2).move_to(ax.c2p(0, 0) + UP * 0.35 + RIGHT * 0.45), run_time=1.5)
            self.play(n.animate.set_value(400), run_time=1.5)
            tw.clear_updaters()
            self.play(FadeOut(tw), FadeIn(zero_dot, scale=2), FadeIn(zero_lab), run_time=1.2)
            self.play(frame.animate.set_height(8).move_to(ORIGIN), run_time=1.2)
            limit_note.next_to(counter, DOWN, buff=0.3).align_to(counter, RIGHT)
            self.play(FadeOut(n_lab), Write(limit_note), run_time=fit(t, 0.7, 0.8))

        self.end_pause()


class MeanConvergence(NarratedScene):
    """3.2 Сходимость в среднем."""

    SCENE_ID = "3.2"

    def construct(self):
        title = ru("Сходимость в среднем", font_size=44).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1.2)

        ax = make_axes(y_range=(0, 2, 0.5), width=7, height=4, font_size=20).shift(DOWN * 0.6 + LEFT * 2.6)
        f = lambda x: 1 + 0.4 * np.sin(2 * np.pi * x)  # noqa: E731
        fn = lambda x: 1.1 + 0.4 * np.sin(2 * np.pi * x + 0.6) - 0.15 * x  # noqa: E731
        gf = ax.plot(f, color=C_FUNC, stroke_width=4)
        gn = ax.plot(fn, color=C_SIMPLE, stroke_width=4)
        gold = ax.get_area(gf, x_range=(0, 1), bounded_graph=gn, color=C_DIST, opacity=0.55)
        labs = VGroup(MathTex("f", color=C_FUNC, font_size=36).next_to(ax.c2p(1, f(1)), RIGHT, buff=0.1),
                      MathTex("f_n", color=C_SIMPLE, font_size=36).next_to(ax.c2p(1, fn(1)), RIGHT, buff=0.1))
        rho = MathTex(r"\rho(f_n, f) = \int |f_n - f|", font_size=38).to_edge(RIGHT, buff=0.4).shift(UP * 1.6)
        with self.say("A") as t:
            self.play(Create(ax), Create(gf), Create(gn), FadeIn(labs), run_time=1.5)
            self.play(FadeIn(gold), Write(rho), run_time=fit(t, 0.8, 1))

        ineq = MathTex(r"\left|\int f_n - \int f\right| \le \int |f_n - f| \to 0", font_size=32).next_to(rho, DOWN, buff=0.6).to_edge(RIGHT, buff=0.3)
        with self.say("B") as t:
            self.play(Write(ineq), run_time=fit(t, 0.6, 1.5))

        card = theorem_card(
            r"$f_n$ интегрируемы,\\ фундаментальны в среднем,\\ $f_n \to f$ п.в.",
            r"$f$ интегрируема,\\ $f_n \to f$ в среднем", title="Теорема 1", width=11, font_size=34,
        ).move_to(UP * 0.2)
        small = ru("полнота", font_size=26, color=GREY_B).next_to(card, DOWN, buff=0.2)
        with self.say("C") as t:
            self.play(FadeOut(VGroup(ax, gf, gn, gold, labs, rho, ineq)), run_time=0.6)
            self.play(FadeIn(card, shift=0.2 * UP), run_time=1.2)
            self.play(FadeIn(small), run_time=fit(t, 0.5, 0.6))

        g = lambda x: 0.6 + 0.5 * np.sin(2 * np.pi * x) ** 2 + 0.3 * x  # noqa: E731
        ax2 = make_axes(y_range=(0, 1.5, 0.5), width=7, height=4, font_size=20).shift(DOWN * 0.6 + LEFT * 2.6)
        gg = ax2.plot(g, color=C_FUNC, stroke_width=4)
        n = ValueTracker(1)
        k = lambda: int(round(n.get_value()))  # noqa: E731

        def floor_fn(x):
            return np.floor(g(x) * 2 ** k()) / 2 ** k()

        steps = always_redraw(lambda: dyadic_steps(ax2, g, k(), stroke_width=0, opacity=0.5))
        gap = always_redraw(lambda: ax2.get_area(gg, x_range=(0, 1), bounded_graph=ax2.plot(floor_fn, x_range=[0, 1, 0.002], use_smoothing=False),
                                                 color=C_DIST, opacity=0.7))
        dens = MathTex(r"\rho(f, \varphi) < \varepsilon", font_size=42).move_to(RIGHT * 4 + UP * 0.5)
        with self.say("D") as t:
            self.play(FadeOut(card), FadeOut(small), run_time=0.6)
            self.play(Create(ax2), Create(gg), FadeIn(steps), FadeIn(gap), run_time=1.2)
            self.play(Write(dens), run_time=0.8)
            self.play(n.animate.set_value(6), run_time=fit(t, 0.9, 2), rate_func=linear)

        self.end_pause()


class Dominated(NarratedScene):
    """3.3 Теорема Лебега о мажорируемой сходимости."""

    SCENE_ID = "3.3"

    def construct(self):
        title = ru("Теорема Лебега", font_size=44).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1.2)

        ax = make_axes(y_range=(0, 2.5, 0.5), width=7, height=4.2, font_size=20).shift(DOWN * 0.5 + LEFT * 2.6)
        F = lambda x: 2 - x  # noqa: E731
        gF = ax.plot(F, color=C_MAJORANT, stroke_width=5)
        F_lab = MathTex("F", color=C_MAJORANT, font_size=38).next_to(ax.c2p(0, 2), RIGHT, buff=0.15).shift(UP * 0.2)
        phase = ValueTracker(0)
        fns = always_redraw(lambda: VGroup(*(
            ax.plot(lambda x, j=j: (0.45 + 0.35 * np.sin(2 * np.pi * (x * (j + 1)) + phase.get_value() * (j + 1) + j)) * F(x),
                    color=C_FUNC, stroke_width=2.5)
            for j in range(3)
        )))
        dom = MathTex(r"|f_n| \le F,\quad F \text{ интегрируема}", font_size=36).move_to(RIGHT * 3.9 + UP * 1.6)
        with self.say("A") as t:
            self.play(Create(ax), Create(gF), FadeIn(F_lab), run_time=1.2)
            self.play(FadeIn(fns), Write(dom), run_time=1.2)
            self.play(phase.animate.set_value(3), run_time=fit(t, 0.95, 1), rate_func=linear)

        card = theorem_card(
            r"$f_n \to f$ п.в.,\\ $|f_n| \le F \in L$",
            r"$f \in L$, $f_n \to f$ в среднем,\\ $\int f_n \to \int f$", width=5.8, font_size=28,
        ).move_to(RIGHT * 4.0 + DOWN * 0.6)
        with self.say("B") as t:
            self.play(FadeIn(card, shift=0.2 * UP), run_time=fit(t, 0.5, 1))

        hT = ValueTracker(0.2)
        nT = 8
        clipped = always_redraw(lambda: ax.get_area(
            ax.plot(lambda x: min(hT.get_value(), F(x)) if x <= 1 / nT else 0, x_range=[0, 1 / nT + 0.002, 0.001], use_smoothing=False),
            x_range=(0, 1 / nT), color=C_BAD, opacity=0.7))
        hatch = ax.get_area(gF, x_range=(0, 1 / nT), color=C_MAJORANT, opacity=0.25)
        note = ru("мала по абсолютной непрерывности", font_size=28, color=C_MAJORANT).next_to(ax.c2p(1 / nT, 2.1), RIGHT, buff=0.2)
        with self.say("C") as t:
            self.play(FadeOut(fns), run_time=0.4)
            self.add(clipped)
            self.play(hT.animate.set_value(8), run_time=2)
            self.play(Indicate(clipped, color=C_BAD), FadeIn(hatch), run_time=1)
            self.play(Write(note), run_time=fit(t, 0.7, 0.8))

        # --- [D] полоски под потолком F = 1 ------------------------------------------------
        ax2 = make_axes(y_range=(0, 1.5, 0.5), width=7, height=4.2, font_size=20).shift(DOWN * 0.5 + LEFT * 2.6)
        ceiling = ax2.plot(lambda x: 1, color=C_MAJORANT, stroke_width=5)
        ceil_lab = MathTex("F = 1", color=C_MAJORANT, font_size=34).next_to(ax2.c2p(1, 1), UP, buff=0.1)
        n = ValueTracker(1)
        sn = always_redraw(lambda: strip(ax2, n.get_value()))
        cnt = always_redraw(lambda: VGroup(MathTex(r"\int S_n = \tfrac1n =", font_size=36),
                                           DecimalNumber(1 / n.get_value(), num_decimal_places=3, font_size=36))
                            .arrange(RIGHT, buff=0.15).move_to(RIGHT * 3.8 + UP * 2.2))
        ok = check_mark(size=0.5).next_to(cnt, RIGHT, buff=0.3)
        with self.say("D") as t:
            self.play(FadeOut(VGroup(ax, gF, F_lab, clipped, hatch, note, dom)), card.animate.scale(0.75).to_corner(DR, buff=0.2),
                      run_time=0.8)
            self.play(Create(ax2), Create(ceiling), FadeIn(ceil_lab), FadeIn(sn), FadeIn(cnt), run_time=1.2)
            self.play(n.animate.set_value(30), run_time=fit(t, 0.8, 2), rate_func=linear)
            self.play(Create(ok), run_time=0.5)

        # --- [E] верхняя огибающая башен ---------------------------------------------------
        ax3 = make_axes(y_range=(0, 8, 1), width=8.4, height=5, font_size=20).shift(DOWN * 0.5 + LEFT * 2.4)
        towers = VGroup(*(tower(ax3, m, opacity=0.18, stroke_width=1.5) for m in range(1, 9)))
        env_pts = []
        for m in range(8, 0, -1):
            a, b = 1 / (m + 1), 1 / m
            env_pts += [ax3.c2p(a, m), ax3.c2p(b, m)]
        env_pts = [ax3.c2p(0, 8)] + env_pts + [ax3.c2p(1, 0)]
        envelope = VMobject(color=C_UPPER, stroke_width=5).set_points_as_corners(env_pts)
        sup_lab = MathTex(r"\sup_n T_n", color=C_UPPER, font_size=40).next_to(ax3.c2p(0.5, 1), UP, buff=0.3)
        with self.say("E") as t:
            self.play(FadeOut(VGroup(ax2, ceiling, ceil_lab, sn, cnt, ok)), run_time=0.6)
            self.play(Create(ax3), LaggedStart(*(FadeIn(tw) for tw in towers), lag_ratio=0.1), run_time=1.5)
            self.play(Create(envelope), run_time=2)
            self.play(Write(sup_lab), run_time=fit(t, 0.6, 0.8))

        steps = VGroup(*(block(ax3, 1 / (m + 1), 1 / m, m, color=C_UPPER, opacity=0.6) for m in range(1, 9)))
        terms = MathTex(*[r"\tfrac1{%d}" % (m + 1) + ("+" if m < 8 else r"+\dots") for m in range(1, 9)], font_size=36)
        terms.to_corner(UR, buff=0.35).shift(DOWN * 0.7)
        series = MathTex(r"\sum_{n\ge1} \frac{1}{n+1}", font_size=40).next_to(terms, DOWN, buff=0.4).align_to(terms, RIGHT)
        N = ValueTracker(8)
        partial = always_redraw(lambda: VGroup(
            MathTex(r"S_{%d} =" % int(N.get_value()), font_size=34),
            DecimalNumber(sum(1 / (j + 1) for j in range(1, int(N.get_value()) + 1)), num_decimal_places=2, font_size=34),
        ).arrange(RIGHT, buff=0.12).next_to(series, DOWN, buff=0.4).align_to(series, RIGHT))
        harmonic = ru("гармонический ряд расходится", font_size=28, color=C_BAD).next_to(partial, DOWN, buff=0.3).align_to(partial, RIGHT)
        with self.say("F") as t:
            self.play(FadeOut(sup_lab), FadeIn(steps), run_time=0.6)
            self.play(LaggedStart(*(TransformFromCopy(s, tm) for s, tm in zip(steps, terms)), lag_ratio=0.2), run_time=2.5)
            self.play(Write(series), FadeIn(partial), run_time=1)
            self.play(N.animate.set_value(999), run_time=fit(t, 0.75, 2), rate_func=rate_functions.ease_in_quad)
            self.play(FadeIn(harmonic), run_time=0.6)

        verdict = MathTex(r"\int \sup_n T_n = \infty", font_size=34, color=C_BAD).next_to(harmonic, DOWN, buff=0.35).align_to(harmonic, RIGHT)
        verdict2 = ru("мажоранты нет", font_size=30, color=C_BAD).next_to(verdict, DOWN, buff=0.2).align_to(verdict, RIGHT)
        with self.say("G") as t:
            self.play(envelope.animate.set_color(C_BAD), steps.animate.set_color(C_BAD), run_time=1)
            self.play(Write(verdict), FadeIn(verdict2), run_time=1.2)
            x = cross_mark(size=0.9).move_to(card)
            self.play(Create(x), run_time=fit(t, 0.5, 0.6))

        self.end_pause()


class Corollaries(NarratedScene):
    """3.4 Следствия теоремы Лебега."""

    SCENE_ID = "3.4"

    def construct(self):
        title = ru("Следствия", font_size=44).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1.2)

        row1 = MathTex(r"f \text{ измерима},\ |f| \le F \text{ п.в.},\ F \in L \ \Rightarrow\ f \in L", font_size=40).move_to(UP * 1.8)
        with self.say("A") as t:
            self.play(Write(row1), run_time=fit(t, 0.7, 1.5))

        row2 = MathTex(r"f \in L \iff |f| \in L", font_size=44).next_to(row1, DOWN, buff=0.5)
        ax = make_axes(x_range=(1, 13, 2), y_range=(-0.3, 1, 0.5), width=7.6, height=2.6, font_size=18).shift(DOWN * 1.8 + LEFT * 2.6)
        g = ax.plot(lambda x: np.sin(x) / x, x_range=[1, 13, 0.02], color=C_FUNC, stroke_width=3)
        lab = MathTex(r"\frac{\sin x}{x}", color=C_FUNC, font_size=36).next_to(ax, UP, buff=0.05).align_to(ax, LEFT).shift(RIGHT * 0.6)
        notes = VGroup(
            ru("Риман (несобств.): сходится условно", font_size=26),
            ru(r"Лебег на $[1, \infty)$: не интегрируема", font_size=26, color=C_BAD),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).next_to(ax, RIGHT, buff=0.3)
        notes.scale_to_fit_width(min(notes.width, 4.6))
        notes.next_to(ax, RIGHT, buff=0.2)
        with self.say("B") as t:
            self.play(Write(row2), run_time=1.5)
            self.play(Create(ax), Create(g), FadeIn(lab), run_time=1.5)
            self.play(FadeIn(notes[0]), run_time=1)
            self.play(FadeIn(notes[1]), run_time=fit(t, 0.6, 0.8))

        self.end_pause()


class Levi(NarratedScene):
    """3.5 Теорема Леви."""

    SCENE_ID = "3.5"

    def construct(self):
        title = ru("Теорема Леви", font_size=44).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1.2)

        card = theorem_card(
            r"$f_n$ интегрируемы,\\ $f_1 \le f_2 \le \dots$,\\ $f_n \to f$ п.в.",
            r"$\displaystyle\lim \int f_n = \int f$;\\ если предел конечен, $f$ интегрируема\\ и $f_n \to f$ в среднем",
            width=12, font_size=32,
        )
        with self.say("A") as t:
            self.play(FadeIn(card, shift=0.2 * UP), run_time=fit(t, 0.3, 1.5))

        ax = make_axes(y_range=(0, 2, 0.5), width=7, height=4.2, font_size=20).shift(DOWN * 0.5)
        fs = [lambda x, j=j: (0.4 + 0.25 * j) * (1 + 0.3 * np.sin(2 * np.pi * x + j * 0.4)) for j in range(5)]
        graphs = VGroup(*(ax.plot(fj, color=C_FUNC, stroke_width=3) for fj in fs))
        zero = ax.plot(lambda x: 0)
        waters = VGroup(*(ax.get_area(graphs[j], x_range=(0, 1), bounded_graph=(graphs[j - 1] if j else zero),
                                      color=C_FUNC, opacity=0.2 + 0.08 * j) for j in range(5)))
        cap = ru("площадь только прибывает", font_size=32, color=C_FUNC).next_to(ax, UP, buff=0.2)
        with self.say("B") as t:
            self.play(FadeOut(card), run_time=0.5)
            self.play(Create(ax), run_time=0.6)
            per = max((t.get_remaining_duration() - 1) / 5, 0.4)
            for gph, w in zip(graphs, waters):
                self.play(Create(gph), GrowFromEdge(w, DOWN), run_time=per)
            self.play(FadeIn(cap), run_time=0.6)

        ax2 = make_axes(y_range=(0, 10, 2), width=7, height=4.6, font_size=20).shift(DOWN * 0.5 + LEFT * 2.5)
        inv_sqrt = lambda x: 1 / np.sqrt(max(x, 1e-12))  # noqa: E731
        ghost = DashedVMobject(ax2.plot(inv_sqrt, x_range=[0.01, 1, 0.002], color=GREY_B, stroke_width=2), num_dashes=60)
        n = ValueTracker(1)
        lid = always_redraw(lambda: DashedLine(ax2.c2p(0, min(n.get_value(), 10)), ax2.c2p(1, min(n.get_value(), 10)), color=WHITE, stroke_width=2))
        fill = always_redraw(lambda: ax2.get_area(
            ax2.plot(lambda x: min(inv_sqrt(x), n.get_value(), 10), x_range=[0, 1, 0.002]),
            x_range=(0, 1), color=C_FUNC, opacity=0.55))
        with self.say("C") as t:
            self.play(FadeOut(VGroup(ax, graphs, waters, cap)), run_time=0.5)
            self.play(Create(ax2), Create(ghost), run_time=1.2)
            self.play(FadeIn(fill), Create(lid), run_time=fit(t, 0.7, 1))

        cnt = always_redraw(lambda: VGroup(MathTex(r"\int \min(f, n) = 2 - \tfrac1n =", font_size=34),
                                           DecimalNumber(2 - 1 / n.get_value(), num_decimal_places=3, font_size=34))
                            .arrange(RIGHT, buff=0.12).move_to(RIGHT * 3.6 + UP * 1.6))
        n_lab = always_redraw(lambda: MathTex(r"n = %d" % int(n.get_value()), font_size=34).next_to(cnt, DOWN, buff=0.3))
        target = MathTex(r"\int_0^1 \frac{dx}{\sqrt x} = 2", font_size=38).move_to(RIGHT * 3.6 + DOWN * 0.8)
        tbox = SurroundingRectangle(target, color=YELLOW, buff=0.15)
        with self.say("D") as t:
            self.play(FadeIn(cnt), FadeIn(n_lab), run_time=0.6)
            self.play(n.animate.set_value(10), run_time=fit(t, 0.6, 2), rate_func=linear)
            self.play(Write(target), Create(tbox), run_time=1)

        inv = lambda x: 1 / max(x, 1e-12)  # noqa: E731
        ghost2 = DashedVMobject(ax2.plot(inv, x_range=[0.1, 1, 0.002], color=GREY_B, stroke_width=2), num_dashes=50)
        m = ValueTracker(1)
        lid2 = always_redraw(lambda: DashedLine(ax2.c2p(0, min(m.get_value(), 10)), ax2.c2p(1, min(m.get_value(), 10)), color=WHITE, stroke_width=2))
        fill2 = always_redraw(lambda: ax2.get_area(
            ax2.plot(lambda x: min(inv(x), m.get_value(), 10), x_range=[0, 1, 0.002]),
            x_range=(0, 1), color=C_FUNC, opacity=0.55))
        cnt2 = always_redraw(lambda: VGroup(MathTex(r"\int \min(\tfrac1x, n) = 1 + \ln n =", font_size=34),
                                            DecimalNumber(1 + np.log(m.get_value()), num_decimal_places=3, font_size=34))
                             .arrange(RIGHT, buff=0.12).move_to(RIGHT * 3.4 + UP * 1.6))
        m_lab = always_redraw(lambda: MathTex(r"n = %d" % int(m.get_value()), font_size=34).next_to(cnt2, DOWN, buff=0.3))
        with self.say("E") as t:
            self.play(FadeOut(VGroup(ghost, lid, fill, cnt, n_lab, target, tbox)), run_time=0.6)
            self.play(Create(ghost2), FadeIn(fill2), FadeIn(lid2), FadeIn(cnt2), FadeIn(m_lab), run_time=1)
            self.play(m.animate.set_value(1000), run_time=fit(t, 0.95, 2), rate_func=rate_functions.ease_in_cubic)

        inf = MathTex(r"\int_0^1 \frac{dx}{x} = +\infty", font_size=40).move_to(cnt2)
        conv = theorem_card(
            r"ровно одна из\\ $f^+, f^-$ неинтегрируема",
            r"$\int f = \pm\infty$,\\ но $f$ не интегрируема", width=6.2, font_size=28,
        ).move_to(RIGHT * 3.6 + DOWN * 1.2)
        with self.say("F") as t:
            cnt2.clear_updaters()
            m_lab.clear_updaters()
            self.play(ReplacementTransform(cnt2, inf), FadeOut(m_lab), run_time=1.2)
            self.play(FadeIn(conv, shift=0.2 * UP), run_time=fit(t, 0.6, 1))

        self.end_pause()


class Series(NarratedScene):
    """3.6 Почленное интегрирование рядов."""

    SCENE_ID = "3.6"

    def construct(self):
        title = ru("Ряды", font_size=44).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1)

        ax = make_axes(y_range=(0, 3, 1), width=7, height=4, font_size=20).shift(DOWN * 0.5 + LEFT * 2.6)
        layers = [lambda x: 0.6 + 0.3 * np.sin(2 * np.pi * x),
                  lambda x: 0.5 + 0.3 * np.cos(3 * np.pi * x),
                  lambda x: 0.4 + 0.25 * np.sin(4 * np.pi * x + 1)]
        cum = []
        acc = lambda x: 0  # noqa: E731
        for fl in layers:
            prev = acc
            acc = (lambda x, p=prev, q=fl: p(x) + q(x))
            cum.append((prev, acc))
        shades = [C_SIMPLE, BLUE_C, BLUE_E]
        bands = VGroup(*(ax.get_area(ax.plot(hi), x_range=(0, 1), bounded_graph=ax.plot(lo), color=c, opacity=0.6)
                         for (lo, hi), c in zip(cum, shades)))
        tops = VGroup(*(ax.plot(hi, color=WHITE, stroke_width=2) for _, hi in cum))
        lab = MathTex(r"S_n = f_1 + \dots + f_n \uparrow", font_size=38).move_to(RIGHT * 3.7 + UP * 1.6)
        with self.say("A") as t:
            self.play(Create(ax), run_time=0.6)
            for b, tp in zip(bands, tops):
                self.play(FadeIn(b, shift=0.3 * DOWN), Create(tp), run_time=0.9)
            self.play(Write(lab), run_time=fit(t, 0.7, 0.8))

        formula = MathTex(r"\int \sum_k f_k = \sum_k \int f_k", font_size=42).next_to(lab, DOWN, buff=0.6)
        cond = MathTex(r"f_k \ge 0", font_size=36, color=C_SET).next_to(formula, DOWN, buff=0.3)
        with self.say("B") as t:
            self.play(Write(formula), run_time=1.5)
            self.play(FadeIn(cond), run_time=fit(t, 0.6, 0.6))

        f = lambda x: 1 + 0.5 * np.sin(2 * np.pi * x)  # noqa: E731
        ax2 = make_axes(y_range=(0, 2, 0.5), width=7, height=4, font_size=20).shift(DOWN * 0.5 + LEFT * 2.6)
        gf = ax2.plot(f, color=C_FUNC, stroke_width=4)
        cuts = [0, 0.5, 0.75, 0.875, 0.9375, 0.96875, 1.0]
        set_cols = [YELLOW, GOLD, YELLOW_E, GOLD_E, YELLOW, GOLD]
        pieces = VGroup(*(axis_segment(ax2, a, b, color=c) for a, b, c in zip(cuts[:-1], cuts[1:], set_cols)))
        areas = VGroup(*(ax2.get_area(gf, x_range=(a, b), color=c, opacity=0.6) for a, b, c in zip(cuts[:-1], cuts[1:], set_cols)))
        sig = MathTex(r"\int_{\sqcup E_k} f = \sum_k \int_{E_k} f", font_size=42).move_to(RIGHT * 3.7 + UP * 1.4)
        sig_cap = ru("$\\sigma$-аддитивность", font_size=34, color=C_SET).next_to(sig, DOWN, buff=0.4)
        with self.say("C") as t:
            self.play(FadeOut(VGroup(ax, bands, tops, lab, formula, cond)), run_time=0.6)
            self.play(Create(ax2), Create(gf), run_time=1)
            self.play(LaggedStart(*(Create(p) for p in pieces), lag_ratio=0.3), run_time=1.5)
            self.play(LaggedStart(*(FadeIn(a) for a in areas), lag_ratio=0.3), run_time=1.2)
            column = areas.copy()
            self.add(column)
            row = VGroup()
            for a in areas[:4]:
                row.add(a.copy().scale(0.45, about_edge=DOWN))
            pluses = VGroup(*(MathTex("+", font_size=34) for _ in range(4)))
            dots = MathTex(r"\dots", font_size=34)
            seq = VGroup(*[x for pair in zip(row, pluses) for x in pair], dots).arrange(RIGHT, buff=0.15, aligned_edge=DOWN)
            seq.move_to(RIGHT * 4.0 + DOWN * 1.8)
            self.play(*(Transform(c, r) for c, r in zip(column[:4], row)), FadeOut(column[4:]), FadeIn(pluses), FadeIn(dots), run_time=1.5)
            self.play(Write(sig), run_time=1.2)
            self.play(FadeIn(sig_cap), run_time=fit(t, 0.6, 0.6))

        self.end_pause()


class Fatou(NarratedScene):
    """3.7 Лемма Фату."""

    SCENE_ID = "3.7"

    def construct(self):
        title = ru("Лемма Фату", font_size=44).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1.2)

        formula = MathTex(r"\int \liminf_{n} f_n", r"\le", r"\liminf_{n} \int f_n", font_size=44).next_to(title, DOWN, buff=0.4)
        box = SurroundingRectangle(formula, color=YELLOW, buff=0.15)
        cond = MathTex(r"f_n \ge 0", font_size=36, color=C_SET).next_to(box, RIGHT, buff=0.4)
        with self.say("A") as t:
            self.play(Write(formula), run_time=1.5)
            self.play(Create(box), FadeIn(cond), run_time=fit(t, 0.6, 0.8))

        ax = make_axes(y_range=(0, 2.5, 0.5), width=7.5, height=3.8, font_size=20).shift(DOWN * 1.4 + LEFT * 2.4)
        fam = [lambda x, j=j: 1.1 + 0.45 * np.sin(2 * np.pi * x * (1 + 0.3 * j) + 1.7 * j) + 0.25 * np.cos(5 * x + 2.3 * j) + 0.06 * j
               for j in range(6)]
        graphs = VGroup(*(ax.plot(fj, color=C_FUNC, stroke_width=2.5) for fj in fam))
        start = ValueTracker(0)

        def envelope():
            s = int(round(start.get_value()))
            return ax.plot(lambda x: min(fj(x) for fj in fam[s:]), color=C_LOWER, stroke_width=5)

        env = always_redraw(envelope)
        g_lab = MathTex(r"g_n = \inf_{m \ge n} f_m", color=C_LOWER, font_size=36).move_to(RIGHT * 4.2 + DOWN * 0.4)
        with self.say("B") as t:
            self.play(LaggedStart(*(Create(gph) for gph in graphs), lag_ratio=0.15), Create(ax), run_time=1.8)
            self.play(Create(env), Write(g_lab), run_time=fit(t, 0.7, 1))

        mono = MathTex(r"g_n \uparrow \liminf f_n \Rightarrow \text{Леви}", font_size=34).next_to(g_lab, DOWN, buff=0.4)
        with self.say("C") as t:
            per = max((t.get_remaining_duration() - 1.2) / 4, 0.5)
            for s in range(1, 5):
                self.play(start.animate.set_value(s), graphs[s - 1].animate.set_stroke(opacity=0.15), run_time=per)
            self.play(Write(mono), run_time=1)

        step = MathTex(r"\int g_n", r"\le", r"\int f_k,\ k \ge n", font_size=34).next_to(mono, DOWN, buff=0.4)
        with self.say("D") as t:
            self.play(Write(step), run_time=1.5)
            self.play(Indicate(step), run_time=1)
            self.play(TransformFromCopy(step, formula), run_time=1.5)
            self.play(Circumscribe(box, color=YELLOW), run_time=fit(t, 0.8, 0.8))

        ax2 = make_axes(y_range=(0, 6, 1), width=7.5, height=3.8, font_size=20).shift(DOWN * 1.4 + LEFT * 2.4)
        n = ValueTracker(2)
        tw = always_redraw(lambda: tower(ax2, n.get_value()))
        floor_line = Line(ax2.c2p(0, 0), ax2.c2p(1, 0), color=C_LOWER, stroke_width=8)
        left_c = MathTex(r"\int \liminf T_n = 0", color=C_LOWER, font_size=34).move_to(RIGHT * 4.2 + DOWN * 0.2)
        right_c = MathTex(r"\int T_n = 1", color=C_BAD, font_size=34).next_to(left_c, DOWN, buff=0.4)
        strict = MathTex("0 < 1", font_size=44).next_to(right_c, DOWN, buff=0.5)
        with self.say("E") as t:
            env.clear_updaters()
            self.play(*(FadeOut(m) for m in self.mobjects if m not in (title, formula, box, cond)),
                      run_time=0.6)
            self.play(Create(ax2), FadeIn(tw), Create(floor_line), run_time=1)
            self.play(Write(left_c), Write(right_c), run_time=1.2)
            self.play(n.animate.set_value(5), Write(strict), run_time=fit(t, 0.8, 1))

        drain = ru("площадь может потеряться, но не появиться", font_size=32, color=C_SET).to_edge(DOWN, buff=0.25)
        with self.say("F") as t:
            tw.clear_updaters()
            self.play(tw.animate.stretch_to_fit_width(0.02).move_to(ax2.c2p(0, 0), aligned_edge=DOWN + LEFT), run_time=1.2)
            self.play(tw.animate.stretch_to_fit_height(0.02).move_to(ax2.c2p(0, 0), aligned_edge=DOWN + LEFT).set_opacity(0), run_time=1)
            self.play(Write(drain), run_time=fit(t, 0.7, 0.8))

        self.end_pause()


class Summary(NarratedScene):
    """3.8 Итог."""

    SCENE_ID = "3.8"

    def construct(self):
        with self.say("0"):
            self.wait(0.5)

        chain = VGroup(
            ru("простые функции", font_size=34), MathTex(r"\to", font_size=40),
            ru("сходимость в среднем", font_size=34), MathTex(r"\to", font_size=40),
            ru("интеграл Лебега", font_size=34, color=C_SET),
        ).arrange(RIGHT, buff=0.25).move_to(UP * 1.2)
        riemann = ru(r"Риман $\subset$ Лебег", font_size=34).next_to(chain, DOWN, buff=0.7).align_to(chain[-1], RIGHT)
        arr = Arrow(chain[-1].get_bottom(), riemann.get_top(), buff=0.1, color=GREY_B)
        with self.say("A") as t:
            self.play(LaggedStart(*(FadeIn(c, shift=0.2 * RIGHT) for c in chain), lag_ratio=0.3), run_time=2.5)
            self.play(GrowArrow(arr), FadeIn(riemann), run_time=fit(t, 0.6, 1))

        names = [("Коши", r"фундаментальность\\ + п.в."), ("Лебег", r"общая мажоранта"),
                 ("Леви", r"монотонность"), ("Фату", r"$\le$ для $f_n \ge 0$")]
        cards = VGroup()
        for head, body in names:
            fr = RoundedRectangle(corner_radius=0.2, width=4.2, height=1.8, color=GREY_B)
            txt = VGroup(ru(r"\textbf{" + head + "}", font_size=34), ru(body, font_size=28)).arrange(DOWN, buff=0.15).move_to(fr)
            cards.add(VGroup(fr, txt))
        cards.arrange_in_grid(2, 2, buff=(3.2, 0.9)).move_to(DOWN * 0.2)
        with self.say("B") as t:
            self.play(FadeOut(VGroup(chain, riemann, arr)), run_time=0.6)
            per = max((t.get_remaining_duration() - 0.2) / 4, 0.6)
            for c in cards:
                self.play(FadeIn(c, shift=0.2 * UP), run_time=min(per, 1.2))
                self.wait(max(per - 1.2, 0))

        ax = Axes(x_range=[0, 1, 1], y_range=[0, 6, 6], x_length=1.6, y_length=1.6, tips=False,
                  axis_config={"color": GREY_B, "stroke_width": 2, "include_ticks": False}).move_to(DOWN * 0.2)
        tw = VGroup(ax, tower(ax, 5, stroke_width=2))
        reasons = ["нет фундаментальности", "нет мажоранты", "нет монотонности"]
        arrows = VGroup()
        tags = VGroup()
        for c, r in zip(cards[:3], reasons):
            a = Arrow(tw.get_center(), c.get_center(), buff=1.1, color=C_BAD, stroke_width=5)
            arrows.add(a)
            tags.add(VGroup(cross_mark(size=0.3).move_to(a.get_center()),
                            ru(r, font_size=22, color=C_BAD).next_to(a.get_center(), DOWN, buff=0.25)))
        good = Arrow(tw.get_center(), cards[3].get_center(), buff=1.1, color=GREEN, stroke_width=5)
        good_tag = MathTex("0 < 1", color=GREEN, font_size=30).next_to(good.get_center(), DOWN, buff=0.2)
        with self.say("C") as t:
            self.play(FadeIn(tw, scale=0.5), run_time=0.8)
            self.play(LaggedStart(*(GrowArrow(a) for a in arrows), lag_ratio=0.4), LaggedStart(*(FadeIn(tg) for tg in tags), lag_ratio=0.4),
                      run_time=2.5)
            self.play(GrowArrow(good), FadeIn(good_tag), run_time=fit(t, 0.6, 1))

        pairs = [(r"\int", r"\mathbb{E}"), (r"\mu", r"P"), (r"\text{Чебышёв}", r"\text{Чебышёв}"),
                 (r"\lim \int f_n", r"\lim \mathbb{E} X_n")]
        table = VGroup(*(
            VGroup(MathTex(a, font_size=44), MathTex(r"\longrightarrow", font_size=44), MathTex(b, font_size=44)).arrange(RIGHT, buff=0.5)
            for a, b in pairs
        )).arrange(DOWN, buff=0.45)
        for row in table:
            row[0].align_to(table, LEFT)
        head = VGroup(ru("мера и интеграл", font_size=32, color=C_SET), ru("теория вероятностей", font_size=32, color=C_SET))
        head.arrange(RIGHT, buff=2.2).next_to(table, UP, buff=0.5)
        with self.say("D") as t:
            self.play(FadeOut(VGroup(cards, tw, arrows, tags, good, good_tag)), run_time=0.8)
            self.play(FadeIn(head), LaggedStart(*(FadeIn(r, shift=0.2 * RIGHT) for r in table), lag_ratio=0.3), run_time=3)

        self.wait(self.script["pause"])
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.5)

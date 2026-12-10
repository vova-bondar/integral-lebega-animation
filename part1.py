"""Часть 1. Интеграл Лебега (неделя 12): сцены 0.1 и 1.1–1.9.

Черновик (480p):  manim -ql part1.py Intro
Все сцены части: manim -ql -a part1.py
"""

from manim import *

from lebesgue.common import *
from lebesgue.narration import NarratedScene


class Intro(NarratedScene):
    """0.1 Вступление."""

    SCENE_ID = "0.1"

    def construct(self):
        title = ru("Интеграл Лебега", font_size=84)
        subtitle = ru("МОТВ, недели 12--14", font_size=36, color=GREY_B).next_to(title, DOWN, buff=0.35)
        head = VGroup(title, subtitle)

        cards = VGroup(
            card("1. Что это и зачем", icon_layers()),
            card("2. Свойства и Риман", icon_sandwich()),
            card("3. Предел под интегралом", icon_tower()),
        ).arrange(RIGHT, buff=0.4)
        cards.move_to(UP * 0.1)
        question = MathTex(
            r"\lim_{n\to\infty} \int f_n", r"\overset{?}{=}", r"\int \lim_{n\to\infty} f_n", font_size=48
        ).next_to(cards, DOWN, buff=0.45)

        with self.say("0") as t:
            self.play(Write(title), run_time=2)
            self.play(FadeIn(subtitle, shift=0.2 * UP), run_time=1)
            self.wait(max(t.get_remaining_duration() - 1.5, 0.5))
            self.play(head.animate.scale(0.6).to_edge(UP, buff=0.3), run_time=1.5)

        for mark, c in zip("AB", cards[:2]):
            with self.say(mark):
                self.play(FadeIn(c, shift=0.4 * UP), run_time=1.2)

        with self.say("C") as t:
            self.play(FadeIn(cards[2], shift=0.4 * UP), run_time=1.2)
            self.play(Write(question), run_time=min(2.5, max(t.get_remaining_duration() - 0.3, 1)))

        self.end_pause()
        self.play(FadeOut(Group(*self.mobjects)), run_time=1)


class TwoWays(NarratedScene):
    """1.1 Два способа посчитать площадь."""

    SCENE_ID = "1.1"

    def construct(self):
        f = DEMO_F

        # --- начало: одна картинка по центру -------------------------------------------------
        ax = make_axes(y_range=(0, 2, 0.5), width=8, height=4.5).move_to(DOWN * 0.3)
        graph = ax.plot(f, color=C_FUNC, stroke_width=4)
        area = ax.get_area(graph, x_range=(0, 1), color=C_FUNC, opacity=0.3)
        f_label = MathTex("f(x)", color=C_FUNC, font_size=36).next_to(ax.c2p(0.25, f(0.25)), UP, buff=0.15)
        center = VGroup(ax, area, graph, f_label)

        with self.say("0"):
            self.play(Create(ax), run_time=1)
            self.play(Create(graph), Write(f_label), run_time=1.5)
            self.play(FadeIn(area), run_time=0.8)

        # две копии: слева Риман, справа Лебег
        def picture():
            a = make_axes(y_range=(0, 2, 0.5), width=5.6, height=3.6, font_size=20)
            g = a.plot(f, color=C_FUNC, stroke_width=4)
            s = a.get_area(g, x_range=(0, 1), color=C_FUNC, opacity=0.3)
            return VGroup(a, s, g)

        left = picture().move_to(LEFT * 3.5 + DOWN * 0.4)
        right = picture().move_to(RIGHT * 3.5 + DOWN * 0.4)
        axL, areaL, graphL = left
        axR, areaR, graphR = right

        # --- [A] Риман: вертикальные столбики ---------------------------------------------
        rects = axL.get_riemann_rectangles(
            graphL, x_range=(0, 1), dx=1 / 8, input_sample_type="center",
            color=(BLUE_D, BLUE_B), fill_opacity=0.7, stroke_width=1.5,
        )
        heights = VGroup(
            DecimalNumber(f((i + 0.5) / 8), num_decimal_places=2, font_size=18).next_to(r, UP, buff=0.06)
            for i, r in enumerate(rects)
        )
        riemann_label = ru(r"Риман: режем ось $x$", font_size=34).next_to(axL, UP, buff=0.35)

        with self.say("A") as t:
            self.play(ReplacementTransform(center[:3], left), FadeOut(f_label), run_time=1.2)
            self.play(Write(riemann_label), run_time=0.8)
            self.play(
                FadeOut(areaL),
                LaggedStart(*(FadeIn(r, shift=0.15 * UP) for r in rects), lag_ratio=0.25),
                run_time=2.5,
            )
            self.play(
                LaggedStart(*(Succession(FadeIn(h, run_time=0.3), Wait(0.5), FadeOut(h, run_time=0.3)) for h in heights),
                            lag_ratio=0.3),
                LaggedStart(*(Indicate(r, scale_factor=1.05, color=WHITE) for r in rects), lag_ratio=0.3),
                run_time=max(t.get_remaining_duration() - 0.2, 2.5),
            )

        # --- [B] Лебег: горизонтальные слои -------------------------------------------------
        levels = [0.3, 0.6, 0.9, 1.2, 1.5]
        dashes = VGroup(
            DashedLine(axR.c2p(0, y), axR.c2p(1, y), color=GREY_B, stroke_width=1.5, dash_length=0.08)
            for y in levels
        )
        bands = lebesgue_bands(axR, f, levels, color=C_FUNC, opacity=0.6)
        key = 3  # уровень y = 1.2: множество {f ≥ 1.2} — два отрезка
        y_key = levels[key]
        pieces = level_set(f, y_key)
        segs = VGroup(axis_segment(axR, a, b) for a, b in pieces)
        drops = VGroup(
            DashedLine(axR.c2p(x, y_key), axR.c2p(x, 0), color=C_SET, stroke_width=2, dash_length=0.06)
            for a, b in pieces for x in (a, b) if 0 < x < 1
        )
        set_label = MathTex(r"\{x : f(x) \ge y\}", color=C_SET, font_size=26).next_to(axR.x_axis, DOWN, buff=0.45)
        y_label = MathTex("y", color=C_SET, font_size=30).next_to(axR.c2p(1, y_key), RIGHT, buff=0.1)
        dy = MathTex(r"\Delta y", font_size=26).next_to(axR.c2p(1, (levels[key - 1] + y_key) / 2), RIGHT, buff=0.1)
        lebesgue_label = ru("Лебег: режем ось значений", font_size=34).next_to(axR, UP, buff=0.35)

        with self.say("B") as t:
            self.play(TransformFromCopy(VGroup(axL, graphL), VGroup(axR, graphR)), run_time=1.2)
            self.play(Write(lebesgue_label), run_time=0.8)
            self.play(LaggedStart(*(Create(d) for d in dashes), lag_ratio=0.2), run_time=1.2)
            self.play(dashes[key].animate.set_color(C_SET).set_stroke(width=3), FadeIn(y_label), run_time=0.6)
            self.play(LaggedStart(*(Create(d) for d in drops), lag_ratio=0.2), run_time=0.8)
            self.play(Create(segs), FadeIn(set_label, shift=0.1 * UP), run_time=1)
            self.play(
                LaggedStart(*(GrowFromEdge(p, DOWN) for p in bands[key]), lag_ratio=0.1),
                FadeIn(dy), run_time=1,
            )
            rest = [b for i, b in enumerate(bands) if i != key]
            self.play(
                LaggedStart(*(LaggedStart(*(GrowFromEdge(p, DOWN) for p in b)) for b in rest), lag_ratio=0.5),
                run_time=max(t.get_remaining_duration() - 2.2, 1.5),
            )
            self.play(FadeOut(VGroup(drops, y_label, dy, set_label)), run_time=0.6)

        # --- [C] Купюры ----------------------------------------------------------------------
        pictures = VGroup(left[0], left[2], rects, riemann_label, right, dashes, bands, segs, lebesgue_label)
        order = [500, 100, 1000, 500, 100, 500, 1000, 100, 500]
        note_colors = {100: "#7a8f6a", 500: "#8c6bb1", 1000: "#b07a4f"}

        def banknote(value: int) -> VGroup:
            body = RoundedRectangle(
                corner_radius=0.08, width=1.15, height=0.62, color=note_colors[value],
                fill_color=note_colors[value], fill_opacity=1.0, stroke_width=2,
            )
            return VGroup(body, MathTex(str(value), font_size=28).move_to(body))

        notes = VGroup(banknote(v) for v in order).arrange(RIGHT, buff=0.15).move_to(DOWN * 0.2)
        pointer = Arrow(UP * 0.6, ORIGIN, buff=0, color=YELLOW, stroke_width=5).next_to(notes[0], UP, buff=0.05)
        total = Integer(0, font_size=40, group_with_commas=False)
        total_label = VGroup(ru("сумма:", font_size=36), total).arrange(RIGHT, buff=0.2).next_to(notes, DOWN, buff=0.4)
        total.add_updater(lambda m: m.next_to(total_label[0], RIGHT, buff=0.2))

        stack_x = {100: -4.0, 500: 0.0, 1000: 4.0}
        stack_count = {100: 0, 500: 0, 1000: 0}
        targets = []
        for v in order:
            k = stack_count[v]
            stack_count[v] += 1
            targets.append(np.array([stack_x[v] + 0.12 * k, -2.0 + 0.14 * k, 0]))
        formula = MathTex(
            r"3 \cdot 100", "+", r"4 \cdot 500", "+", r"2 \cdot 1000", "=", "4300", font_size=44
        ).move_to(DOWN * 3.35)

        with self.say("C") as t:
            budget = t.duration
            self.play(pictures.animate.scale(0.55).to_edge(UP, buff=0.2), run_time=1.2)
            self.play(LaggedStart(*(FadeIn(n, shift=0.2 * DOWN) for n in notes), lag_ratio=0.1), run_time=1.2)
            self.play(FadeIn(pointer), FadeIn(total_label), run_time=0.5)
            running = 0
            step = min(max(budget * 0.4 / len(order), 0.35), 0.9)
            for i, v in enumerate(order):
                running += v
                anims = [ChangeDecimalToValue(total, running), Indicate(notes[i], scale_factor=1.1)]
                if i > 0:
                    anims.append(pointer.animate.next_to(notes[i], UP, buff=0.05))
                self.play(*anims, run_time=step)
            self.play(FadeOut(pointer), run_time=0.4)
            self.play(*(n.animate.move_to(p) for n, p in zip(notes, targets)), run_time=1.8)
            self.play(Write(formula), run_time=min(2.5, max(t.get_remaining_duration() - 0.5, 1)))
            self.play(Circumscribe(VGroup(formula[-1], total_label), color=YELLOW), run_time=1)

        self.end_pause()


def dirichlet_axes() -> Axes:
    return make_axes(y_range=(0, 1.2, 1), width=11, height=5).shift(DOWN * 0.6)


def nearest_dot(dots: VGroup, axes: Axes, x: float):
    return min(dots, key=lambda d: abs(axes.p2c(d.get_center())[0] - x))


class RiemannFails(NarratedScene):
    """1.2 Где Риман ломается."""

    SCENE_ID = "1.2"

    def construct(self):
        ax = dirichlet_axes()
        dots, zero = dirichlet_picture(ax)
        lab1 = MathTex(r"1,\ \text{если } x \in \mathbb{Q}", font_size=32, color=C_FUNC)
        lab1.next_to(ax.c2p(0, 1), UP, buff=0.3).align_to(ax.c2p(0.02, 0), LEFT)
        lab0 = MathTex(r"0,\ \text{если } x \notin \mathbb{Q}", font_size=32, color=C_FUNC)
        lab0.next_to(ax.c2p(0, 0.12), UP, buff=0).align_to(ax.c2p(0.02, 0), LEFT)

        with self.say("0") as t:
            self.play(Create(ax), run_time=1)
            self.play(LaggedStart(*(FadeIn(d, scale=0.5) for d in dots), lag_ratio=0.004), run_time=2.5)
            self.play(Write(lab1), run_time=1)
            self.play(Create(zero), Write(lab0), run_time=1.2)

        N = ValueTracker(4)
        n_parts = lambda: int(round(N.get_value()))  # noqa: E731

        dashes = always_redraw(lambda: VGroup(*(
            DashedLine(ax.c2p(k / n_parts(), 0), ax.c2p(k / n_parts(), 1.15), color=GREY_B,
                       stroke_width=2 if n_parts() <= 16 else 1, dash_length=0.06)
            for k in range(1, n_parts())
        )))
        uppers = always_redraw(lambda: VGroup(*(
            block(ax, k / n_parts(), (k + 1) / n_parts(), 1, C_UPPER, 0.3,
                  stroke_width=2 if n_parts() <= 16 else 0.8)
            for k in range(n_parts())
        )))
        lowers = always_redraw(lambda: VGroup(*(
            Line(ax.c2p(k / n_parts(), 0), ax.c2p((k + 1) / n_parts(), 0), color=C_LOWER, stroke_width=9,
                 buff=0.02 if n_parts() <= 16 else 0.005).shift(0.12 * DOWN)
            for k in range(n_parts())
        )))

        U = MathTex("U = 1", color=C_UPPER, font_size=44).to_corner(UR, buff=0.5)
        L = MathTex("L = 0", color=C_LOWER, font_size=44).next_to(U, DOWN, buff=0.8).align_to(U, LEFT)
        gap = MathTex("U - L = 1", color=RED, font_size=36).move_to(VGroup(U, L)).shift(0.1 * LEFT)

        self.add_foreground_mobjects(dots, lab1, lab0)
        with self.say("A"):
            self.play(Create(dashes), run_time=1.2)

        with self.say("B"):
            self.play(LaggedStart(*(GrowFromEdge(r, DOWN) for r in uppers), lag_ratio=0.2), run_time=1.5)
            self.add(uppers)
            self.play(*(Flash(ax.c2p(x, 1), color=C_UPPER, flash_radius=0.25) for x in (1 / 8, 3 / 8, 5 / 8, 7 / 8)),
                      run_time=1)
            self.play(Write(U), run_time=0.8)

        irr = [(np.sqrt(2) / 8, r"\tfrac{\sqrt2}{8}"), (np.pi / 8, r"\tfrac{\pi}{8}"),
               (np.sqrt(2) / 2, r"\tfrac{\sqrt2}{2}"), (np.pi / 4, r"\tfrac{\pi}{4}")]
        irr_dots = VGroup(*(Dot(ax.c2p(x, 0), radius=0.07, color=C_LOWER) for x, _ in irr))
        irr_labels = VGroup(*(MathTex(s, font_size=30, color=C_LOWER).next_to(d, UP, buff=0.15)
                              for d, (_, s) in zip(irr_dots, irr)))
        with self.say("C"):
            self.play(LaggedStart(*(FadeIn(d, scale=2) for d in irr_dots), lag_ratio=0.2),
                      LaggedStart(*(FadeIn(l) for l in irr_labels), lag_ratio=0.2), run_time=1.2)
            self.play(*(Flash(d, color=C_LOWER, flash_radius=0.25) for d in irr_dots), run_time=0.8)
            self.play(Create(lowers), run_time=1)
            self.play(Write(L), FadeOut(irr_labels), FadeOut(irr_dots), run_time=0.8)

        with self.say("D") as t:
            self.play(FadeIn(gap), run_time=0.6)
            step = max((t.duration - 1.5) / 3, 0.8)
            for n in (8, 16, 64):
                self.play(N.animate.set_value(n), run_time=step * 0.6, rate_func=linear)
                self.wait(step * 0.4)

        lam = MathTex(r"\lambda(\mathbb{Q} \cap [0, 1]) = 0", color=C_SET, font_size=40)
        lam.next_to(ax.c2p(0.5, 1), UP, buff=0.3)
        question = MathTex(r"\int = 0\ ?", font_size=48).to_corner(UR, buff=0.5)
        with self.say("E") as t:
            self.play(FadeOut(uppers), FadeOut(lowers), FadeOut(dashes), FadeOut(VGroup(U, L, gap)), run_time=1)
            self.play(*(d.animate.scale(0.3) for d in dots), FadeOut(lab1), run_time=1.5)
            self.play(Write(lam), run_time=1.2)
            self.play(zero.animate.set_color(C_SET), lab0.animate.set_color(C_SET), run_time=1)
            self.play(Write(question), run_time=1)

        self.end_pause()


class SimpleFunctions(NarratedScene):
    """1.3 Простые функции."""

    SCENE_ID = "1.3"

    def construct(self):
        definition = ru(r"Простая функция $=$ конечное число значений", font_size=40).to_edge(UP, buff=0.4)

        with self.say("0"):
            self.play(Write(definition), run_time=2)

        ax = make_axes(y_range=(0, 6, 1), width=6.5, height=4.6, font_size=20).to_corner(DL, buff=0.7).shift(UP * 0.55)
        xu = ax.x_length / 1.0
        yu = ax.y_length / 6.0
        phi = step_blocks(ax, [(0, 0.5, 2), (0.5, 1, 5)])
        segs = VGroup(axis_segment(ax, 0.005, 0.495), axis_segment(ax, 0.505, 0.995))
        braces = VGroup(*(Brace(s, DOWN, buff=0.4, color=C_SET) for s in segs))
        brace_labels = VGroup(
            MathTex(r"\mu\{\varphi = %d\} = \tfrac12" % v, font_size=28, color=C_SET).next_to(b, DOWN, buff=0.1)
            for b, v in zip(braces, (2, 5))
        )
        phi_label = MathTex(r"\varphi", color=C_SIMPLE, font_size=40).next_to(ax.c2p(1, 5), UR, buff=0.1)

        with self.say("A"):
            self.play(Create(ax), run_time=1)
            self.play(LaggedStart(*(GrowFromEdge(b, DOWN) for b in phi), lag_ratio=0.3), FadeIn(phi_label), run_time=1.5)
            self.play(Create(segs), run_time=0.8)
            self.play(GrowFromCenter(braces), FadeIn(brace_labels), run_time=1)

        formula = MathTex(
            r"\int \varphi \, d\mu", "=", r"\sum_{y}", "y", r"\cdot", r"\mu\{\varphi = y\}", font_size=44
        ).move_to(RIGHT * 3.6 + UP * 1.9)

        with self.say("B") as t:
            self.play(Write(formula), run_time=2)
            for i in range(2):
                self.play(
                    Circumscribe(phi[i], color=C_SIMPLE), Indicate(segs[i], color=WHITE),
                    Indicate(formula[3], color=C_SIMPLE), Indicate(formula[5], color=C_SET),
                    run_time=max((t.get_remaining_duration() - 0.2) / (2 - i), 1),
                )

        products = MathTex(r"2 \cdot \tfrac12", "+", r"5 \cdot \tfrac12", "=", r"3{,}5", font_size=44)
        products.next_to(formula, DOWN, buff=0.6)
        with self.say("C"):
            self.play(TransformFromCopy(phi[0], products[0]), run_time=1.2)
            self.play(FadeIn(products[1]), TransformFromCopy(phi[1], products[2]), run_time=1.2)
            self.play(Write(products[3:]), run_time=1)
            self.play(Circumscribe(products[4], color=YELLOW), run_time=1)

        pieces2 = [(0, 0.1, 1), (0.1, 0.2, 3), (0.2, 0.45, 1), (0.45, 0.5, 3), (0.5, 0.8, 1), (0.8, 0.95, 3), (0.95, 1, 1)]
        phi2 = step_blocks(ax, pieces2)
        threes = [(a, b) for a, b, v in pieces2 if v == 3]
        segs3 = VGroup(*(axis_segment(ax, a, b) for a, b in threes))
        set3_label = MathTex(r"\{\varphi = 3\}", color=C_SET, font_size=32).next_to(ax.x_axis, DOWN, buff=0.5)

        base_left = np.array([2.3, -3.0, 0])
        moved = segs3.copy()
        targets = []
        offset = 0.0
        for a, b in threes:
            length = (b - a) * xu
            targets.append(base_left + RIGHT * (offset + length / 2))
            offset += length
        merged_rect = Rectangle(width=offset, height=3 * yu, color=C_SIMPLE, fill_color=C_SIMPLE,
                                fill_opacity=SIMPLE_OPACITY, stroke_width=2)
        merged_rect.move_to(base_left + RIGHT * offset / 2, aligned_edge=DOWN)
        merged_label = MathTex(r"3 \cdot 0{,}3 = 0{,}9", font_size=38).next_to(merged_rect, RIGHT, buff=0.3)
        length_label = MathTex(r"0{,}3", color=C_SET, font_size=30).next_to(base_left + RIGHT * offset / 2, DOWN, buff=0.2)

        with self.say("D") as t:
            self.play(FadeOut(VGroup(segs, braces, brace_labels, products)), run_time=0.6)
            self.play(ReplacementTransform(phi, phi2), phi_label.animate.next_to(ax.c2p(1, 1), UR, buff=0.1), run_time=1.5)
            self.play(Create(segs3), FadeIn(set3_label), run_time=1)
            self.play(*(Indicate(s, scale_factor=1.3) for s in segs3), run_time=0.8)
            self.add(moved)
            self.play(*(m.animate.move_to(p) for m, p in zip(moved, targets)), run_time=1.6)
            self.play(FadeIn(length_label), GrowFromEdge(merged_rect, DOWN), run_time=1)
            self.play(Write(merged_label), run_time=1)

        table = MathTable(
            [["1", "0{,}7"], ["3", "0{,}3"]],
            col_labels=[MathTex("y"), MathTex(r"\mu\{\varphi = y\}")],
            include_outer_lines=False, line_config={"stroke_width": 1.5, "color": GREY_B},
            element_to_mobject_config={"font_size": 36},
        ).scale(0.6)
        prob_table = MathTable(
            [["1", "0{,}7"], ["3", "0{,}3"]],
            col_labels=[MathTex("x"), MathTex(r"P(X = x)")],
            include_outer_lines=False, line_config={"stroke_width": 1.5, "color": GREY_B},
            element_to_mobject_config={"font_size": 36},
        ).scale(0.6)
        tables = VGroup(table, prob_table).arrange(RIGHT, buff=0.35).move_to(RIGHT * 4.15 + DOWN * 1.9)
        expectation = MathTex(r"\mathbb{E}X", "=", r"\sum_{x}", "x", r"\cdot", r"P(X = x)", font_size=44)
        expectation.next_to(formula, DOWN, buff=0.4)
        with self.say("E") as t:
            self.play(FadeOut(VGroup(moved, merged_rect, merged_label, length_label)), run_time=0.6)
            self.play(FadeIn(table, shift=0.2 * LEFT), run_time=1)
            self.play(TransformFromCopy(formula, expectation), run_time=1.5)
            self.play(FadeIn(prob_table, shift=0.2 * LEFT), run_time=1)
            self.play(Circumscribe(VGroup(formula, expectation), color=YELLOW), run_time=1.2)

        self.end_pause()


class DirichletLebesgue(NarratedScene, MovingCameraScene):
    """1.4 Функция Дирихле по Лебегу."""

    SCENE_ID = "1.4"

    def construct(self):
        ax = dirichlet_axes()
        dots, zero = dirichlet_picture(ax)
        for d in dots:
            d.scale(0.6)
        question = MathTex(r"\int = 0\ ?", font_size=48).to_corner(UR, buff=0.5)

        with self.say("0"):
            self.play(FadeIn(ax), FadeIn(dots), FadeIn(zero), FadeIn(question), run_time=1.5)

        q_label = ru(r"$\mathbb{Q} \cap [0,1]$: мера 0", font_size=34, color=C_SET)
        q_label.next_to(ax.c2p(0.5, 1), UP, buff=0.35)
        irr_label = ru(r"иррациональные: мера 1", font_size=34, color=C_SET)
        irr_label.next_to(ax.c2p(0.5, 0), UP, buff=0.3)
        with self.say("A"):
            self.play(dots.animate.set_color(C_SET), Write(q_label), run_time=1.5)
            self.play(zero.animate.set_color(C_SET), Write(irr_label), run_time=1.5)

        formula = MathTex(r"\int I_{\mathbb{Q}}", "=", r"1 \cdot 0", "+", r"0 \cdot 1", "=", "0", font_size=52)
        formula.to_edge(UP, buff=0.5).shift(LEFT * 1.0)
        answer = MathTex(r"\int = 0", font_size=48).move_to(question, aligned_edge=LEFT)
        with self.say("B") as t:
            self.play(Write(formula[:2]), run_time=0.8)
            self.play(Write(formula[2]), Indicate(q_label), run_time=1)
            self.play(Write(formula[3:5]), Indicate(irr_label), run_time=1)
            self.play(Write(formula[5:]), run_time=0.6)
            box = SurroundingRectangle(formula[6], color=YELLOW)
            self.play(Create(box), TransformMatchingTex(question, answer), run_time=1)

        frame = self.camera.frame
        y0 = ax.c2p(0, 0)[1]
        long_zero = Line(np.array([-25, y0, 0]), np.array([25, y0, 0]), color=C_SET, stroke_width=12)
        convention = MathTex(r"0 \cdot \infty = 0", font_size=48 * 3).move_to(np.array([0, y0 - 3.5, 0]))
        with self.say("C"):
            self.play(frame.animate.scale(3).move_to(np.array([0, y0, 0])), run_time=2)
            self.play(Create(long_zero), run_time=1.5)
            self.play(Write(convention), run_time=1.2)

        self.end_pause()


class SetIntegral(NarratedScene):
    """1.5 Интеграл по множеству и свойства."""

    SCENE_ID = "1.5"

    def construct(self):
        ax = make_axes(y_range=(0, 5, 1), width=6.8, height=4.2, font_size=20).to_corner(DL, buff=0.8).shift(UP * 0.4)
        pieces = [(0, 0.2, 1.5), (0.2, 0.4, 3), (0.4, 0.6, 2), (0.6, 0.8, 4), (0.8, 0.9, 2.5), (0.9, 1, 2.5)]
        E = [(0.2, 0.4), (0.6, 0.9)]
        in_E = lambda a, b: any(e0 <= a and b <= e1 for e0, e1 in E)  # noqa: E731
        phi = step_blocks(ax, pieces)
        phi_E = VGroup(*(block(ax, a, b, v if in_E(a, b) else 0.001) for a, b, v in pieces))
        segE = VGroup(*(axis_segment(ax, a, b) for a, b in E))
        E_label = MathTex("E", color=C_SET, font_size=40).next_to(ax.c2p(0.75, 0), DOWN, buff=0.45)

        with self.say("0"):
            self.play(Create(ax), LaggedStart(*(GrowFromEdge(b, DOWN) for b in phi), lag_ratio=0.15), run_time=1.5)
            self.play(Create(segE), FadeIn(E_label), run_time=0.8)

        f1 = MathTex(r"\int_E \varphi", "=", r"\int \varphi \cdot I_E", font_size=46).move_to(RIGHT * 3.7 + UP * 1.6)
        f2 = MathTex(r"\int_E 1", "=", r"\mu(E)", font_size=46).next_to(f1, DOWN, buff=0.6)
        with self.say("A") as t:
            self.play(Transform(phi, phi_E), run_time=2)
            self.play(Write(f1), run_time=1.5)
            self.play(Write(f2), run_time=fit(t, 0.6, 1))

        self.play(FadeOut(VGroup(ax, phi, segE, E_label, f1, f2)), run_time=0.6)

        # --- [B] линейность -----------------------------------------------------------------
        def small_axes():
            return make_axes(y_range=(0, 4, 1), width=3.6, height=3.0, font_size=18)

        axs = VGroup(small_axes(), small_axes(), small_axes()).arrange(RIGHT, buff=0.9).shift(DOWN * 0.4)
        p_phi = [(0, 0.4, 1), (0.4, 1, 2)]
        p_psi = [(0, 0.4, 1.5), (0.4, 0.7, 1.5), (0.7, 1, 0.5)]
        b_phi = step_blocks(axs[0], p_phi)
        b_psi = step_blocks(axs[1], p_psi, color=C_FUNC)
        b_phi2 = step_blocks(axs[2], p_phi)
        stacked = VGroup(*(block(axs[2], a, b, step_value(p_phi, (a + b) / 2) + v, color=C_FUNC,
                                 opacity=SIMPLE_OPACITY, y0=step_value(p_phi, (a + b) / 2)) for a, b, v in p_psi))
        labels = VGroup(
            MathTex(r"\int \varphi = 1{,}6", color=C_SIMPLE, font_size=34),
            MathTex(r"\int \psi = 1{,}2", color=C_FUNC, font_size=34),
            MathTex(r"\int (\varphi + \psi) = 2{,}8", font_size=34),
        )
        for lab, a in zip(labels, axs):
            lab.next_to(a, UP, buff=0.3)
        title = ru("Линейность", font_size=40).to_edge(UP, buff=0.3)

        with self.say("B") as t:
            self.play(FadeIn(title), Create(axs), run_time=0.8)
            self.play(FadeIn(b_phi), FadeIn(b_psi), Write(labels[:2]), run_time=1)
            self.play(FadeIn(b_phi2), run_time=0.5)
            self.play(*(TransformFromCopy(s, d) for s, d in zip(b_psi, stacked)), run_time=1.5)
            self.play(Write(labels[2]), run_time=fit(t, 1, 0.8))

        self.play(FadeOut(VGroup(axs, b_phi, b_psi, b_phi2, stacked, labels)), run_time=0.5)

        # --- [C] монотонность ---------------------------------------------------------------
        ax2 = make_axes(y_range=(0, 4, 1), width=7, height=4, font_size=20).shift(DOWN * 0.5 + LEFT * 1.5)
        q_phi = [(0, 0.3, 1), (0.3, 0.7, 2), (0.7, 1, 1.5)]
        q_psi = [(0, 0.5, 2.5), (0.5, 1, 3)]
        m_phi = step_blocks(ax2, q_phi)
        m_psi = step_graph(ax2, q_psi, color=C_FUNC)
        mono = MathTex(r"\int \varphi", r"\le", r"\int \psi", font_size=50).move_to(RIGHT * 4.6 + UP * 0.5)
        mono[0].set_color(C_SIMPLE)
        mono[2].set_color(C_FUNC)
        with self.say("C") as t:
            self.play(Transform(title, ru("Монотонность", font_size=40).to_edge(UP, buff=0.3)), Create(ax2), run_time=0.8)
            self.play(FadeIn(m_phi), Create(m_psi), run_time=1)
            self.play(Write(mono), run_time=fit(t, 1, 0.8))

        self.play(FadeOut(VGroup(m_phi, m_psi, mono, ax2)), run_time=0.5)

        # --- [D] модуль интеграла -----------------------------------------------------------
        ax3 = make_axes(y_range=(-2, 2, 1), width=7, height=4.4, font_size=20).shift(DOWN * 0.4 + LEFT * 1.5)
        r_phi = [(0, 0.3, 1.5), (0.3, 0.6, -1), (0.6, 0.8, 2), (0.8, 1, -1.5)]
        pos = VGroup(*(block(ax3, a, b, v) for a, b, v in r_phi if v > 0))
        neg = VGroup(*(block(ax3, a, b, v, color=C_BAD, opacity=0.6) for a, b, v in r_phi if v < 0))
        minus = VGroup(*(MathTex("-", color=WHITE, font_size=48).move_to(n) for n in neg))
        absf = MathTex(r"\left| \int \varphi \right|", r"\le", r"\int |\varphi|", font_size=50).move_to(RIGHT * 4.6 + UP * 0.5)
        zero_y = ax3.c2p(0, 0)
        with self.say("D") as t:
            self.play(Transform(title, ru("Модуль", font_size=40).to_edge(UP, buff=0.3)), Create(ax3), run_time=0.8)
            self.play(FadeIn(pos), FadeIn(neg), FadeIn(minus), run_time=1)
            self.play(Write(absf), run_time=1.2)
            self.play(FadeOut(minus), *(Rotate(n, PI, axis=RIGHT, about_point=np.array([n.get_center()[0], zero_y[1], 0])) for n in neg),
                      run_time=1.5)
            self.play(neg.animate.set_color(C_SIMPLE).set_fill(C_SIMPLE, SIMPLE_OPACITY), run_time=fit(t, 0.5, 0.6))

        self.play(FadeOut(VGroup(pos, neg, absf, ax3)), run_time=0.5)

        # --- [E] абсолютная непрерывность ----------------------------------------------------
        ax4 = make_axes(y_range=(0, 4, 1), width=7, height=4.2, font_size=20).shift(DOWN * 0.5 + LEFT * 1.5)
        s_phi = [(0, 0.25, 2), (0.25, 0.5, 3), (0.5, 0.8, 1.5), (0.8, 1, 2.5)]
        s_blocks = step_blocks(ax4, s_phi)
        M_line = DashedLine(ax4.c2p(0, 3.5), ax4.c2p(1, 3.5), color=WHITE, stroke_width=2)
        M_lab = MathTex("M", font_size=36).next_to(M_line, RIGHT, buff=0.1)
        small = axis_segment(ax4, 0.55, 0.65)
        d_lab = MathTex(r"\mu(E) = \delta", color=C_SET, font_size=30).next_to(small, DOWN, buff=0.45)
        box = block(ax4, 0.55, 0.65, 3.5, color=C_SET, opacity=0.15)
        bound = MathTex(r"\int_E |\varphi| \le M\delta < \varepsilon", font_size=42).move_to(RIGHT * 4.4 + UP * 0.9)
        cond = MathTex(r"\text{если } \delta < \tfrac{\varepsilon}{M}", font_size=40).next_to(bound, DOWN, buff=0.5)
        with self.say("E") as t:
            self.play(Transform(title, ru("Абсолютная непрерывность", font_size=40).to_edge(UP, buff=0.3)),
                      Create(ax4), FadeIn(s_blocks), run_time=1)
            self.play(Create(M_line), Write(M_lab), run_time=1)
            self.play(Create(small), FadeIn(d_lab), run_time=1)
            self.play(GrowFromEdge(box, DOWN), run_time=1)
            self.play(Write(bound), run_time=1.5)
            self.play(Write(cond), run_time=fit(t, 0.6, 1))

        self.end_pause()


class ThreeSequences(NarratedScene):
    """1.6 Три последовательности."""

    SCENE_ID = "1.6"

    def construct(self):
        question = MathTex(r"\int f \overset{?}{=} \lim_{n\to\infty} \int \varphi_n", font_size=46).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(question), run_time=2)

        n = ValueTracker(1)
        k = lambda: max(int(n.get_value()), 1)  # noqa: E731
        specs = [  # (высота как функция n, y_max, шаг подписи, подпись, площадь)
            (lambda m: 1, 1.2, 1, r"I_{[0, 1/n]}", lambda m: 1 / m),
            (lambda m: m, 5, 1, r"n \cdot I_{[0, 1/n]}", lambda m: 1),
            (lambda m: m * m, 20, 5, r"n^2 \cdot I_{[0, 1/n]}", lambda m: m),
        ]
        axes = VGroup(*(make_axes(y_range=(0, ym, st), width=3.7, height=3.2, font_size=18) for _, ym, st, _, _ in specs))
        axes.arrange(RIGHT, buff=0.9).shift(DOWN * 0.3)
        titles = VGroup(*(MathTex(s[3], font_size=34, color=C_BAD).next_to(a, UP, buff=0.35) for s, a in zip(specs, axes)))
        figures = VGroup(*(
            always_redraw(lambda a=a, s=s: clipped_tower(a, s[0](k()), 1 / k(), s[1]))
            for a, s in zip(axes, specs)
        ))
        n_label = always_redraw(lambda: MathTex(f"n = {k()}", font_size=40).to_corner(UR, buff=0.4).shift(DOWN * 0.8))

        with self.say("A"):
            self.play(question.animate.scale(0.75).to_corner(UL, buff=0.3), run_time=0.8)
            self.play(Create(axes), Write(titles), run_time=1.5)
            self.play(FadeIn(figures), FadeIn(n_label), run_time=1)

        x0 = ValueTracker(0.3)
        probe = always_redraw(lambda: VGroup(*(
            DashedLine(a.c2p(x0.get_value(), 0), a.c2p(x0.get_value(), s[1]), color=C_SET, stroke_width=2)
            for a, s in zip(axes, specs)
        )))
        dots = always_redraw(lambda: VGroup(*(
            Dot(a.c2p(x0.get_value(), min(s[0](k()), s[1]) if x0.get_value() <= 1 / k() else 0), color=C_SET, radius=0.07)
            for a, s in zip(axes, specs)
        )))
        with self.say("B") as t:
            self.play(Create(probe), FadeIn(dots), run_time=1)
            step = max((t.get_remaining_duration() - 1.5) / 3, 0.8)
            for m in (2, 3, 4):
                self.play(n.animate.set_value(m), run_time=0.3, rate_func=linear)
                if m == 4:
                    self.play(*(Flash(a.c2p(0.3, 0), color=C_SET) for a in axes), run_time=0.8)
                self.wait(max(step - 0.3, 0.2))

        conv = ru(r"$f_n \to 0$ почти всюду", font_size=34, color=C_SET).next_to(axes, DOWN, buff=0.5)
        with self.say("C") as t:
            self.play(x0.animate.set_value(0.05), run_time=0.8)
            self.play(n.animate.set_value(30), run_time=max(t.get_remaining_duration() - 2.2, 2), rate_func=linear)
            self.play(Write(conv), run_time=1)

        counters = VGroup(*(
            always_redraw(lambda a=a, s=s: VGroup(
                MathTex(r"\int =", font_size=34),
                DecimalNumber(s[4](k()), num_decimal_places=3, font_size=34),
            ).arrange(RIGHT, buff=0.15).next_to(a, DOWN, buff=0.45))
            for a, s in zip(axes, specs)
        ))
        with self.say("D") as t:
            self.play(FadeOut(conv), FadeOut(probe), FadeOut(dots), run_time=0.5)
            self.play(n.animate.set_value(1), run_time=0.6)
            self.play(FadeIn(counters), run_time=0.6)
            self.play(n.animate.set_value(30), run_time=max(t.get_remaining_duration() - 0.5, 3), rate_func=linear)

        frames = VGroup(*(SurroundingRectangle(c, color=col, buff=0.12) for c, col in zip(counters, (GREEN, YELLOW, RED))))
        verdict = MathTex(r"\text{сходимость п.в.} \not\Rightarrow \text{сходимость интегралов}", font_size=38)
        verdict.to_edge(UP, buff=0.35)
        with self.say("E") as t:
            self.play(Create(frames), FadeOut(question), run_time=1)
            self.play(Write(verdict), run_time=fit(t, 0.7, 1))

        self.end_pause()


class MeanDistance(NarratedScene):
    """1.7 Расстояние в среднем."""

    SCENE_ID = "1.7"

    def construct(self):
        ax = make_axes(y_range=(0, 4, 1), width=7, height=4.2, font_size=20).shift(DOWN * 0.4 + LEFT * 2.2)
        p_phi = [(0, 0.3, 1), (0.3, 0.6, 2.5), (0.6, 1, 1.5)]
        p_psi = [(0, 0.45, 2), (0.45, 0.8, 1), (0.8, 1, 3)]
        g_phi = step_graph(ax, p_phi, color=C_SIMPLE)
        g_psi = step_graph(ax, p_psi, color=C_FUNC)
        labs = VGroup(MathTex(r"\varphi", color=C_SIMPLE, font_size=36).next_to(ax.c2p(0.15, 1), UP, buff=0.1),
                      MathTex(r"\psi", color=C_FUNC, font_size=36).next_to(ax.c2p(0.9, 3), UP, buff=0.1))
        with self.say("0"):
            self.play(Create(ax), Create(g_phi), Create(g_psi), FadeIn(labs), run_time=2)

        gold = gold_between(ax, p_phi, p_psi)
        rho = MathTex(r"\rho(\varphi, \psi) = \int |\varphi - \psi|", font_size=42).move_to(RIGHT * 3.9 + UP * 2.2)
        with self.say("A") as t:
            self.play(FadeIn(gold), run_time=1.2)
            self.play(Write(rho), run_time=fit(t, 0.6, 1))

        hole = Circle(radius=0.07, color=C_FUNC, stroke_width=3).move_to(ax.c2p(0.6, 1))
        moved = Dot(ax.c2p(0.6, 3.5), color=C_FUNC, radius=0.07)
        zero = MathTex(r"\rho = 0 \iff \varphi = \psi \text{ п.в.}", font_size=36).next_to(rho, DOWN, buff=0.5)
        tri_pts = [RIGHT * 2.6 + DOWN * 1.9, RIGHT * 5.2 + DOWN * 1.9, RIGHT * 3.9 + DOWN * 0.6]
        tri = VGroup(*(Dot(p, radius=0.07) for p in tri_pts),
                     Polygon(*tri_pts, color=GREY_B, stroke_width=2))
        tri_labels = VGroup(MathTex(r"\varphi", font_size=32).next_to(tri_pts[0], DL, buff=0.1),
                            MathTex(r"\chi", font_size=32).next_to(tri_pts[1], DR, buff=0.1),
                            MathTex(r"\psi", font_size=32).next_to(tri_pts[2], UP, buff=0.1))
        triangle_ineq = MathTex(r"\rho(\varphi,\chi) \le \rho(\varphi,\psi) + \rho(\psi,\chi)", font_size=32)
        triangle_ineq.next_to(VGroup(tri), DOWN, buff=0.3)
        with self.say("B") as t:
            self.play(FadeIn(hole), FadeIn(moved), run_time=0.8)
            self.play(Indicate(gold, scale_factor=1.0), Write(zero), run_time=1.5)
            self.play(FadeOut(hole), FadeOut(moved), Create(tri), FadeIn(tri_labels), run_time=1)
            self.play(Write(triangle_ineq), run_time=fit(t, 0.8, 0.8))

        defs = VGroup(
            MathTex(r"\rho(\varphi_n, \varphi) \to 0", r"\quad \text{сходимость в среднем}", font_size=38),
            MathTex(r"\rho(\varphi_n, \varphi_m) \to 0", r"\quad \text{фундаментальность}", font_size=38),
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(UP * 0.3)
        cauchy = ru("как Коши", font_size=34, color=C_SET).next_to(defs[1], DOWN, buff=0.4).align_to(defs[1][1], LEFT)
        with self.say("C") as t:
            self.play(FadeOut(VGroup(ax, g_phi, g_psi, labs, gold, rho, zero, tri, tri_labels, triangle_ineq)), run_time=0.8)
            self.play(Write(defs[0]), run_time=1.5)
            self.play(Write(defs[1]), run_time=1.5)
            self.play(FadeIn(cauchy, shift=0.2 * UP), run_time=fit(t, 0.5, 0.6))

        # --- [D] полоски ---------------------------------------------------------------------
        ax2 = make_axes(y_range=(0, 1.5, 0.5), width=9, height=3.6, font_size=20).shift(DOWN * 0.6)
        pair = [4, 8]

        def strips_pic():
            n_, m_ = pair
            pn, pm = [(0, 1 / n_, 1)], [(0, 1 / m_, 1)]
            return VGroup(
                block(ax2, 0, 1 / n_, 1, color=C_BAD, opacity=0.25),
                block(ax2, 0, 1 / m_, 1, color=C_BAD, opacity=0.45),
                gold_between(ax2, pn, pm, opacity=0.8),
            )

        pic = strips_pic()
        counter = always_redraw(lambda: MathTex(
            r"\rho(S_{%d}, S_{%d}) = \tfrac1{%d} - \tfrac1{%d} = %s" % (pair[0], pair[1], pair[0], pair[1],
                                                                       f"{1 / pair[0] - 1 / pair[1]:.4f}".replace(".", "{,}")),
            font_size=36).to_edge(UP, buff=0.4))
        brace = Brace(pic[2], DOWN, buff=0.45, color=C_DIST)
        brace_lab = MathTex(r"\tfrac1n - \tfrac1m", font_size=30, color=C_DIST).next_to(brace, DOWN, buff=0.1)
        with self.say("D") as t:
            self.play(FadeOut(VGroup(defs, cauchy)), run_time=0.5)
            self.play(Create(ax2), FadeIn(pic), FadeIn(counter), run_time=1)
            self.play(GrowFromCenter(brace), FadeIn(brace_lab), run_time=0.8)
            self.play(FadeOut(brace), FadeOut(brace_lab), run_time=0.4)
            step = max((t.get_remaining_duration() - 0.2) / 2, 0.8)
            for nm in ((8, 16), (16, 32)):
                pair[:] = nm
                self.play(Transform(pic, strips_pic()), run_time=step * 0.6)
                self.wait(step * 0.4)

        # --- [E] башни -----------------------------------------------------------------------
        ax3 = make_axes(y_range=(0, 16, 4), width=9, height=4.6, font_size=20).shift(DOWN * 0.5)
        m = ValueTracker(16)
        nT = 4

        def towers_pic():
            mm = m.get_value()
            pn, pm = [(0, 1 / nT, nT)], [(0, 1 / mm, mm)]
            return VGroup(
                block(ax3, 0, 1 / nT, nT, color=C_BAD, opacity=0.25),
                clipped_tower(ax3, mm, 1 / mm, 16, opacity=0.4),
                gold_between(ax3, pn, [(0, 1 / mm, min(mm, 16))], opacity=0.8),
            )

        tpic = always_redraw(towers_pic)
        parts = MathTex(r"0{,}75 + 0{,}75 = 1{,}5", font_size=38).to_corner(UR, buff=0.4).shift(DOWN * 0.9)
        general = MathTex(r"\rho(T_n, T_m) = 2\left(1 - \tfrac{n}{m}\right)", font_size=38).to_edge(UP, buff=0.3)
        tcounter = always_redraw(lambda: VGroup(
            MathTex(r"\rho(T_4, T_{%d}) =" % int(m.get_value()), font_size=34),
            DecimalNumber(2 * (1 - nT / m.get_value()), num_decimal_places=3, font_size=34),
        ).arrange(RIGHT, buff=0.15).to_corner(UR, buff=0.4).shift(DOWN * 0.9))
        needles = ru(r"иглы: $\rho(N_n, N_m)$ ещё больше --- тем более", font_size=30, color=C_BAD).to_edge(DOWN, buff=0.25)
        with self.say("E") as t:
            self.play(FadeOut(VGroup(ax2, pic, counter)), run_time=0.5)
            self.play(Create(ax3), FadeIn(tpic), run_time=1)
            self.play(Write(parts), run_time=1)
            self.play(Write(general), run_time=1)
            self.play(FadeOut(parts), FadeIn(tcounter), run_time=0.5)
            self.play(m.animate.set_value(1000), run_time=max(t.get_remaining_duration() - 2.2, 2),
                      rate_func=rate_functions.ease_in_quad)
            self.play(FadeIn(needles), run_time=0.8)

        self.end_pause()


class TwoLemmas(NarratedScene):
    """1.8 Две леммы."""

    SCENE_ID = "1.8"

    def construct(self):
        title = ru(r"$\varphi_n$ простые, фундаментальны в среднем", font_size=40).to_edge(UP, buff=0.3)
        with self.say("0"):
            self.play(Write(title), run_time=1.8)

        line = NumberLine(x_range=[0, 3, 0.5], length=11, include_numbers=True, font_size=22).shift(DOWN * 0.5)
        rng = np.random.default_rng(3)
        values = [1.7 + 1.1 * (-0.72) ** k * (0.6 + 0.4 * rng.random()) for k in range(1, 21)]
        pts = VGroup(*(Dot(line.n2p(v), radius=0.06, color=C_SIMPLE) for v in values))
        lemma1 = MathTex(r"\left| \int \varphi_n - \int \varphi_m \right| \le \int |\varphi_n - \varphi_m| = \rho(\varphi_n, \varphi_m) \to 0",
                         font_size=36).next_to(line, UP, buff=1.2)
        lim = MathTex(r"\exists \lim \int \varphi_n", font_size=40, color=C_SET).next_to(line, DOWN, buff=0.9)
        with self.say("A") as t:
            self.play(Create(line), run_time=0.8)
            self.play(LaggedStart(*(FadeIn(p, scale=2) for p in pts), lag_ratio=0.35), run_time=min(5, fit(t, 0.5, 3)))
            self.play(Write(lemma1), run_time=2)
            self.play(Write(lim), run_time=fit(t, 1, 0.8))

        # --- [B] пять маленьких осей ---------------------------------------------------------
        rows = VGroup()
        brace_list = VGroup()
        deltas = [0.22, 0.12, 0.3, 0.08, 0.18]
        for i in range(5):
            a = make_axes(y_range=(0, 2, 2), width=7, height=0.9, with_numbers=False)
            pieces = [(0, 0.3, 0.6 + 0.2 * i % 1.4), (0.3, 0.65, 1.4 - 0.15 * i), (0.65, 1, 0.8 + 0.1 * i)]
            g = step_blocks(a, pieces, stroke_width=1)
            lab = MathTex(rf"\varphi_{i + 1}", font_size=28, color=C_SIMPLE).next_to(a, LEFT, buff=0.2)
            rows.add(VGroup(a, g, lab))
        rows.arrange(DOWN, buff=0.18).shift(DOWN * 0.45 + LEFT * 1.6)
        for i, r in enumerate(rows):
            a = r[0]
            seg = Line(a.c2p(0.45, 0), a.c2p(0.45 + deltas[i], 0))
            br = Brace(seg, UP, buff=0.02, color=C_SET).stretch_to_fit_height(0.15)
            br_lab = MathTex(rf"\delta_{i + 1}", font_size=24, color=C_SET).next_to(br, RIGHT, buff=0.1)
            br.move_to(a.c2p(0.45 + deltas[i] / 2, 1.9), aligned_edge=DOWN)
            br_lab.next_to(br, RIGHT, buff=0.08)
            brace_list.add(VGroup(br, br_lab))
        common_band = Rectangle(width=rows[0][0].x_length * 0.08, height=rows.height + 0.2, color=C_SET,
                                fill_color=C_SET, fill_opacity=0.15, stroke_width=2)
        common_band.move_to(np.array([rows[0][0].c2p(0.49, 0)[0], rows.get_center()[1], 0]))
        common_lab = MathTex(r"\delta", font_size=36, color=C_SET).next_to(common_band, UP, buff=0.1)
        eq_caption = ru("равностепенная абсолютная непрерывность", font_size=32, color=C_SET).next_to(rows, RIGHT, buff=0.3)
        eq_caption.scale_to_fit_width(min(eq_caption.width, 4.2)).to_edge(RIGHT, buff=0.2)

        with self.say("B") as t:
            self.play(FadeOut(VGroup(line, pts, lemma1, lim)), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(r, shift=0.2 * UP) for r in rows), lag_ratio=0.15), run_time=1.5)
            self.play(LaggedStart(*(GrowFromCenter(b) for b in brace_list), lag_ratio=0.15), run_time=1.5)
            self.wait(max(t.get_remaining_duration() - 3.5, 0.3))
            self.play(ReplacementTransform(brace_list, VGroup(common_band, common_lab)), run_time=1.5)
            self.play(FadeIn(eq_caption), run_time=fit(t, 1, 0.6))

        gold = SurroundingRectangle(rows[2:], color=C_DIST, buff=0.08)
        gold_lab = MathTex(r"n > N:\ \rho(\varphi_n, \varphi_N) < \varepsilon", font_size=30, color=C_DIST)
        gold_lab.next_to(gold, RIGHT, buff=0.2).shift(DOWN * 0.3).to_edge(RIGHT, buff=0.2)
        mins = MathTex(r"\delta = \min(\delta_1, \dots, \delta_N, \delta')", font_size=30, color=C_SET).next_to(gold_lab, DOWN, buff=0.4).align_to(gold_lab, LEFT)
        with self.say("C") as t:
            self.play(FadeOut(eq_caption), Create(gold), Write(gold_lab), run_time=1.5)
            self.play(Indicate(rows[:2], color=C_SET), run_time=1)
            self.play(Write(mins), run_time=fit(t, 0.7, 1))

        self.end_pause()


class LebesgueDefinition(NarratedScene):
    """1.9 Определение интеграла Лебега."""

    SCENE_ID = "1.9"

    def construct(self):
        f = lambda x: 0.65 + 0.3 * np.sin(2 * np.pi * x) + 0.45 * x * x  # noqa: E731
        xs = np.linspace(0, 1, 20001)
        int_f = float(np.trapezoid([f(x) for x in xs], xs))

        with self.say("0"):
            self.wait(0.5)

        definition = theorem_card(
            r"$\exists$ простые $\varphi_n$:\\ фундаментальны в среднем,\\ $\varphi_n \to f$ п.в.",
            r"$f$ интегрируема,\\ $\displaystyle\int f := \lim_{n\to\infty} \int \varphi_n$",
            title="Интеграл Лебега", width=11, font_size=34,
        ).move_to(UP * 0.3)
        lemma_tag = ru("лемма 1: предел существует", font_size=28, color=C_SET).to_corner(DR, buff=0.5)
        with self.say("A") as t:
            self.play(FadeIn(definition, shift=0.2 * UP), run_time=1.5)
            self.wait(max(t.get_remaining_duration() - 3, 0.3))
            arrow = Arrow(lemma_tag.get_top(), definition[1][1][1].get_bottom() + DOWN * 0.1, color=C_SET, buff=0.1)
            self.play(FadeIn(lemma_tag), GrowArrow(arrow), run_time=1.5)

        ax = make_axes(y_range=(0, 1.5, 0.5), width=8, height=4.5, font_size=20).shift(DOWN * 0.6 + LEFT * 2)
        graph = ax.plot(f, color=C_FUNC, stroke_width=4)
        n = ValueTracker(1)
        k = lambda: int(round(n.get_value()))  # noqa: E731
        levels = always_redraw(lambda: VGroup(*(
            DashedLine(ax.c2p(0, j / 2 ** k()), ax.c2p(1, j / 2 ** k()), color=GREY_B,
                       stroke_width=1.5 if k() < 4 else 0.6, dash_length=0.06)
            for j in range(1, int(1.5 * 2 ** k()) + 1)
        )))
        steps = always_redraw(lambda: dyadic_steps(ax, f, k(), stroke_width=1.5 if k() < 3 else 0))

        def phi_int(m):
            return float(np.mean([np.floor(f(x) * 2 ** m) / 2 ** m for x in xs]))

        counters = always_redraw(lambda: VGroup(
            MathTex(r"n = %d" % k(), font_size=34),
            VGroup(MathTex(r"\int \varphi_n =", font_size=34, color=C_SIMPLE),
                   DecimalNumber(phi_int(k()), num_decimal_places=4, font_size=34)).arrange(RIGHT, buff=0.15),
            VGroup(MathTex(r"\int f =", font_size=34, color=C_FUNC),
                   DecimalNumber(int_f, num_decimal_places=4, font_size=34)).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).to_edge(RIGHT, buff=0.4).shift(UP * 0.8))
        formula = MathTex(r"\varphi_n = \frac{\lfloor 2^n f \rfloor}{2^n}", font_size=36, color=C_SIMPLE).to_corner(UL, buff=0.4)

        with self.say("B") as t:
            self.play(FadeOut(definition), FadeOut(arrow), lemma_tag.animate.scale(0.8).to_corner(UR, buff=0.3), run_time=1)
            self.play(Create(ax), Create(graph), run_time=1.5)
            self.play(Create(levels), run_time=1)
            self.play(FadeIn(steps), Write(formula), run_time=fit(t, 0.6, 1))

        with self.say("C") as t:
            self.play(FadeIn(counters), run_time=0.6)
            per = max((t.get_remaining_duration() - 0.3) / 5, 0.6)
            for m in range(2, 7):
                self.play(n.animate.set_value(m), run_time=per * 0.5)
                self.wait(per * 0.5)

        # --- [D] Егоров ----------------------------------------------------------------------
        bad = (0.62, 0.7)
        edges = np.linspace(0, 1, 65)
        psi = step_graph(ax, [(a, b, min(f(x) for x in np.linspace(a, b, 20))) for a, b in zip(edges[:-1], edges[1:])],
                         color=C_LOWER, stroke_width=3)
        eps = 0.08
        tube_l = ax.plot(lambda x: f(x) - eps, x_range=[0, bad[0]], color=WHITE, stroke_width=1.5)
        tube_r = ax.plot(lambda x: f(x) - eps, x_range=[bad[1], 1], color=WHITE, stroke_width=1.5)
        tube_l2 = ax.plot(lambda x: f(x) + eps, x_range=[0, bad[0]], color=WHITE, stroke_width=1.5)
        tube_r2 = ax.plot(lambda x: f(x) + eps, x_range=[bad[1], 1], color=WHITE, stroke_width=1.5)
        tube = VGroup(tube_l, tube_r, tube_l2, tube_r2).set_stroke(opacity=0.8)
        bad_seg = axis_segment(ax, *bad)
        egorov = ru("Егоров", font_size=36, color=C_SET).next_to(ax, DOWN, buff=0.4)
        psi_lab = MathTex(r"\psi_n", color=C_LOWER, font_size=34).next_to(counters, DOWN, buff=0.4).align_to(counters, LEFT)
        with self.say("D") as t:
            self.play(FadeOut(levels), run_time=0.4)
            self.play(Create(psi), FadeIn(psi_lab), run_time=1.5)
            self.play(Create(bad_seg), run_time=0.8)
            self.play(Create(tube), FadeIn(egorov), run_time=fit(t, 0.6, 1))

        hatch = block(ax, bad[0], bad[1], 1.5, color=C_SET, opacity=0.25)
        small_lab = MathTex(r"< \varepsilon \text{ по лемме 2}", font_size=30, color=C_SET).next_to(ax.c2p(0.66, 1.5), UP, buff=0.1)
        final = MathTex(r"\lim \int \varphi_n = \lim \int \psi_n", font_size=40).next_to(psi_lab, DOWN, buff=0.8).to_edge(RIGHT, buff=0.3)
        with self.say("E") as t:
            self.play(Indicate(bad_seg, scale_factor=1.3), FadeIn(hatch), Write(small_lab), run_time=1.5)
            self.play(FadeOut(egorov), Write(final), run_time=fit(t, 0.8, 1))

        self.end_pause()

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

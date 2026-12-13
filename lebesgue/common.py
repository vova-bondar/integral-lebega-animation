from math import gcd

import numpy as np
from manim import (
    BLUE,
    BLUE_B,
    DL,
    DOWN,
    DR,
    GOLD,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    PINK,
    PURPLE,
    RED,
    RIGHT,
    TEAL,
    UL,
    UP,
    UR,
    WHITE,
    YELLOW,
    Arrow,
    Axes,
    DecimalNumber,
    Dot,
    Line,
    MathTex,
    Polygon,
    RoundedRectangle,
    Tex,
    TexTemplate,
    VGroup,
    VMobject,
    config,
)

russian = TexTemplate(
    preamble=r"""
\usepackage[T2A]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[russian]{babel}
\usepackage{amsmath}
\usepackage{amssymb}
"""
)
config.tex_template = russian
Tex.set_default(tex_template=russian)
MathTex.set_default(tex_template=russian)

C_FUNC = BLUE
C_SET = YELLOW
C_SIMPLE = TEAL
C_BAD = RED
C_MAJORANT = GREEN
C_LOWER = PURPLE
C_UPPER = ORANGE
C_DIST = GOLD
C_POS = BLUE_B
C_NEG = PINK
SIMPLE_OPACITY = 0.6


def ru(text, **kwargs):
    kwargs.setdefault("font_size", 36)
    return Tex(text, **kwargs)


def remaining(t, share=1.0, at_least=0.5):
    return max(t.get_remaining_duration() * share - 0.1, at_least)


def decimals(step):
    if float(step).is_integer():
        return 0
    return min(len(str(step).rstrip("0").split(".")[1]), 2)


def make_axes(x_range=(0, 1, 0.25), y_range=(0, 2, 0.5), width=11.0, height=5.0, with_numbers=True, font_size=24):
    axes = Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=width,
        y_length=height,
        tips=False,
        axis_config={"color": GREY_B, "stroke_width": 2},
    )
    if with_numbers:
        axes.x_axis.add_numbers(font_size=font_size, num_decimal_places=decimals(x_range[2]))
        axes.y_axis.add_numbers(font_size=font_size, num_decimal_places=decimals(y_range[2]))
    return axes


def block(axes, x0, x1, height, color=C_SIMPLE, opacity=SIMPLE_OPACITY, stroke_width=2, y0=0.0):
    corners = [axes.c2p(x0, y0), axes.c2p(x1, y0), axes.c2p(x1, height), axes.c2p(x0, height)]
    return Polygon(*corners, color=color, fill_color=color, fill_opacity=opacity, stroke_width=stroke_width)


def step_blocks(axes, pieces, color=C_SIMPLE, opacity=SIMPLE_OPACITY, stroke_width=2):
    return VGroup(*(block(axes, a, b, v, color, opacity, stroke_width) for a, b, v in pieces if b > a))


def step_graph(axes, pieces, color=C_FUNC, stroke_width=4):
    return VGroup(*(Line(axes.c2p(a, v), axes.c2p(b, v), color=color, stroke_width=stroke_width) for a, b, v in pieces))


def step_value(pieces, x):
    for a, b, v in pieces:
        if a <= x < b or x == b == pieces[-1][1]:
            return v
    return 0.0


def step_area(pieces):
    return sum((b - a) * v for a, b, v in pieces)


def gold_between(axes, f_pieces, g_pieces, opacity=0.5):
    cuts = sorted({x for a, b, _ in f_pieces + g_pieces for x in (a, b)})
    gold = VGroup()
    for a, b in zip(cuts, cuts[1:]):
        u = step_value(f_pieces, (a + b) / 2)
        v = step_value(g_pieces, (a + b) / 2)
        if abs(u - v) > 1e-9:
            gold.add(block(axes, a, b, max(u, v), color=C_DIST, opacity=opacity, stroke_width=0, y0=min(u, v)))
    return gold


def axis_segment(axes, x0, x1, color=C_SET, stroke_width=8):
    return Line(axes.c2p(x0, 0), axes.c2p(x1, 0), color=color, stroke_width=stroke_width)


def level_set(f, y, a=0.0, b=1.0, samples=4001):
    intervals = []
    start = prev = None
    for x in np.linspace(a, b, samples):
        if f(x) >= y:
            if start is None:
                start = x
        elif start is not None:
            intervals.append((start, prev))
            start = None
        prev = x
    if start is not None:
        intervals.append((start, b))
    return intervals


def darboux_steps(axes, f, parts, mode="inf", opacity=0.35, stroke_width=2):
    edges = np.linspace(0, 1, parts + 1)
    pick = min if mode == "inf" else max
    pieces = [(a, b, pick(f(x) for x in np.linspace(a, b, 50))) for a, b in zip(edges, edges[1:])]
    color = C_LOWER if mode == "inf" else C_UPPER
    return step_blocks(axes, pieces, color=color, opacity=opacity, stroke_width=stroke_width)


def dyadic_steps(axes, f, n, samples=400, **style):
    xs = np.linspace(0, 1, samples + 1)
    pieces = []
    for a, b in zip(xs, xs[1:]):
        v = np.floor(f((a + b) / 2) * 2**n) / 2**n
        if pieces and pieces[-1][2] == v:
            pieces[-1] = (pieces[-1][0], b, v)
        else:
            pieces.append((a, b, v))
    return step_blocks(axes, pieces, **style)


def lebesgue_bands(axes, f, levels, color=C_FUNC, opacity=0.5, stroke_width=1.5):
    bands = VGroup()
    floor = 0.0
    for y in levels:
        bands.add(VGroup(*(
            block(axes, a, b, y, color=color, opacity=opacity, stroke_width=stroke_width, y0=floor)
            for a, b in level_set(f, y)
        )))
        floor = y
    return bands


def strip(axes, n, opacity=0.6, **style):
    return block(axes, 0, 1 / n, 1, color=C_BAD, opacity=opacity, **style)


def tower(axes, n, opacity=0.6, **style):
    return block(axes, 0, 1 / n, n, color=C_BAD, opacity=opacity, **style)


def clipped_tower(axes, height, width, y_max, opacity=0.6):
    group = VGroup(block(axes, 0, width, min(height, y_max), color=C_BAD, opacity=opacity))
    if height > y_max:
        top = axes.c2p(width / 2, y_max)
        arrow = Arrow(top, top + UP * 0.45, buff=0, color=C_BAD, stroke_width=4, max_tip_length_to_length_ratio=0.4)
        label = DecimalNumber(height, num_decimal_places=0, font_size=24, color=C_BAD).next_to(arrow, RIGHT, buff=0.05)
        group.add(arrow, label)
    return group


def dirichlet_picture(axes, q_max=40, dot_radius=0.018):
    xs = {0.0, 1.0} | {p / q for q in range(2, q_max + 1) for p in range(1, q) if gcd(p, q) == 1}
    dots = VGroup(*(Dot(axes.c2p(x, 1), radius=dot_radius, color=C_FUNC) for x in sorted(xs)))
    zero_line = Line(axes.c2p(0, 0), axes.c2p(1, 0), color=C_FUNC, stroke_width=5)
    return VGroup(dots, zero_line)


def theorem_card(conditions, conclusion, title=None, width=12.0, font_size=32):
    body = VGroup(
        Tex(conditions, font_size=font_size),
        MathTex(r"\Longrightarrow", font_size=font_size * 1.4),
        Tex(conclusion, font_size=font_size),
    ).arrange(RIGHT, buff=0.5)
    if body.width > width - 0.8:
        body.scale_to_fit_width(width - 0.8)
    content = VGroup(body)
    if title:
        content.add_to_back(Tex(r"\textbf{" + title + "}", font_size=font_size * 1.1))
    content.arrange(DOWN, buff=0.35)
    frame = RoundedRectangle(corner_radius=0.25, width=max(content.width + 0.8, 4), height=content.height + 0.7,
                             color=WHITE, stroke_width=2)
    content.move_to(frame)
    return VGroup(frame, content)


def card(title, icon=None, width=3.8, height=3.2):
    frame = RoundedRectangle(corner_radius=0.25, width=width, height=height, color=GREY_B)
    label = Tex(title, font_size=30)
    if label.width > width - 0.4:
        label.scale_to_fit_width(width - 0.4)
    inside = VGroup()
    if icon is not None:
        icon = icon.copy().scale_to_fit_height(height * 0.5)
        if icon.width > width - 0.6:
            icon.scale_to_fit_width(width - 0.6)
        inside.add(icon)
    inside.add(label).arrange(DOWN, buff=0.3).move_to(frame)
    return VGroup(frame, inside)


def check_mark(size=0.5):
    mark = VMobject(color=GREEN, stroke_width=8)
    mark.set_points_as_corners([LEFT * 0.5 + UP * 0.05, DOWN * 0.45 + LEFT * 0.1, RIGHT * 0.55 + UP * 0.6])
    return mark.scale_to_fit_width(size)


def cross_mark(size=0.5):
    return VGroup(
        Line(UL * 0.5, DR * 0.5, color=RED, stroke_width=8),
        Line(UR * 0.5, DL * 0.5, color=RED, stroke_width=8),
    ).scale_to_fit_width(size)


def demo_f(x):
    return 1 + 0.5 * np.sin(2 * np.pi * x) + 0.3 * x


def small_axes(y_max=2.0):
    return Axes(
        x_range=[0, 1, 1], y_range=[0, y_max, y_max], x_length=3, y_length=2, tips=False,
        axis_config={"color": GREY_B, "stroke_width": 2, "include_ticks": False},
    )


def icon_layers():
    ax = small_axes()
    return VGroup(ax, lebesgue_bands(ax, demo_f, np.arange(0.25, 1.75, 0.25), opacity=0.45),
                  ax.plot(demo_f, color=C_FUNC, stroke_width=3))


def icon_sandwich():
    ax = small_axes()
    return VGroup(
        ax,
        darboux_steps(ax, demo_f, 6, "inf", opacity=0.3, stroke_width=1.5),
        darboux_steps(ax, demo_f, 6, "sup", opacity=0.0),
        ax.plot(demo_f, color=C_FUNC, stroke_width=3),
    )


def icon_tower():
    ax = small_axes(y_max=6)
    return VGroup(ax, tower(ax, 5, stroke_width=2))

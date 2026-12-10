"""Общие объекты ролика: цвета, LaTeX с кириллицей, оси, башни, счётчики, карточки.

Всё, что встречается больше чем в одной сцене, живёт здесь. Сцены импортируют
модуль целиком: ``from lebesgue.common import *``.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
from manim import (
    BLUE,
    BLUE_B,
    DOWN,
    GOLD,
    GREEN,
    GREY_B,
    LEFT,
    ORANGE,
    ORIGIN,
    PINK,
    PURPLE,
    RED,
    RIGHT,
    TEAL,
    DL,
    DR,
    UL,
    UP,
    UR,
    WHITE,
    YELLOW,
    Arrow,
    Axes,
    DashedLine,
    DecimalNumber,
    Line,
    MathTex,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Tex,
    TexTemplate,
    VGroup,
    VMobject,
    always_redraw,
    config,
)

# ---------------------------------------------------------------------------
# LaTeX с кириллицей. Шаблон ставится по умолчанию для Tex и MathTex,
# поэтому в любой формуле можно писать русские слова: MathTex(r"\text{п.в.}").
# ---------------------------------------------------------------------------

RUSSIAN_TEMPLATE = TexTemplate(
    preamble=r"""
\usepackage[T2A]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[russian]{babel}
\usepackage{amsmath}
\usepackage{amssymb}
"""
)
config.tex_template = RUSSIAN_TEMPLATE
Tex.set_default(tex_template=RUSSIAN_TEMPLATE)
MathTex.set_default(tex_template=RUSSIAN_TEMPLATE)

# ---------------------------------------------------------------------------
# Цвета. Каждый цвет закреплён за одним смыслом на весь ролик.
# ---------------------------------------------------------------------------

C_FUNC = BLUE  # исследуемая функция f
C_SET = YELLOW  # множества на оси и их мера
C_SIMPLE = TEAL  # простые функции, ступеньки
SIMPLE_OPACITY = 0.6
C_BAD = RED  # плохие последовательности: полоски, башни, иглы
C_MAJORANT = GREEN  # мажоранта F
C_LOWER = PURPLE  # inf, φ, огибающая Фату
C_UPPER = ORANGE  # sup, ψ, верхняя огибающая
C_DIST = GOLD  # расстояние в среднем, площадь между графиками
DIST_OPACITY = 0.5
C_COUNT = WHITE  # счётчики и итоговые числа
C_POS = BLUE_B  # f⁺
C_NEG = PINK  # f⁻


def ru(text: str, **kwargs) -> Tex:
    """Русская подпись через LaTeX. Формулы внутри — как обычно, в $...$."""
    kwargs.setdefault("font_size", 36)
    return Tex(text, **kwargs)


# ---------------------------------------------------------------------------
# Оси
# ---------------------------------------------------------------------------


def make_axes(
    x_range: Sequence[float] = (0, 1, 0.25),
    y_range: Sequence[float] = (0, 2, 0.5),
    width: float = 11.0,
    height: float = 5.0,
    with_numbers: bool = True,
    font_size: float = 24,
) -> Axes:
    """Оси для примеров на [0, 1]: почти во всю ширину кадра."""
    axes = Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=width,
        y_length=height,
        tips=False,
        axis_config={"color": GREY_B, "stroke_width": 2, "include_ticks": True},
    )
    if with_numbers:
        axes.x_axis.add_numbers(font_size=font_size, num_decimal_places=_decimals(x_range[2]))
        axes.y_axis.add_numbers(font_size=font_size, num_decimal_places=_decimals(y_range[2]))
    return axes


def _decimals(step: float) -> int:
    if float(step).is_integer():
        return 0
    return min(len(f"{step}".rstrip("0").split(".")[1]), 2)


# ---------------------------------------------------------------------------
# Ступеньки и прямоугольники на осях
# ---------------------------------------------------------------------------


def block(
    axes: Axes,
    x0: float,
    x1: float,
    height: float,
    color=C_SIMPLE,
    opacity: float = SIMPLE_OPACITY,
    stroke_width: float = 2,
    y0: float = 0.0,
) -> Polygon:
    """Прямоугольник [x0, x1] × [y0, height] в координатах осей."""
    pts = [axes.c2p(x0, y0), axes.c2p(x1, y0), axes.c2p(x1, height), axes.c2p(x0, height)]
    return Polygon(*pts, color=color, fill_color=color, fill_opacity=opacity, stroke_width=stroke_width)


def step_blocks(
    axes: Axes,
    pieces: Sequence[tuple[float, float, float]],
    color=C_SIMPLE,
    opacity: float = SIMPLE_OPACITY,
    stroke_width: float = 2,
) -> VGroup:
    """Простая функция как набор блоков: pieces = [(x0, x1, значение), ...]."""
    return VGroup(*(block(axes, a, b, v, color, opacity, stroke_width) for a, b, v in pieces if b > a))


def axis_segment(axes: Axes, x0: float, x1: float, color=C_SET, stroke_width: float = 8) -> Line:
    """Жёлтый отрезок множества прямо на оси x."""
    return Line(axes.c2p(x0, 0), axes.c2p(x1, 0), color=color, stroke_width=stroke_width)


def level_set(f: Callable[[float], float], y: float, a: float = 0.0, b: float = 1.0, n: int = 4001):
    """Множество {x ∈ [a, b] : f(x) ≥ y} как список отрезков (численно)."""
    xs = np.linspace(a, b, n)
    mask = np.array([f(x) >= y for x in xs])
    intervals = []
    start = None
    for x, m in zip(xs, mask):
        if m and start is None:
            start = x
        if not m and start is not None:
            intervals.append((start, prev))
            start = None
        prev = x
    if start is not None:
        intervals.append((start, xs[-1]))
    return intervals


def darboux_steps(axes: Axes, f, n_parts: int, mode: str = "inf", a: float = 0.0, b: float = 1.0, **kw) -> VGroup:
    """Нижние (inf) или верхние (sup) ступеньки Дарбу на n_parts равных кусках."""
    color = C_LOWER if mode == "inf" else C_UPPER
    edges = np.linspace(a, b, n_parts + 1)
    pieces = []
    for x0, x1 in zip(edges[:-1], edges[1:]):
        vals = [f(x) for x in np.linspace(x0, x1, 50)]
        pieces.append((x0, x1, min(vals) if mode == "inf" else max(vals)))
    kw.setdefault("opacity", 0.35)
    return step_blocks(axes, pieces, color=color, **kw)


def dyadic_steps(axes: Axes, f, n: int, a: float = 0.0, b: float = 1.0, samples: int = 400, **kw) -> VGroup:
    """Ступеньки φₙ = ⌊2ⁿ f⌋ / 2ⁿ (округление вниз до слоя толщины 2⁻ⁿ)."""
    xs = np.linspace(a, b, samples + 1)
    pieces = []
    for x0, x1 in zip(xs[:-1], xs[1:]):
        v = np.floor(f((x0 + x1) / 2) * 2**n) / 2**n
        if pieces and abs(pieces[-1][2] - v) < 1e-12:
            pieces[-1] = (pieces[-1][0], x1, v)
        else:
            pieces.append((x0, x1, v))
    return step_blocks(axes, pieces, **kw)


# ---------------------------------------------------------------------------
# Плохие последовательности: полоска, башня, игла
# ---------------------------------------------------------------------------


def strip(axes: Axes, n: float, **kw) -> Polygon:
    """Sₙ = I[0, 1/n]: низкая полоска высоты 1."""
    return block(axes, 0, 1 / n, 1, color=C_BAD, opacity=kw.pop("opacity", 0.6), **kw)


def tower(axes: Axes, n: float, **kw) -> Polygon:
    """Tₙ = n · I[0, 1/n]: площадь всегда 1."""
    return block(axes, 0, 1 / n, n, color=C_BAD, opacity=kw.pop("opacity", 0.6), **kw)


def needle(axes: Axes, n: float, **kw) -> Polygon:
    """Nₙ = n² · I[0, 1/n]: площадь n."""
    return block(axes, 0, 1 / n, n * n, color=C_BAD, opacity=kw.pop("opacity", 0.6), **kw)


def area_counter(
    value_fn: Callable[[], float],
    label: str = r"\int =",
    corner=UR,
    num_decimal_places: int = 3,
    font_size: float = 40,
    color=C_COUNT,
) -> VGroup:
    """Счётчик «∫ = 1.000» в углу кадра; обновляется каждый кадр через value_fn."""
    tex = MathTex(label, font_size=font_size, color=color)
    num = DecimalNumber(value_fn(), num_decimal_places=num_decimal_places, font_size=font_size, color=color)
    num.add_updater(lambda m: m.set_value(value_fn()))
    group = VGroup(tex, num)
    num.add_updater(lambda m: m.next_to(tex, RIGHT, buff=0.15))
    num.next_to(tex, RIGHT, buff=0.15)
    group.to_corner(corner)
    return group


# ---------------------------------------------------------------------------
# Карточка теоремы: слева условия, стрелка ⇒, справа вывод
# ---------------------------------------------------------------------------


def theorem_card(
    conditions: str,
    conclusion: str,
    title: str | None = None,
    width: float = 12.0,
    font_size: float = 32,
    color=WHITE,
) -> VGroup:
    left = Tex(conditions, font_size=font_size)
    arrow = MathTex(r"\Longrightarrow", font_size=font_size * 1.4)
    right = Tex(conclusion, font_size=font_size)
    body = VGroup(left, arrow, right).arrange(RIGHT, buff=0.5)
    if body.width > width - 0.8:
        body.scale_to_fit_width(width - 0.8)
    parts = [body]
    if title:
        head = Tex(r"\textbf{" + title + "}", font_size=font_size * 1.1)
        parts.insert(0, head)
    content = VGroup(*parts).arrange(DOWN, buff=0.35)
    frame = RoundedRectangle(
        corner_radius=0.25, width=max(content.width + 0.8, 4), height=content.height + 0.7, color=color
    )
    frame.set_stroke(width=2)
    content.move_to(frame)
    return VGroup(frame, content)


def card(title: str, icon: VMobject | None = None, width: float = 3.8, height: float = 3.2) -> VGroup:
    """Карточка с подписью и иконкой (для вступления и итога)."""
    frame = RoundedRectangle(corner_radius=0.25, width=width, height=height, color=GREY_B)
    label = Tex(title, font_size=30)
    if label.width > width - 0.4:
        label.scale_to_fit_width(width - 0.4)
    parts = VGroup()
    if icon is not None:
        icon = icon.copy()
        icon.scale_to_fit_height(height * 0.5)
        if icon.width > width - 0.6:
            icon.scale_to_fit_width(width - 0.6)
        parts.add(icon)
    parts.add(label)
    parts.arrange(DOWN, buff=0.3).move_to(frame)
    return VGroup(frame, parts)


# ---------------------------------------------------------------------------
# Иконки: уменьшенные копии объектов из сцен
# ---------------------------------------------------------------------------

DEMO_F = lambda x: 1 + 0.5 * np.sin(2 * np.pi * x) + 0.3 * x  # noqa: E731  функция из сцены 1.1


def _icon_axes(y_max: float = 2.0) -> Axes:
    return Axes(
        x_range=[0, 1, 1], y_range=[0, y_max, y_max], x_length=3, y_length=2, tips=False,
        axis_config={"color": GREY_B, "stroke_width": 2, "include_ticks": False},
    )


def icon_layers() -> VGroup:
    """График, нарезанный горизонтальными слоями (идея Лебега)."""
    ax = _icon_axes()
    graph = ax.plot(DEMO_F, color=C_FUNC, stroke_width=3)
    layers = lebesgue_bands(ax, DEMO_F, np.arange(0.25, 1.75, 0.25), opacity=0.45)
    return VGroup(ax, layers, graph)


def icon_sandwich() -> VGroup:
    """График, зажатый между нижними и верхними ступеньками."""
    ax = _icon_axes()
    graph = ax.plot(DEMO_F, color=C_FUNC, stroke_width=3)
    low = darboux_steps(ax, DEMO_F, 6, "inf", opacity=0.3, stroke_width=1.5)
    up = darboux_steps(ax, DEMO_F, 6, "sup", opacity=0.0, stroke_width=2)
    return VGroup(ax, low, up, graph)


def icon_tower() -> VGroup:
    """Красная башня Tₙ."""
    ax = _icon_axes(y_max=6)
    t = tower(ax, 5, stroke_width=2)
    return VGroup(ax, t)


def lebesgue_bands(
    axes: Axes, f, levels: Sequence[float], color=C_FUNC, opacity: float = 0.5, stroke_width: float = 1.5
) -> VGroup:
    """Горизонтальные полосы Лебега: над {f ≥ yₖ} полоса [yₖ₋₁, yₖ].

    levels — возрастающие уровни y₁ < y₂ < …; первая полоса начинается с нуля.
    Возвращает VGroup полос, по одной VGroup на уровень (каждая — набор кусков).
    """
    bands = VGroup()
    prev = 0.0
    for y in levels:
        pieces = VGroup(
            *(block(axes, a, b, y, color=color, opacity=opacity, stroke_width=stroke_width, y0=prev)
              for a, b in level_set(f, y))
        )
        bands.add(pieces)
        prev = y
    return bands





# ---------------------------------------------------------------------------
# Функция Дирихле
# ---------------------------------------------------------------------------


def rationals(q_max: int = 40) -> list[float]:
    """Рациональные p/q ∈ [0, 1] с q ≤ q_max, без повторов."""
    from math import gcd

    pts = {0.0, 1.0}
    for q in range(2, q_max + 1):
        for p in range(1, q):
            if gcd(p, q) == 1:
                pts.add(p / q)
    return sorted(pts)


def dirichlet_picture(axes: Axes, q_max: int = 40, dot_radius: float = 0.018) -> VGroup:
    """Функция Дирихле I(ℚ ∩ [0, 1]): точки p/q на уровне 1 и сплошная линия на нуле.

    Возвращает VGroup(dots, zero_line). Это картинка, а не вся функция:
    точки при q ≤ q_max изображают рациональные числа.
    """
    from manim import Dot

    dots = VGroup(*(Dot(axes.c2p(x, 1), radius=dot_radius, color=C_FUNC) for x in rationals(q_max)))
    zero_line = Line(axes.c2p(0, 0), axes.c2p(1, 0), color=C_FUNC, stroke_width=5)
    return VGroup(dots, zero_line)


# ---------------------------------------------------------------------------
# Ступенчатые функции как списки кусков [(x0, x1, значение), ...]
# ---------------------------------------------------------------------------


def step_value(pieces, x: float) -> float:
    for a, b, v in pieces:
        if a <= x < b or (x == b == pieces[-1][1]):
            return v
    return 0.0


def step_area(pieces) -> float:
    return sum((b - a) * v for a, b, v in pieces)


def breakpoints(*piece_lists) -> list[float]:
    pts = sorted({p for pieces in piece_lists for a, b, _ in pieces for p in (a, b)})
    return pts


def gold_between(axes: Axes, pf, pg, color=C_DIST, opacity: float = DIST_OPACITY) -> VGroup:
    """Золотая заливка между двумя ступенчатыми функциями (площадь |f − g|)."""
    pts = breakpoints(pf, pg)
    out = VGroup()
    for a, b in zip(pts[:-1], pts[1:]):
        m = (a + b) / 2
        u, v = step_value(pf, m), step_value(pg, m)
        if abs(u - v) > 1e-9:
            out.add(block(axes, a, b, max(u, v), color=color, opacity=opacity, stroke_width=0, y0=min(u, v)))
    return out


def step_graph(axes: Axes, pieces, color=C_FUNC, stroke_width: float = 4) -> VGroup:
    """Ступенчатая функция линиями (без заливки): горизонтальные отрезки."""
    return VGroup(*(Line(axes.c2p(a, v), axes.c2p(b, v), color=color, stroke_width=stroke_width) for a, b, v in pieces))


def clipped_tower(axes: Axes, height: float, width: float, y_max: float, color=C_BAD, opacity: float = 0.6) -> VGroup:
    """Прямоугольник [0, width] × [0, height], обрезанный по y_max; при обрезке сверху стрелка и число."""
    from manim import Arrow as _Arrow

    h = min(height, y_max)
    rect = block(axes, 0, width, h, color=color, opacity=opacity)
    group = VGroup(rect)
    if height > y_max + 1e-9:
        top = axes.c2p(width / 2, y_max)
        arrow = _Arrow(top, top + UP * 0.45, buff=0, color=color, stroke_width=4, max_tip_length_to_length_ratio=0.4)
        label = DecimalNumber(height, num_decimal_places=0, font_size=24, color=color).next_to(arrow, RIGHT, buff=0.05)
        group.add(arrow, label)
    return group


def fit(t, total_fraction: float = 1.0, minimum: float = 0.5) -> float:
    """Сколько секунд осталось до конца фразы (с запасом), но не меньше minimum."""
    return max(t.get_remaining_duration() * total_fraction - 0.1, minimum)


def check_mark(color=GREEN, size: float = 0.5) -> VMobject:
    from manim import VMobject as _V

    m = _V(color=color, stroke_width=8)
    m.set_points_as_corners([LEFT * 0.5 + UP * 0.05, DOWN * 0.45 + LEFT * 0.1, RIGHT * 0.55 + UP * 0.6])
    return m.scale_to_fit_width(size)


def cross_mark(color=RED, size: float = 0.5) -> VGroup:
    a = Line(UL * 0.5, DR * 0.5, color=color, stroke_width=8)
    b = Line(UR * 0.5, DL * 0.5, color=color, stroke_width=8)
    return VGroup(a, b).scale_to_fit_width(size)


__all__ = [name for name in dir() if not name.startswith("_")]

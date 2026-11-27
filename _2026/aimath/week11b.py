# -*- coding: utf-8 -*-
"""AI기초수학 — 교재 Chapter 10 보충. 정규분포의 식에 원주율이 있는 까닭.

강의자료 `AI기초수학/강의자료_restyled/CHAPTER 10_확률과 확률분포_강의용.pptx` 의
10.3 연속확률분포(정의 10-7 정규분포)에 붙는 보충 영상 5편. 10장 본편 10편은 `week11.py` 에 있다.
2026-11-18 수업 뒤에 붙이는 심화 자료다(2026-11-27 추가).

정규분포의 밀도함수에는 1/√(2πσ²) 가 있다. 원도 각도도 없는 식에 원주율이 있다. 그 자리를 다섯 단계로 따진다.
- e^{-x²} 의 밑넓이는 √π 다. 부정적분은 초등함수로 쓸 수 없는데 −∞에서 ∞까지의 값은 정해진다(보충 10-C).
- 변수를 둘로 늘리면 e^{-x²}e^{-y²} = e^{-(x²+y²)} = e^{-r²} 이고, 이 곡면은 종 곡선을 z축으로 돌린 회전체다(보충 10-D).
- 회전체의 부피를 원기둥 껍질로 쌓으면 껍질 하나의 겉넓이가 2πr · e^{-r²} 이다. 원주율은 껍질의 둘레에서 온다(보충 10-E).
- 같은 부피를 y 를 고정한 단면으로 세면 C = ∫e^{-x²}dx 의 제곱이다. 두 셈을 맞추면 C² = π, 곧 C = √π (보충 10-F).
- 왜 하필 e^{-x²} 인가. 밀도가 원점에서의 거리만으로 정해지고 x · y 가 독립이면 꼴은 e^{-cx²} 뿐이다(보충 10-G).
식의 값은 모두 씬 안에서 계산하거나 적분 계산을 화면에 적는다(하네스 3.8).
화면 문구는 영어, 여섯 낱말까지다 — 원본이 영어 강의이고 확률통계 영상과 같은 자리에 쓰인다(2026-11-27 결정).

참고: legacy/_2023/gauss_int/ (integral.py · herschel.py · supplements.py) — 3b1b "Why π is in the normal distribution"
의 전개 순서다. 내용을 한국어로 옮기고 코드는 이 저장소의 틀(week04 의 글자 · week10 의 3차원 도구)로 새로 썼다.
원본의 마스코트가 말풍선으로 말을 거는 대목(supplements.py)은 옮기지 않았다(하네스 3.6).

렌더 (저장소 루트에서):
    ./render.sh list  _2026/aimath/week11b.py
    ./render.sh check _2026/aimath/week11b.py
    ./render.sh ppt   _2026/aimath/week11b.py BellCurveRootPi
"""
from math import exp, sqrt

from manim_imports_ext import *

from _2026.aimath.week04 import (
    INK, ACCENT, CALM, WARN, DONE, caption, slide_title, tag_under, box,
)
from _2026.aimath.week07 import footnote
from _2026.aimath.week10 import axes3d, graph_surface, hud, head3d, note3d, right_panel
from _2026.aimath.week11 import head_of, panel_of


# ─────────────────────────────────────────────────────────────
# 공통 도구
# ─────────────────────────────────────────────────────────────
def bell(x):
    """종 곡선 e^{-x²}."""
    return exp(-x * x)


def bell2d(x, y):
    """두 변수로 늘린 e^{-(x²+y²)}. 거리 r 만으로 정해지는 값이다."""
    return np.exp(-x ** 2 - y ** 2)


def bell_axes(width=9.0, height=2.9, shift=DOWN * 1.1):
    """종 곡선을 놓는 2차원 축. x 눈금만 적고 y 눈금은 두지 않는다."""
    ax = Axes((-3, 3, 1), (0, 1.2, 0.5), width=width, height=height,
              axis_config=dict(stroke_color=GREY_B, stroke_width=2, include_tip=False))
    ax.shift(shift)
    ax.x_axis.add_numbers([-3, -2, -1, 1, 2, 3], font_size=20)
    return ax


def bell_graph(ax, scale=1.0, color=ACCENT, width=3):
    """축 위의 종 곡선. scale 을 주면 높이만 그만큼 눌린 사본이다."""
    graph = ax.get_graph(lambda x: scale * bell(x))
    return graph.set_stroke(color, width)


def cylinder_at(ax, r, color=TEAL_D, opacity=0.85):
    """반지름 r, 높이 e^{-r²} 인 원기둥 껍질 하나."""
    cyl = Cylinder(color=color, opacity=opacity)
    cyl.set_shading(0.3, 0.3, 0.05)
    cyl.set_width(2 * max(r, 1e-3) * ax.x_axis.get_unit_size())
    cyl.set_depth(bell(r) * ax.z_axis.get_unit_size(), stretch=True)
    cyl.move_to(ax.c2p(0, 0, 0), IN)
    return cyl


# ─────────────────────────────────────────────────────────────
# 보충 10-C 종 곡선의 밑넓이
# ─────────────────────────────────────────────────────────────
class BellCurveRootPi(InteractiveScene):
    """보충 10-C. 정규분포 식의 √(2π) 가 어디서 온 수인지 묻는 자리다.

    e^{-x²} 의 밑넓이를 직사각형으로 쌓아 보이고, 폭을 0.4 → 0.05 로 줄인다. 부정적분 ∫e^{-x²}dx 는
    다항함수 · 삼각함수 · 지수함수를 유한 번 섞어 쓸 수 없는 함수인데, −∞에서 ∞까지의 값은 √π 로 정해진다.
    정규분포 밀도함수의 1/√(2πσ²) 가 바로 이 넓이를 1 로 맞추는 수다.
    참고: legacy/_2023/gauss_int/integral.py (BellCurveArea)
    """

    def construct(self):
        head_of(self, "Area under the Bell Curve", "Supplement 10-C")
        ax = bell_axes()
        graph = bell_graph(ax)
        glabel = Tex(R"e^{-x^{2}}", font_size=46).set_color(ACCENT)
        glabel.next_to(ax.i2gp(1.05, graph), UR, buff=0.05)
        self.play(FadeIn(ax), run_time=0.6)
        self.play(ShowCreation(graph), FadeIn(glabel), run_time=1.2)
        shown = footnote(self, "the bell curve and its area")
        self.wait(1.4)

        # 넓이를 적분으로 적는다
        integral = Tex(R"\int_{-\infty}^{\infty} e^{-x^{2}}\,dx", font_size=42).set_color(INK)
        integral.move_to([3.6, 2.1, 0])
        self.play(graph.animate.set_fill(ACCENT, 0.35), run_time=0.8)
        self.play(FadeIn(integral, UP), run_time=0.8)
        self.wait(1.6)

        # 직사각형으로 쌓는다
        rects = ax.get_riemann_rectangles(graph, dx=0.4, colors=(ACCENT, CALM), fill_opacity=0.7)
        rects.set_stroke(WHITE, 1)
        self.play(graph.animate.set_fill(opacity=0), FadeIn(rects, lag_ratio=0.1), run_time=1.4)
        shown = footnote(self, "sum of rectangles of width dx", CALM, shown)
        self.wait(1.6)
        for dx in (0.2, 0.1, 0.05):
            new_rects = ax.get_riemann_rectangles(graph, dx=dx, colors=(ACCENT, CALM), fill_opacity=0.7)
            new_rects.set_stroke(WHITE, 1)
            self.play(Transform(rects, new_rects), run_time=0.7)
        self.play(FadeOut(rects), graph.animate.set_fill(ACCENT, 0.35), run_time=0.8)
        self.wait(1.0)

        # 부정적분은 초등함수가 아니다
        indef = Tex(R"\int e^{-x^{2}}\,dx", font_size=38).set_color(INK)
        kinds = VGroup(
            Tex(R"a_{n}x^{n}+\cdots+a_{1}x+a_{0}", font_size=30).set_color(GREY_B),
            Tex(R"\sin x,\ \cos x,\ \tan x", font_size=30).set_color(GREY_B),
            Tex(R"b^{x},\ \log_{b} x", font_size=30).set_color(GREY_B),
        )
        panel = panel_of([indef, *kinds], width=4.4, shift=UP * 0.6, buff=0.26)
        cross = box(indef, WARN, buff=0.14)
        self.play(FadeOut(integral), FadeIn(panel, lag_ratio=0.2), run_time=1.0)
        self.play(ShowCreation(cross), run_time=0.6)
        shown = footnote(self, "no elementary antiderivative", WARN, shown)
        self.wait(2.2)

        # 그래도 넓이는 정해진다
        answer = Tex(R"\int_{-\infty}^{\infty} e^{-x^{2}}\,dx=\sqrt{\pi}", font_size=46)
        answer.set_color(DONE).move_to([3.4, 2.1, 0])
        self.play(FadeOut(panel), FadeOut(cross), FadeIn(answer, UP), run_time=1.0)
        self.play(FlashAround(answer, time_width=1.5, run_time=1.6, color=DONE))
        shown = footnote(self, "pi appears with no circle", DONE, shown)
        self.wait(2.0)

        # 정규분포 식의 자리
        pdf = Tex(R"f(x)=\frac{1}{\sqrt{2\pi}\,\sigma}"
                  R"e^{-\frac{(x-\mu)^{2}}{2\sigma^{2}}}", font_size=42,
                  isolate=[R"\sqrt{2\pi}"]).set_color(INK)
        pdf.move_to([3.4, 0.5, 0])
        mark = box(pdf[R"\sqrt{2\pi}"], DONE, buff=0.08)
        self.play(FadeIn(pdf, UP), run_time=0.9)
        self.play(ShowCreation(mark), run_time=0.6)
        shown = footnote(self, "the constant in the normal density", DONE, shown)
        self.wait(3.0)


# ─────────────────────────────────────────────────────────────
# 보충 10-D 두 변수로 늘린 종 곡면
# ─────────────────────────────────────────────────────────────
class GaussianBellSurface(InteractiveScene):
    """보충 10-D. e^{-x²}e^{-y²} = e^{-(x²+y²)} = e^{-r²} 이므로 곡면은 회전체다.

    종 곡선을 z 축으로 한 바퀴 돌린 것이 2차원 종 곡면이다. 밑면의 점 (x, y) 에서 원점까지의 거리 r 은
    x² + y² = r² 을 만족하므로, 지수에 있는 x² + y² 를 r² 로 바꿔 쓸 수 있다. 높이가 r 만으로 정해지니
    같은 원 위에서는 높이가 같다.
    참고: legacy/_2023/gauss_int/integral.py (CylinderSlices 앞부분)
    """

    def construct(self):
        head3d(self, "Bell Curve in Two Variables", "Supplement 10-D")
        ax, labels = axes3d((-3, 3, 1), (-3, 3, 1), (0, 1.3, 0.5), width=5.6, height=5.6, depth=2.4)
        ax.shift(DOWN * 0.4)
        self.frame.reorient(0, 88, 0, center=(1.3, 0.0, 0.3), height=8.6)
        self.play(FadeIn(ax), run_time=0.6)

        # 돌리기 전의 종 곡선
        curve = ParametricCurve(lambda t: ax.c2p(t, 0, bell(t)), t_range=(-3, 3, 0.05))
        curve.set_stroke(ACCENT, 3)
        rows = [Tex(R"f_{1}(x)=e^{-x^{2}}", font_size=34).set_color(ACCENT)]
        panel = right_panel(self, rows, width=3.6, shift=UP * 1.2)
        self.play(ShowCreation(curve), FadeIn(panel), run_time=1.2)
        shown = note3d(self, "the bell curve before rotating", ACCENT)
        self.wait(1.4)

        # z 축으로 돌려 곡면을 만든다
        surface, mesh = graph_surface(ax, lambda x, y: bell2d(x, y), (-3, 3), (-3, 3),
                                      color=BLUE_D, opacity=0.5, mesh=(13, 13))
        surface.always_sort_to_camera(self.camera)
        self.play(
            Rotate(curve, TAU, axis=OUT, about_point=ax.c2p(0, 0, 0)),
            ShowCreation(surface), ShowCreation(mesh),
            self.frame.animate.reorient(-26, 68, 0, center=(1.3, 0.0, 0.3), height=9.0),
            FadeIn(labels),
            run_time=4.0,
        )
        self.play(FadeOut(curve), run_time=0.5)
        shown = note3d(self, "a surface of revolution", CALM, shown)
        self.wait(1.6)

        # 두 변수의 곱으로 쓴 식
        row2 = Tex(R"f_{2}(x,y)=e^{-x^{2}}e^{-y^{2}}", font_size=34).set_color(INK)
        row3 = Tex(R"=e^{-(x^{2}+y^{2})}", font_size=34).set_color(INK)
        panel2 = right_panel(self, [rows[0].copy(), row2, row3], width=4.2, shift=UP * 0.9)
        self.play(FadeOut(panel), FadeIn(panel2, lag_ratio=0.3), run_time=1.2)
        shown = note3d(self, "a product of two bell curves", INK, shown)
        self.wait(2.0)

        # 밑면의 점과 원점까지의 거리
        x0, y0 = 1.0, 0.55
        r0 = sqrt(x0 ** 2 + y0 ** 2)
        dot = Dot(ax.c2p(x0, y0, 0), radius=0.05).set_color(WARN)
        x_line = Line(ax.c2p(0, 0, 0), ax.c2p(x0, 0, 0)).set_stroke(ACCENT, 4)
        y_line = Line(ax.c2p(x0, 0, 0), ax.c2p(x0, y0, 0)).set_stroke(DONE, 4)
        r_line = Line(ax.c2p(0, 0, 0), ax.c2p(x0, y0, 0)).set_stroke(WARN, 4)
        for line in (x_line, y_line, r_line):
            line.set_flat_stroke(False)
        self.play(FadeIn(dot), ShowCreation(x_line), ShowCreation(y_line), run_time=1.0)
        self.play(ShowCreation(r_line), run_time=0.8)
        shown = note3d(self, "distance r from the origin", WARN, shown)
        self.wait(1.4)

        row4 = Tex(R"x^{2}+y^{2}=r^{2}", font_size=34).set_color(WARN)
        row5 = Tex(R"f_{2}=e^{-r^{2}}", font_size=34).set_color(DONE)
        panel3 = right_panel(self, [row2.copy(), row3.copy(), row4, row5], width=4.2, shift=UP * 0.6)
        self.play(FadeOut(panel2), FadeIn(panel3, lag_ratio=0.3), run_time=1.2)
        self.wait(1.8)

        # 같은 원 위에서는 높이가 같다
        ring = Circle(radius=r0 * ax.x_axis.get_unit_size(), n_components=96)
        ring.set_stroke(DONE, 3).set_flat_stroke(False)
        ring.move_to(ax.c2p(0, 0, bell(r0)))
        dot.add_updater(lambda m: m.move_to(r_line.get_end()))
        self.play(
            Rotate(r_line, TAU, axis=OUT, about_point=ax.c2p(0, 0, 0)),
            ShowCreation(ring),
            FadeOut(x_line), FadeOut(y_line),
            run_time=4.0,
        )
        dot.clear_updaters()
        shown = note3d(self, "same height on the same circle", DONE, shown)
        self.wait(2.4)


# ─────────────────────────────────────────────────────────────
# 보충 10-E 원기둥 껍질로 쌓은 부피
# ─────────────────────────────────────────────────────────────
class CylinderShellVolume(InteractiveScene):
    """보충 10-E. 회전체의 부피를 원기둥 껍질로 쌓는다. 원주율은 껍질의 둘레에서 온다.

    반지름 r 인 껍질의 높이는 e^{-r²} 이고, 껍질을 펼치면 가로 2πr · 세로 e^{-r²} 인 직사각형이다.
    두께 dr 을 곱한 2πr · e^{-r²} dr 을 r = 0 에서 ∞ 까지 더한 것이 부피다. 피적분함수의 2πr 이
    뒤에 남는 π 의 출처다.
    참고: legacy/_2023/gauss_int/integral.py (CylinderSlices 뒷부분)
    """

    def construct(self):
        head3d(self, "Cylindrical Shells and Volume", "Supplement 10-E")
        ax, labels = axes3d((-3, 3, 1), (-3, 3, 1), (0, 1.3, 0.5), width=5.6, height=5.6, depth=2.4)
        ax.shift(DOWN * 0.4)
        self.frame.reorient(-26, 68, 0, center=(1.3, 0.0, 0.3), height=9.0)
        surface, mesh = graph_surface(ax, lambda x, y: bell2d(x, y), (-3, 3), (-3, 3),
                                      color=BLUE_D, opacity=0.1, mesh=(13, 13))
        surface.always_sort_to_camera(self.camera)
        self.add(ax, labels)
        self.play(FadeIn(surface), FadeIn(mesh), run_time=0.8)

        # 껍질 한 겹
        r0, dr = 0.7, 0.12
        shell = cylinder_at(ax, r0)
        self.play(FadeOut(surface), FadeIn(shell), run_time=0.8)
        shown = note3d(self, "one shell of radius r", CALM)
        self.wait(1.4)

        # 껍질을 펼친 직사각형
        unit = ax.x_axis.get_unit_size()
        sheet = Rectangle(width=TAU * r0 * unit, height=bell(r0) * ax.z_axis.get_unit_size())
        sheet.set_fill(CALM, 0.45).set_stroke(CALM, 2)
        sheet.to_corner(DR, buff=0.8).shift(UP * 1.0)
        sheet.fix_in_frame()
        w_brace = Brace(sheet, DOWN, buff=0.06).set_color(WARN)
        h_brace = Brace(sheet, LEFT, buff=0.06).set_color(DONE)
        w_label = Tex(R"2\pi r", font_size=32).set_color(WARN).next_to(w_brace, DOWN, buff=0.08)
        h_label = Tex(R"e^{-r^{2}}", font_size=32).set_color(DONE).next_to(h_brace, LEFT, buff=0.08)
        hud(self, w_brace, h_brace, w_label, h_label)
        self.play(FadeIn(sheet, scale=0.8), run_time=1.2)
        self.play(GrowFromCenter(w_brace), FadeIn(w_label), run_time=0.7)
        shown = note3d(self, "unrolled width is the circumference", WARN, shown)
        self.wait(1.4)
        self.play(GrowFromCenter(h_brace), FadeIn(h_label), run_time=0.7)
        shown = note3d(self, "height of the shell", DONE, shown)
        self.wait(1.6)

        # 두께 dr 을 곱한 부피
        rows = [
            Tex(R"\text{Area}=2\pi r\cdot e^{-r^{2}}", font_size=32).set_color(INK),
            Tex(R"\text{Volume}=2\pi r\cdot e^{-r^{2}}\,dr", font_size=32).set_color(DONE),
        ]
        panel = right_panel(self, rows, width=4.4, shift=UP * 1.1)
        thick = Group(cylinder_at(ax, r0), cylinder_at(ax, r0 + dr))
        self.play(FadeIn(panel, lag_ratio=0.3), FadeIn(thick[1]), run_time=1.2)
        shown = note3d(self, "times the thickness dr", DONE, shown)
        self.wait(2.0)

        # 껍질을 모두 쌓는다
        shells = Group(*[cylinder_at(ax, r) for r in np.arange(0.08, 3.0, dr)])
        self.play(
            FadeOut(sheet), FadeOut(w_brace), FadeOut(h_brace), FadeOut(w_label), FadeOut(h_label),
            FadeOut(thick[1]), FadeOut(shell), run_time=0.8,
        )
        self.play(ShowIncreasingSubsets(shells), run_time=4.0)
        shown = note3d(self, "all the shells stacked up", CALM, shown)
        self.wait(1.6)

        total = Tex(R"\int_{0}^{\infty} 2\pi r\,e^{-r^{2}}\,dr", font_size=36).set_color(DONE)
        panel2 = right_panel(self, [rows[1].copy(), total], width=4.4, shift=UP * 1.1)
        self.play(FadeOut(panel), FadeIn(panel2, lag_ratio=0.3), run_time=1.0)
        self.play(
            self.frame.animate.reorient(18, 62, 0, center=(1.3, 0.0, 0.3), height=9.6),
            run_time=4.0,
        )
        self.wait(2.4)


# ─────────────────────────────────────────────────────────────
# 보충 10-F 부피를 두 번 세기
# ─────────────────────────────────────────────────────────────
class VolumeTwoWays(InteractiveScene):
    """보충 10-F. 같은 부피를 껍질로 한 번, 단면으로 한 번 세면 C² = π 가 나온다.

    왼쪽 셈: ∫₀^∞ 2πr e^{-r²} dr 은 −e^{-r²} 의 변화량에 π 를 곱한 값이라 π 다.
    오른쪽 셈: y 를 고정한 단면의 곡선은 e^{-y²}·e^{-x²} 이므로 단면 넓이가 C·e^{-y²} 이고(C = ∫e^{-x²}dx),
    이것을 y 로 모으면 C² 이다. 두 값을 맞추면 C = √π 다. σ 가 들어간 꼴로 고치면 √(2π)σ 가 나온다.
    참고: legacy/_2023/gauss_int/integral.py (CylinderIntegral · CartesianSliceOverlay)
    """

    def construct(self):
        head_of(self, "Two Ways to Count the Volume", "Supplement 10-F")

        # 왼쪽 — 껍질로 센 값
        left_head = caption("volume by shells", 24, CALM).move_to([-3.6, 1.9, 0])
        left = VGroup(
            Tex(R"\int_{0}^{\infty} 2\pi r\,e^{-r^{2}}\,dr", font_size=36).set_color(INK),
            Tex(R"=\pi\int_{0}^{\infty} 2r\,e^{-r^{2}}\,dr", font_size=36).set_color(INK),
            Tex(R"=\pi\Big[-e^{-r^{2}}\Big]_{0}^{\infty}", font_size=36).set_color(INK),
            Tex(R"=\pi(0-(-1))=\pi", font_size=36).set_color(DONE),
        ).arrange(DOWN, buff=0.34, aligned_edge=LEFT).move_to([-3.6, -0.2, 0])
        self.play(FadeIn(left_head), run_time=0.5)
        shown = footnote(self, "shells add up to pi", CALM)
        for row in left:
            self.play(FadeIn(row, UP), run_time=0.7)
            self.wait(0.6)
        left_box = box(left[3], DONE, buff=0.12)
        self.play(ShowCreation(left_box), run_time=0.6)
        self.wait(1.6)

        # 오른쪽 — 단면으로 센 값
        right_head = caption("volume by slices", 24, WARN).move_to([3.4, 1.9, 0])
        right = VGroup(
            Tex(R"C=\int_{-\infty}^{\infty} e^{-x^{2}}\,dx", font_size=36).set_color(ACCENT),
            Tex(R"\text{slice area}=C\,e^{-y^{2}}", font_size=36).set_color(INK),
            Tex(R"\int_{-\infty}^{\infty} C\,e^{-y^{2}}\,dy=C^{2}", font_size=36).set_color(DONE),
        ).arrange(DOWN, buff=0.34, aligned_edge=LEFT).move_to([3.4, 0.1, 0])
        self.play(FadeIn(right_head), run_time=0.5)
        shown = footnote(self, "slices add up to C squared", WARN, shown)
        for row in right:
            self.play(FadeIn(row, UP), run_time=0.7)
            self.wait(0.6)
        self.wait(1.4)

        # 두 셈을 맞춘다
        conclusion = VGroup(
            Tex(R"C^{2}=\pi", font_size=48).set_color(DONE),
            Tex(R"\int_{-\infty}^{\infty} e^{-x^{2}}\,dx=\sqrt{\pi}", font_size=44).set_color(DONE),
        ).arrange(DOWN, buff=0.4)
        conclusion.move_to([0, 0.3, 0])
        self.play(
            FadeOut(left), FadeOut(right), FadeOut(left_head), FadeOut(right_head),
            FadeOut(left_box), run_time=0.8,
        )
        self.play(FadeIn(conclusion[0], UP), run_time=0.8)
        self.play(FadeIn(conclusion[1], UP), run_time=0.8)
        self.play(FlashAround(conclusion[1], time_width=1.5, run_time=1.6, color=DONE))
        shown = footnote(self, "matching the two counts", DONE, shown)
        self.wait(2.0)

        # σ 가 들어간 꼴
        scaled = Tex(R"\int_{-\infty}^{\infty} e^{-\frac{x^{2}}{2\sigma^{2}}}\,dx"
                     R"=\sqrt{2\pi}\,\sigma", font_size=42,
                     isolate=[R"\sqrt{2\pi}"]).set_color(INK)
        scaled.move_to([0, -2.2, 0])
        self.play(FadeIn(scaled, UP), run_time=0.9)
        self.play(ShowCreation(box(scaled[R"\sqrt{2\pi}"], DONE, buff=0.1)), run_time=0.6)
        shown = footnote(self, "where the normal constant comes from", DONE, shown)
        self.wait(3.0)


# ─────────────────────────────────────────────────────────────
# 보충 10-G 두 성질이 정하는 꼴
# ─────────────────────────────────────────────────────────────
class HerschelTwoProperties(InteractiveScene):
    """보충 10-G. 헤르셸 · 맥스웰의 논법. 두 성질만 두면 밀도의 꼴은 e^{-cx²} 뿐이다.

    성질 1 — 밀도는 원점에서의 거리만으로 정해진다: f₂(x, y) = f(r) = f(√(x²+y²)).
    성질 2 — x 좌표와 y 좌표는 서로 독립이다: f₂(x, y) = g(x)g(y).
    y = 0 을 넣으면 f(r) = g(r)g(0) 이고 g(0) = 1 로 맞추면 f = g 다. 그래서 f(√(x²+y²)) = f(x)f(y) 라는
    함수방정식이 남는다. h(t) = f(√t) 로 두면 h(a + b) = h(a)h(b) 이므로 h 는 지수함수고, 되돌리면 f(x) = e^{-cx²} 다.
    원주율이 나오는 뿌리는 성질 1 이 말하는 원 대칭이다.
    참고: legacy/_2023/gauss_int/herschel.py (TwoProperties)
    """

    def construct(self):
        head_of(self, "Two Properties Fix the Shape", "Supplement 10-G")
        np.random.seed(0)
        p = NumberPlane(
            x_range=(-2, 2, 1), y_range=(-2, 2, 1), faded_line_ratio=0,
            background_line_style=dict(stroke_color=GREY_D, stroke_width=1, stroke_opacity=0.7),
        )
        p.set_height(4.6).move_to([-3.4, -0.6, 0])
        rings = VGroup(*[Circle(radius=k * 0.5 * p.x_axis.get_unit_size()).move_to(p.get_origin())
                         for k in (1, 2, 3, 4)])
        rings.set_stroke(GREY_C, 1.5)
        self.play(FadeIn(p), FadeIn(rings, lag_ratio=0.2), run_time=1.0)

        # 과녁에 꽂힌 자리
        xs, ys = np.random.normal(0, 0.55, 120), np.random.normal(0, 0.55, 120)
        hits = VGroup(*[Dot(p.c2p(x, y), radius=0.035).set_color(ACCENT).set_opacity(0.8)
                        for x, y in zip(xs, ys)])
        self.play(ShowIncreasingSubsets(hits), run_time=2.4)
        shown = footnote(self, "darts landing on the board", ACCENT)
        self.wait(1.4)

        # 성질 1 — 거리만으로 정해진다
        prop1 = caption("Property 1 · distance only", 24, CALM).move_to([2.9, 2.5, 0])
        x0, y0 = 0.9, 0.7
        r0 = sqrt(x0 ** 2 + y0 ** 2)
        dot = Dot(p.c2p(x0, y0), radius=0.06).set_color(WARN)
        r_line = Line(p.get_origin(), p.c2p(x0, y0)).set_stroke(WARN, 3)
        r_label = Tex("r", font_size=32).set_color(WARN).next_to(r_line.get_center(), UL, buff=0.08)
        same = Circle(radius=r0 * p.x_axis.get_unit_size()).move_to(p.get_origin())
        same.set_stroke(DONE, 3)
        self.play(FadeIn(prop1), FadeIn(dot), ShowCreation(r_line), FadeIn(r_label), run_time=1.0)
        dot.add_updater(lambda m: m.move_to(r_line.get_end()))
        r_label.add_updater(lambda m: m.next_to(r_line.get_center(), UL, buff=0.08))
        self.play(Rotate(r_line, TAU, about_point=p.get_origin()),
                  ShowCreation(same), run_time=3.0)
        dot.clear_updaters()
        r_label.clear_updaters()
        row1 = Tex(R"f_{2}(x,y)=f(r)=f\big(\sqrt{x^{2}+y^{2}}\big)", font_size=34).set_color(CALM)
        row1.move_to([2.9, 1.7, 0])
        self.play(FadeIn(row1, UP), run_time=0.8)
        shown = footnote(self, "same value on the same circle", DONE, shown)
        self.wait(2.0)

        # 성질 2 — 두 좌표가 독립이다
        prop2 = caption("Property 2 · independent coordinates", 24, WARN).move_to([2.9, 0.9, 0])
        x_mark = Line(p.c2p(x0, -2), p.c2p(x0, 2)).set_stroke(ACCENT, 2)
        y_mark = Line(p.c2p(-2, y0), p.c2p(2, y0)).set_stroke(DONE, 2)
        row2 = Tex(R"f_{2}(x,y)=g(x)\,g(y)", font_size=34).set_color(WARN)
        row2.move_to([2.9, 0.15, 0])
        self.play(FadeOut(same), FadeOut(r_line), FadeOut(r_label), run_time=0.5)
        self.play(FadeIn(prop2), ShowCreation(x_mark), ShowCreation(y_mark), run_time=1.0)
        self.play(FadeIn(row2, UP), run_time=0.8)
        shown = footnote(self, "the two coordinates are independent", WARN, shown)
        self.wait(2.0)

        # y = 0 을 넣어 두 식을 잇는다
        rows = VGroup(
            Tex(R"f(r)=g(r)\,g(0),\quad g(0)=1", font_size=32).set_color(INK),
            Tex(R"f\big(\sqrt{x^{2}+y^{2}}\big)=f(x)\,f(y)", font_size=34).set_color(DONE),
        ).arrange(DOWN, buff=0.34, aligned_edge=LEFT)
        rows.move_to([2.9, -1.3, 0])
        self.play(FadeOut(x_mark), FadeOut(y_mark), FadeOut(hits), run_time=0.6)
        self.play(FadeIn(rows[0], UP), run_time=0.8)
        self.wait(1.2)
        self.play(FadeIn(rows[1], UP), run_time=0.8)
        eq_box = box(rows[1], DONE, buff=0.12)
        self.play(ShowCreation(eq_box), run_time=0.6)
        shown = footnote(self, "the functional equation that remains", DONE, shown)
        self.wait(2.2)

        # 함수방정식을 풀면 지수함수가 나온다
        solve = VGroup(
            Tex(R"h(t)=f(\sqrt{t}\,)", font_size=34).set_color(INK),
            Tex(R"h(a+b)=h(a)\,h(b)", font_size=34).set_color(CALM),
            Tex(R"h(t)=e^{-ct}", font_size=34).set_color(INK),
            Tex(R"f(x)=e^{-cx^{2}}", font_size=40).set_color(DONE),
        ).arrange(DOWN, buff=0.38)
        solve.move_to([0, -0.5, 0])
        self.play(
            FadeOut(p), FadeOut(rings), FadeOut(dot), FadeOut(prop1), FadeOut(prop2),
            FadeOut(row1), FadeOut(row2), FadeOut(rows), FadeOut(eq_box), run_time=0.9,
        )
        shown = footnote(self, "adding inputs, multiplying outputs", CALM, shown)
        for row in solve:
            self.play(FadeIn(row, UP), run_time=0.8)
            self.wait(0.7)
        self.play(FlashAround(solve[3], time_width=1.5, run_time=1.6, color=DONE))
        shown = footnote(self, "forced by the two properties", DONE, shown)
        self.wait(3.0)

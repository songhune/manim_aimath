# -*- coding: utf-8 -*-
"""확률과통계 「단일표본 및 이표본 가설검정」 장 (Walpole Chapter 10) — 두 종류의 오류 · 기각역과 표본 크기 ·
검정력 · 단측과 양측 · P-값 · 검정과 신뢰구간 · 표본 크기의 선택 · 적합도 검정 · 독립성 검정.

개념 영상 아홉 편이고 예제 영상은 없다(8 · 9장과 같은 기준). 번호 붙은 예제의 답은 쓰지 않고 본문이 드는 예만 쓴다 —
감기 백신 20명(10.2), 남학생 몸무게 μ = 68 · σ = 3.6 · n = 64(10.2), 주사위 120회(표 10.4), 일리노이 유권자 1000명(표 10.6).
교재의 그림을 옮기지 않고, 값을 움직일 때 넓이가 따라 변하는 것을 보인다:
참값 p 가 바뀌면 같은 기각역이 다른 오류가 되는 것, 임계값을 옮기면 α 와 β 가 반대로 움직이고 n 을 키우면 함께 주는 것,
참 평균이 μ₀ 에 다가올수록 β 가 커지는 것, 같은 α 를 한쪽 꼬리와 양쪽 꼬리에 놓을 때 임계값이 달라지는 것,
관측값이 꼬리로 나갈수록 P-값이 줄어 α 아래로 내려가는 것, μ₀ 가 신뢰구간 밖으로 나가는 순간 기각되는 것,
n 이 커지면 두 표집분포가 좁아져 β 가 목표에 닿는 것, 칸마다 (o − e)²/e 가 쌓여 χ² 가 되는 것,
주변합에서 기대도수가 나오는 것. 화면 문구는 영어, 여섯 낱말까지. 수치는 모두 씬 안에서 scipy 로 계산한다
(교재가 z 를 소수 둘째 자리로 끊어 표를 읽은 곳은 같은 방식으로 끊는다).

덱 삽입 자리 (원본 PS2_ch10_restyled.pptx 64장 기준, 모두 그 개념 슬라이드 바로 앞):
    TypeIAndTypeIIErrors           6쪽 (백신 예, 10.2) 앞 — 정의 10.2 · 10.3 (5쪽) 뒤
    CriticalValueTradeoff          7쪽 (임계값 7, n = 100 계산) 앞
    PowerAgainstAlternatives       9쪽 (β 계산, μ = 70 · 68.5) 앞
    OneAndTwoTailedRegions         11쪽 (단측 · 양측 검정) 앞
    PValueAsTailArea               14쪽 (P-값의 그림 설명 · 정의 10.5) 앞
    TestAndConfidenceInterval      20쪽 (신뢰구간 추정과의 관계) 앞
    SampleSizeForPower             34쪽 (10.6 표본 크기의 선택) 앞
    GoodnessOfFitDie               51쪽 (10.11 적합도 검정) 앞
    IndependenceExpectedCounts     55쪽 (10.12 독립성 검정) 앞

참고: legacy/_2023/clt/main.py (분포 아래 넓이를 트래커로 움직이는 전개), legacy/_2020/med_test.py (무리를 두 색으로 가르는 전개).
코드는 옮기지 않았다.

렌더 (저장소 루트에서, 한 번에 한 프로세스만):
    ./render.sh check _2026/probstat/week10.py
    ./render.sh ppt   _2026/probstat/week10.py TypeIAndTypeIIErrors
"""
from math import sqrt

from scipy.stats import binom, chi2, norm

from manim_imports_ext import *

from _2026.probstat.ps_common import (
    ACCENT, CALM, INK, MEAN_COLOR, MUTED, WARN,
    chito, crowd, label, slide_title, swap_pose,
)
from _2026.probstat.week02 import die_face
from _2026.probstat.week04 import density_axes, x_marks
from _2026.probstat.week05 import dashed
from _2026.probstat.week07 import npdf


# ─────────────────────────────────────────────────────────────
# 도구
# ─────────────────────────────────────────────────────────────
def region(axes, fn, a, b, color, opacity=0.6, n=50):
    """곡선 fn 아래 a ~ b 의 넓이. 트래커를 따라 매 프레임 다시 그려도 되게 다각형으로 만든다."""
    b = max(b, a + 1e-3)
    xs = np.linspace(a, b, n)
    pts = [axes.c2p(x, fn(x)) for x in xs] + [axes.c2p(b, 0), axes.c2p(a, 0)]
    return Polygon(*pts).set_fill(color, opacity).set_stroke(width=0)


def curve(axes, fn, lo, hi, color=ACCENT, width=3, n=140):
    pts = [axes.c2p(x, fn(x)) for x in np.linspace(lo, hi, n)]
    return VMobject().set_points_smoothly(pts).set_stroke(color, width)


def shifted_axes(lo, hi, ymax, width, height, pos):
    """가로축이 0 에서 먼 구간(65 ~ 72 등)의 축. Axes 는 세로축을 x = 0 에 세우므로 그대로 쓰면 축 묶음이 화면 밖까지 넓어진다.
    0 ~ (hi − lo) 로 만들고 c2p 만 lo 만큼 밀어 준다."""
    ax = density_axes((0, hi - lo, 1), (0, ymax, ymax / 5), width=width, height=height).move_to(pos)
    inner = ax.c2p
    ax.c2p = lambda x, y: inner(x - lo, y)
    return ax


def one_bar(axes, x, f, color, opacity=0.5, half=0.4, dx=0.0):
    r = Polygon(axes.c2p(x + dx - half, 0), axes.c2p(x + dx - half, f), axes.c2p(x + dx + half, f), axes.c2p(x + dx + half, 0))
    return r.set_fill(color, opacity).set_stroke(color, 1.5)


def bars(axes, xs, fs, color, opacity=0.5, half=0.4, dx=0.0):
    return VGroup(*[one_bar(axes, x, f, color, opacity, half, dx) for x, f in zip(xs, fs)])


def live(fn, places=4, color=INK, scale=0.7):
    """fn() 을 따라가는 소수."""
    d = DecimalNumber(fn(), num_decimal_places=places).scale(scale).set_color(color)
    d.f_always.set_value(fn)
    return d


def named(tex, fn, pos, places=4, color=INK, scale=0.7):
    """`이름 = 값` 한 줄. 값은 fn() 을 따라간다."""
    t = Tex(tex).scale(scale).set_color(color).move_to(pos)
    num = live(fn, places, color, scale).next_to(t, RIGHT, buff=0.15)
    return VGroup(t, num)


def verdicts(pos, is_reject, scale=0.75):
    """`reject H0` 와 `do not reject H0` 를 한 자리에 겹쳐 두고 is_reject() 에 따라 하나만 보인다."""
    yes = Tex(R"\text{reject } H_0").scale(scale).set_color(WARN).move_to(pos)
    no = Tex(R"\text{do not reject } H_0").scale(scale).set_color(CALM).move_to(pos)
    yes.add_updater(lambda m: m.set_opacity(1.0 if is_reject() else 0.0))
    no.add_updater(lambda m: m.set_opacity(0.0 if is_reject() else 1.0))
    return VGroup(yes, no)


def tick_tag(axes, tracker_fn, tex, color, buff=0.12, scale=0.6):
    t = Tex(tex).scale(scale).set_color(color)
    t.add_updater(lambda m: m.next_to(axes.c2p(tracker_fn(), 0), DOWN, buff=buff))
    return t


# ─────────────────────────────────────────────────────────────
# 1. 제1종 오류와 제2종 오류 — 6쪽 (백신 예) 앞
# ─────────────────────────────────────────────────────────────
class TypeIAndTypeIIErrors(InteractiveScene):
    """새 백신을 20명에게 접종한다. H₀: p = 1/4, 기각역 X > 8. p = 1/4 이 참일 때 X > 8 의 확률이 α = 0.0409,
    p = 1/2 이 참일 때 X ≤ 8 의 확률이 β = 0.2517, p = 0.7 이면 β = 0.0051. 보호된 치토는 청록 앞모습,
    감염된 치토는 회색 뒷모습이다."""

    def construct(self):
        head = slide_title("Type I and Type II Errors")
        self.play(FadeIn(head[0]), ShowCreation(head[1]))
        n, c = 20, 8
        xs = list(range(n + 1))
        alpha = float(binom.sf(c, n, 0.25))
        beta1 = float(binom.cdf(c, n, 0.5))
        beta2 = float(binom.cdf(c, n, 0.7))

        people = crowd(n, 2, 10, height=0.52, buff=0.1, seed=3).move_to([-3.9, 1.55, 0])
        who = label("n = 20 vaccinated", 24, GREY_B).next_to(people, RIGHT, buff=0.35).shift(UP * 0.3)
        self.play(LaggedStartMap(FadeIn, people, lag_ratio=0.04), FadeIn(who), run_time=1.2)

        h0 = Tex(R"H_0:\ p = \tfrac{1}{4}").scale(0.8).set_color(ACCENT).move_to([3.6, 1.95, 0])
        h1 = Tex(R"H_1:\ p > \tfrac{1}{4}").scale(0.8).set_color(MEAN_COLOR).next_to(h0, DOWN, buff=0.2).align_to(h0, LEFT)
        self.play(Write(h0), Write(h1))

        axes = density_axes((-1, 21, 1), (0, 0.24, 0.05), width=8.4, height=2.7).move_to([-2.4, -1.75, 0])
        marks = x_marks(axes, [0, 4, 8, 12, 16, 20])
        b0 = bars(axes, xs, binom.pmf(xs, n, 0.25), ACCENT)
        tag0 = Tex(R"b(x;\,20,\,\tfrac14)").scale(0.6).set_color(ACCENT).next_to(axes.c2p(5, 0.2), UP, buff=0.1)
        self.play(ShowCreation(axes), FadeIn(marks))
        self.play(LaggedStartMap(GrowFromEdge, b0, edge=DOWN, lag_ratio=0.04), FadeIn(tag0))
        self.wait(0.6)

        # H0 가 참일 때의 표본 하나
        def sample(k, seed):
            idx = set(np.random.default_rng(seed).choice(n, k, replace=False).tolist())
            good = swap_pose(self, [people[i] for i in range(n) if i in idx], "front", "teal", run_time=0.8)
            bad = swap_pose(self, [people[i] for i in range(n) if i not in idx], "back", "grey", run_time=0.8)
            return Group(*good, *bad)

        shown = sample(5, 1)
        x_tag = Tex(R"X = 5\ \text{protected}").scale(0.7).set_color(CALM).next_to(who, DOWN, buff=0.25).align_to(who, LEFT)
        mark = Triangle().set_height(0.18).set_fill(CALM, 1).set_stroke(width=0).rotate(PI).next_to(axes.c2p(5, binom.pmf(5, n, 0.25)), UP, buff=0.05)
        self.play(Write(x_tag), FadeIn(mark, shift=DOWN * 0.3))
        self.wait(1.0)

        cut = dashed(axes.c2p(8.5, 0), axes.c2p(8.5, 0.24), WARN)
        cr = label("critical region", 24, WARN).next_to(axes.c2p(8.7, 0.215), RIGHT, buff=0.1)
        cr2 = Tex(R"X > 8").scale(0.65).set_color(WARN).next_to(cr, DOWN, buff=0.12).align_to(cr, LEFT)
        red = bars(axes, xs[c + 1:], binom.pmf(xs[c + 1:], n, 0.25), WARN, 0.95)
        self.play(ShowCreation(cut), FadeIn(cr), Write(cr2))
        self.play(FadeIn(red))
        a_name = label("type I error", 24, WARN).move_to([4.6, 0.45, 0]).align_to(h0, LEFT)
        a_tex = Tex(R"\alpha = P(X > 8 \mid p = \tfrac14) = %.4f" % alpha).scale(0.55).set_color(WARN)
        a_tex.next_to(a_name, DOWN, buff=0.15).align_to(h0, LEFT)
        self.play(FadeIn(a_name), Write(a_tex))
        self.play(FlashAround(red, color=WARN, buff=0.08))
        self.wait(1.5)

        # 참값이 p = 1/2 일 때
        b1 = bars(axes, xs, binom.pmf(xs, n, 0.5), MEAN_COLOR)
        tag1 = Tex(R"b(x;\,20,\,\tfrac12)").scale(0.6).set_color(MEAN_COLOR).next_to(axes.c2p(13.2, 0.18), UP, buff=0.1)
        self.play(FadeOut(mark), FadeOut(x_tag), b0.animate.set_fill(opacity=0.15).set_stroke(opacity=0.3),
                  red.animate.set_fill(opacity=0.3), FadeIn(b1), FadeIn(tag1), FadeOut(cr), FadeOut(cr2))
        self.remove(*shown)
        people = crowd(n, 2, 10, height=0.52, buff=0.1, seed=3).move_to([-3.9, 1.55, 0])
        self.add(people)
        shown = sample(8, 2)
        x_tag = Tex(R"X = 8\ \text{protected}").scale(0.7).set_color(CALM).next_to(who, DOWN, buff=0.25).align_to(who, LEFT)
        keep = Tex(R"\text{do not reject } H_0").scale(0.65).set_color(CALM).next_to(x_tag, DOWN, buff=0.15).align_to(who, LEFT)
        self.play(Write(x_tag))
        self.play(Write(keep))
        teal = bars(axes, xs[:c + 1], binom.pmf(xs[:c + 1], n, 0.5), CALM, 0.95)
        b_name = label("type II error", 24, CALM).next_to(a_tex, DOWN, buff=0.4).align_to(h0, LEFT)
        b_tex = Tex(R"\beta = P(X \le 8 \mid p = \tfrac12) = %.4f" % beta1).scale(0.55).set_color(CALM)
        b_tex.next_to(b_name, DOWN, buff=0.15).align_to(h0, LEFT)
        self.play(FadeIn(teal), FadeIn(b_name), Write(b_tex))
        self.play(FlashAround(teal, color=CALM, buff=0.08))
        self.wait(2.0)

        # 참값이 p = 0.7 일 때
        b2 = bars(axes, xs, binom.pmf(xs, n, 0.7), MEAN_COLOR)
        teal2 = bars(axes, xs[:c + 1], binom.pmf(xs[:c + 1], n, 0.7), CALM, 0.95)
        tag2 = Tex(R"b(x;\,20,\,0.7)").scale(0.6).set_color(MEAN_COLOR).next_to(axes.c2p(17.5, 0.2), UP, buff=0.1)
        b_tex2 = Tex(R"\beta = P(X \le 8 \mid p = 0.7) = %.4f" % beta2).scale(0.55).set_color(CALM)
        b_tex2.next_to(b_tex, DOWN, buff=0.2).align_to(h0, LEFT)
        self.play(FadeOut(b1), FadeOut(teal), FadeOut(tag1), FadeOut(x_tag), FadeOut(keep), FadeIn(b2), FadeIn(teal2), FadeIn(tag2), run_time=1.5)
        self.play(Write(b_tex2))
        self.wait(3.5)


# ─────────────────────────────────────────────────────────────
# 2. 임계값과 표본 크기 — 7쪽 앞
# ─────────────────────────────────────────────────────────────
class CriticalValueTradeoff(InteractiveScene):
    """같은 백신 예. 임계값을 8 에서 7 로 내리면 α 는 0.0409 → 0.1018, β 는 0.2517 → 0.1316 으로 반대로 움직인다.
    n = 100, 기각역 X > 36 이면 정규근사(z = 2.66, −2.7)로 α = 0.0039, β = 0.0035 — 둘 다 준다."""

    def construct(self):
        head = slide_title("Critical Value and Sample Size")
        self.play(FadeIn(head[0]), ShowCreation(head[1]))
        n = 20
        xs = list(range(n + 1))
        f0, f1 = binom.pmf(xs, n, 0.25), binom.pmf(xs, n, 0.5)

        people = crowd(20, 1, 20, height=0.3, buff=0.06, seed=4).move_to([-3.6, 2.2, 0])
        who = label("n = 20", 26, GREY_B).next_to(people, DOWN, buff=0.15)
        self.play(LaggedStartMap(FadeIn, people, lag_ratio=0.03), FadeIn(who), run_time=1.0)

        # 오른쪽 위의 기록표
        cols = [1.4, 3.0, 4.6, 5.9]
        heads = VGroup(*[Tex(t).scale(0.6).set_color(GREY_B).move_to([x, 2.45, 0])
                         for x, t in zip(cols, ["n", R"\text{critical region}", R"\alpha", R"\beta"])])
        rule = Line([0.9, 2.2, 0], [6.5, 2.2, 0]).set_stroke(GREY_C, 1.5)
        self.play(FadeIn(heads), ShowCreation(rule))

        def row(k, vals):
            colors = [INK, INK, WARN, CALM]
            return VGroup(*[Tex(t).scale(0.6).set_color(col).move_to([x, 1.85 - 0.5 * k, 0]) for x, t, col in zip(cols, vals, colors)])

        axes = density_axes((-1, 21, 1), (0, 0.24, 0.05), width=11.0, height=2.9).move_to([-0.4, -1.9, 0])
        marks = x_marks(axes, [0, 4, 8, 12, 16, 20])
        b0 = bars(axes, xs, f0, ACCENT, 0.3)
        b1 = bars(axes, xs, f1, MEAN_COLOR, 0.3)
        t0 = Tex(R"p = \tfrac14").scale(0.65).set_color(ACCENT).next_to(axes.c2p(5, 0.205), UP, buff=0.08)
        t1 = Tex(R"p = \tfrac12").scale(0.65).set_color(MEAN_COLOR).next_to(axes.c2p(10, 0.18), UP, buff=0.08)
        self.play(ShowCreation(axes), FadeIn(marks))
        self.play(FadeIn(b0), FadeIn(t0))
        self.play(FadeIn(b1), FadeIn(t1))

        c = ValueTracker(8.5)

        def k():
            return int(np.floor(c.get_value()))

        red = always_redraw(lambda: bars(axes, xs[k() + 1:], f0[k() + 1:], WARN, 0.9))
        teal = always_redraw(lambda: bars(axes, xs[:k() + 1], f1[:k() + 1], CALM, 0.75))
        cut = always_redraw(lambda: dashed(axes.c2p(c.get_value(), 0), axes.c2p(c.get_value(), 0.25), WHITE))
        cv = label("critical value", 22, WHITE)
        cv.add_updater(lambda m: m.next_to(axes.c2p(c.get_value(), 0.25), UP, buff=0.08))
        a_num = named(R"\alpha =", lambda: float(binom.sf(k(), n, 0.25)), [3.6, -0.6, 0], color=WARN)
        b_num = named(R"\beta =", lambda: float(binom.cdf(k(), n, 0.5)), [3.6, -1.15, 0], color=CALM)
        self.add(cut, cv)
        self.play(FadeIn(teal.copy().clear_updaters(), run_time=0.6), FadeIn(red.copy().clear_updaters(), run_time=0.6))
        self.clear()
        self.add(head, people, who, heads, rule, axes, marks, b0, b1, t0, t1, teal, red, cut, cv)
        self.play(FadeIn(a_num), FadeIn(b_num))
        r1 = row(0, ["20", "X > 8", "%.4f" % binom.sf(8, n, 0.25), "%.4f" % binom.cdf(8, n, 0.5)])
        self.play(FadeIn(r1))
        self.wait(1.5)

        self.play(c.animate.set_value(7.5), run_time=2.0)
        r2 = row(1, ["20", "X > 7", "%.4f" % binom.sf(7, n, 0.25), "%.4f" % binom.cdf(7, n, 0.5)])
        self.play(FadeIn(r2))
        up = Tex(R"\alpha \uparrow\quad \beta \downarrow").scale(0.7).set_color(INK).move_to([4.4, -2.0, 0])
        self.play(Write(up))
        self.wait(2.0)

        # n = 100
        for m in (a_num[1], b_num[1], red, teal, cut, cv):
            m.clear_updaters()
        self.play(*[FadeOut(m) for m in (axes, marks, b0, b1, t0, t1, red, teal, cut, cv, a_num, b_num, up, who)])
        big = crowd(100, 5, 20, height=0.3, buff=0.06, seed=4)
        big.move_to(people).align_to(people, UP)
        who2 = label("n = 100", 26, GREY_B).next_to(big, RIGHT, buff=0.2).align_to(big, DOWN)
        self.play(LaggedStartMap(FadeIn, Group(*big[20:]), lag_ratio=0.01), FadeIn(who2), run_time=1.5)
        self.remove(people)
        self.add(big)

        n2, cut2 = 100, 36.5
        xs2 = list(range(8, 70))
        ax2 = shifted_axes(6, 70, 0.1, 11.0, 2.3, [-0.4, -2.3, 0])
        marks2 = x_marks(ax2, [10, 25, 36.5, 50, 65], ["10", "25", "36.5", "50", "65"])
        g0 = bars(ax2, xs2, binom.pmf(xs2, n2, 0.25), ACCENT, 0.3)
        g1 = bars(ax2, xs2, binom.pmf(xs2, n2, 0.5), MEAN_COLOR, 0.3)
        red2 = bars(ax2, [x for x in xs2 if x > cut2], [binom.pmf(x, n2, 0.25) for x in xs2 if x > cut2], WARN, 0.95)
        teal2 = bars(ax2, [x for x in xs2 if x < cut2], [binom.pmf(x, n2, 0.5) for x in xs2 if x < cut2], CALM, 0.95)
        line2 = dashed(ax2.c2p(cut2, 0), ax2.c2p(cut2, 0.1), WHITE)
        u0 = Tex(R"p = \tfrac14").scale(0.65).set_color(ACCENT).next_to(ax2.c2p(25, 0.092), UP, buff=0.08)
        u1 = Tex(R"p = \tfrac12").scale(0.65).set_color(MEAN_COLOR).next_to(ax2.c2p(50, 0.08), UP, buff=0.08)
        self.play(ShowCreation(ax2), FadeIn(marks2), FadeIn(g0), FadeIn(g1), FadeIn(u0), FadeIn(u1))
        self.play(ShowCreation(line2), FadeIn(red2), FadeIn(teal2))
        z0 = round((cut2 - 25) / sqrt(100 * 0.25 * 0.75), 2)
        z1 = round((cut2 - 50) / sqrt(100 * 0.5 * 0.5), 2)
        r3 = row(2, ["100", "X > 36", "%.4f" % norm.sf(z0), "%.4f" % norm.cdf(z1)])
        self.play(FadeIn(r3))
        down = Tex(R"\alpha \downarrow\quad \beta \downarrow").scale(0.7).set_color(INK).next_to(r3, DOWN, buff=0.25).align_to(r3, RIGHT)
        self.play(Write(down), FlashAround(r3, color=MEAN_COLOR, buff=0.1))
        self.wait(3.5)


# ─────────────────────────────────────────────────────────────
# 3. 검정력 — 9쪽 (β 계산) 앞
# ─────────────────────────────────────────────────────────────
class PowerAgainstAlternatives(InteractiveScene):
    """남학생 몸무게. H₀: μ = 68, σ = 3.6, n = 64 이면 σ_X̄ = 0.45, 67 ≤ x̄ ≤ 69 에서 기각하지 않는다(α = 0.0264).
    참 평균을 70 에서 68.5 로 옮기면 β = P(67 ≤ X̄ ≤ 69) 가 0.0132 에서 0.8661 로 커지고 검정력 1 − β 는 줄어든다."""

    def construct(self):
        head = slide_title("Power of a Test")
        self.play(FadeIn(head[0]), ShowCreation(head[1]))
        mu0, se, lo, hi = 68.0, 3.6 / sqrt(64), 67.0, 69.0
        alpha = 2 * float(norm.sf(round((hi - mu0) / se, 2)))

        people = crowd(64, 4, 16, height=0.27, buff=0.05, seed=6).move_to([-4.3, 1.85, 0])
        who = label("n = 64 students", 24, GREY_B).next_to(people, RIGHT, buff=0.3).align_to(people, UP)
        se_tex = Tex(R"\sigma_{\bar X} = \frac{3.6}{\sqrt{64}} = 0.45").scale(0.6).set_color(GREY_B)
        se_tex.next_to(who, DOWN, buff=0.2).align_to(who, LEFT)
        self.play(LaggedStartMap(FadeIn, people, lag_ratio=0.01), FadeIn(who), Write(se_tex), run_time=1.2)

        axes = shifted_axes(65.6, 71.6, 1.0, 9.6, 2.9, [-2.0, -1.85, 0])
        marks = x_marks(axes, [66, 67, 68, 69, 70, 71])

        def f0(x):
            return npdf(x, mu0, se)

        g0 = curve(axes, f0, 65.6, 71.6, ACCENT)
        h0 = Tex(R"H_0:\ \mu = 68").scale(0.65).set_color(ACCENT).next_to(axes.c2p(66.9, 0.75), LEFT, buff=0.1)
        self.play(ShowCreation(axes), FadeIn(marks))
        self.play(ShowCreation(g0), Write(h0))
        cuts = VGroup(dashed(axes.c2p(lo, 0), axes.c2p(lo, 1.0), WHITE), dashed(axes.c2p(hi, 0), axes.c2p(hi, 1.0), WHITE))
        tails = VGroup(region(axes, f0, 65.6, lo, WARN, 0.9), region(axes, f0, hi, 71.6, WARN, 0.9))
        a_tex = Tex(R"\alpha = %.4f" % alpha).scale(0.7).set_color(WARN).move_to([5.0, 1.7, 0])
        self.play(ShowCreation(cuts), FadeIn(tails), Write(a_tex))
        self.wait(1.0)

        m = ValueTracker(70.0)

        def f1(x):
            return npdf(x, m.get_value(), se)

        def beta():
            z1 = round((lo - m.get_value()) / se, 2)
            z2 = round((hi - m.get_value()) / se, 2)
            return float(norm.cdf(z2) - norm.cdf(z1))

        g1 = always_redraw(lambda: curve(axes, f1, 65.6, 71.6, MEAN_COLOR))
        miss = always_redraw(lambda: region(axes, f1, lo, hi, CALM, 0.75))
        mu_tag = Tex(R"\mu").scale(0.75).set_color(MEAN_COLOR)
        mu_tag.add_updater(lambda t: t.next_to(axes.c2p(m.get_value(), 0.89), UP, buff=0.1))
        self.play(ShowCreation(g1.copy().clear_updaters()), run_time=1.0)
        self.clear()
        self.add(head, people, who, se_tex, axes, marks, tails, miss, g0, g1, h0, cuts, a_tex, mu_tag)

        mu_num = named(R"\text{true } \mu =", m.get_value, [4.7, 0.9, 0], places=2, color=MEAN_COLOR)
        b_num = named(R"\beta =", beta, [4.7, 0.2, 0], color=CALM)
        p_num = named(R"\text{power} = 1 - \beta =", lambda: 1 - beta(), [4.7, -0.5, 0], color=INK)
        for g in (mu_num, b_num, p_num):
            g.shift(RIGHT * (3.0 - g[0].get_left()[0]))
        # 검정력 막대
        track = Rectangle(width=0.5, height=2.2).set_stroke(GREY_C, 2).move_to([4.2, -2.3, 0])
        fill = always_redraw(lambda: Rectangle(width=0.5, height=max(2.2 * (1 - beta()), 1e-3)).set_fill(INK, 0.85).set_stroke(width=0)
                             .move_to(track.get_bottom(), aligned_edge=DOWN))
        p_lab = label("power", 22, GREY_B).next_to(track, RIGHT, buff=0.2)
        self.play(FadeIn(mu_num), FadeIn(b_num), FadeIn(p_num), FadeIn(track), FadeIn(p_lab))
        self.add(fill)
        self.wait(1.5)
        self.play(m.animate.set_value(68.5), run_time=6.0, rate_func=linear)
        self.wait(2.0)
        self.play(m.animate.set_value(70.0), run_time=3.0)
        self.play(m.animate.set_value(68.5), run_time=3.0)
        self.wait(3.0)


# ─────────────────────────────────────────────────────────────
# 4. 단측검정과 양측검정 — 11쪽 앞
# ─────────────────────────────────────────────────────────────
class OneAndTwoTailedRegions(InteractiveScene):
    """α = 0.05 를 오른쪽 꼬리(z > 1.645), 왼쪽 꼬리(z < −1.645), 양쪽 꼬리(|z| > 1.96)에 차례로 놓는다.
    같은 관측값 z = 1.80 이 오른쪽 단측검정에서는 기각역 안, 양측검정에서는 밖이다."""

    def construct(self):
        head = slide_title("One- and Two-Tailed Tests")
        self.play(FadeIn(head[0]), ShowCreation(head[1]))
        axes = density_axes((-3.6, 3.6, 1), (0, 0.45, 0.1), width=9.0, height=3.4).move_to([-2.2, -1.2, 0])
        marks = x_marks(axes, [-3, -2, -1, 0, 1, 2, 3])
        g = curve(axes, npdf, -3.6, 3.6, ACCENT)
        self.play(ShowCreation(axes), FadeIn(marks), ShowCreation(g))

        aL, aR = ValueTracker(1e-4), ValueTracker(0.05)

        def zR():
            return min(float(norm.isf(max(aR.get_value(), 1e-4))), 3.6)

        def zL():
            return max(float(norm.ppf(max(aL.get_value(), 1e-4))), -3.6)

        right = always_redraw(lambda: region(axes, npdf, zR(), 3.6, WARN, 0.9))
        left = always_redraw(lambda: region(axes, npdf, -3.6, zL(), WARN, 0.9))
        lines = always_redraw(lambda: VGroup(*[dashed(axes.c2p(z, 0), axes.c2p(z, 0.3), WARN) for z in (zL(), zR()) if abs(z) < 3.5]))
        self.add(left, right, lines)
        z_obs = 1.80
        obs = Dot(axes.c2p(z_obs, 0), radius=0.09).set_fill(MEAN_COLOR, 1)
        obs_tag = Tex(R"z = 1.80").scale(0.65).set_color(MEAN_COLOR).move_to(axes.c2p(2.7, 0.2))
        obs_line = Line(obs.get_center(), obs_tag.get_corner(DL) + DOWN * 0.05).set_stroke(MEAN_COLOR, 2)
        self.play(FadeIn(obs), ShowCreation(obs_line), Write(obs_tag))

        a_tex = Tex(R"\alpha = 0.05").scale(0.8).set_color(WARN).move_to([3.9, 1.9, 0])
        self.play(Write(a_tex))

        def state(h1, cv, reject):
            lines_ = VGroup(
                Tex(R"H_0:\ \theta = \theta_0").scale(0.75).set_color(ACCENT),
                Tex(h1).scale(0.75).set_color(MEAN_COLOR),
                Tex(cv).scale(0.65).set_color(WARN),
                Tex(R"\text{reject } H_0" if reject else R"\text{do not reject } H_0").scale(0.75).set_color(WARN if reject else CALM),
            ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            lines_.move_to([4.7, -0.3, 0]).align_to(a_tex, LEFT)
            return lines_

        s1 = state(R"H_1:\ \theta > \theta_0", R"\text{critical region } z > %.3f" % norm.isf(0.05), True)
        name1 = label("one-tailed test", 26, INK).next_to(s1, DOWN, buff=0.45).align_to(s1, LEFT)
        self.play(FadeIn(s1[:3]), FadeIn(name1))
        self.play(Write(s1[3]))
        self.wait(2.0)

        s2 = state(R"H_1:\ \theta < \theta_0", R"\text{critical region } z < %.3f" % norm.ppf(0.05), False)
        self.play(FadeOut(s1[1:]), run_time=0.4)
        self.play(aR.animate.set_value(1e-4), aL.animate.set_value(0.05), FadeIn(s2[1:3]), run_time=2.5)
        self.play(Write(s2[3]))
        self.wait(2.0)

        s3 = state(R"H_1:\ \theta \ne \theta_0", R"\text{critical region } |z| > %.2f" % norm.isf(0.025), False)
        name3 = label("two-tailed test", 26, INK).move_to(name1).align_to(name1, LEFT)
        half = Tex(R"\tfrac{\alpha}{2} = 0.025\ \text{each tail}").scale(0.6).set_color(WARN).next_to(name3, DOWN, buff=0.25).align_to(name3, LEFT)
        self.play(FadeOut(s2[1:]), FadeOut(name1), run_time=0.4)
        self.play(aR.animate.set_value(0.025), aL.animate.set_value(0.025), FadeIn(s3[1:3]), FadeIn(name3), run_time=2.5)
        self.play(Write(half))
        self.play(Write(s3[3]))
        self.play(FlashAround(obs_tag, color=MEAN_COLOR, buff=0.1))
        self.wait(3.5)


# ─────────────────────────────────────────────────────────────
# 5. P-값 — 14쪽 (정의 10.5) 앞
# ─────────────────────────────────────────────────────────────
class PValueAsTailArea(InteractiveScene):
    """H₀: μ = 68, σ_X̄ = 0.45. 관측된 x̄ 가 68.3 → 68.7 → 68.9 → 69.3 으로 나갈수록 양쪽 꼬리 넓이
    P = 2P(Z > |z|) 가 줄고, α = 0.05 의 임계값 ±1.96 을 넘는 순간 P < α 가 된다."""

    def construct(self):
        head = slide_title("P-Value")
        self.play(FadeIn(head[0]), ShowCreation(head[1]))
        mu0, se = 68.0, 3.6 / sqrt(64)

        people = crowd(64, 4, 16, height=0.27, buff=0.05, seed=6).move_to([-4.3, 1.85, 0])
        who = label("n = 64 students", 24, GREY_B).next_to(people, RIGHT, buff=0.3).align_to(people, UP)
        h0 = Tex(R"H_0:\ \mu = 68\qquad H_1:\ \mu \ne 68").scale(0.65).set_color(ACCENT).next_to(who, DOWN, buff=0.2).align_to(who, LEFT)
        self.play(LaggedStartMap(FadeIn, people, lag_ratio=0.01), FadeIn(who), Write(h0), run_time=1.2)

        axes = density_axes((-3.6, 3.6, 1), (0, 0.45, 0.1), width=9.0, height=3.0).move_to([-2.2, -1.7, 0])
        marks = x_marks(axes, [-3, -2, -1, 0, 1, 2, 3])
        g = curve(axes, npdf, -3.6, 3.6, ACCENT)
        z_name = Tex(R"z = \frac{\bar x - 68}{0.45}").scale(0.6).set_color(GREY_B).next_to(axes.c2p(-3.4, 0.36), RIGHT, buff=0)
        self.play(ShowCreation(axes), FadeIn(marks), ShowCreation(g), Write(z_name))

        xb = ValueTracker(68.3)

        def z():
            return (xb.get_value() - mu0) / se

        def p():
            return 2 * float(norm.sf(abs(z())))

        zc = float(norm.isf(0.025))
        crit = VGroup(*[dashed(axes.c2p(s * zc, 0), axes.c2p(s * zc, 0.3), WARN) for s in (-1, 1)])
        crit_tag = Tex(R"\alpha = 0.05:\ \pm %.2f" % zc).scale(0.55).set_color(WARN).next_to(axes.c2p(zc, 0.3), UP, buff=0.08)
        tails = always_redraw(lambda: VGroup(region(axes, npdf, -3.6, -abs(z()), MEAN_COLOR, 0.85),
                                             region(axes, npdf, abs(z()), 3.6, MEAN_COLOR, 0.85)))
        obs = always_redraw(lambda: Dot(axes.c2p(z(), 0), radius=0.09).set_fill(MEAN_COLOR, 1))
        self.add(tails, obs)
        x_num = named(R"\bar x =", xb.get_value, [4.3, 1.0, 0], places=2, color=INK)
        z_num = named(R"z =", z, [4.3, 0.4, 0], places=2, color=INK)
        p_num = named(R"P = 2P(Z > |z|) =", p, [4.3, -0.3, 0], color=MEAN_COLOR, scale=0.65)
        for grp in (x_num, z_num, p_num):
            grp.shift(RIGHT * (2.8 - grp[0].get_left()[0]))
        self.play(FadeIn(x_num), FadeIn(z_num), FadeIn(p_num))
        self.wait(1.5)
        self.play(ShowCreation(crit), Write(crit_tag))
        verdict = verdicts([4.6, -1.4, 0], lambda: p() < 0.05)
        cmp_yes = Tex(R"P < \alpha").scale(0.75).set_color(WARN).move_to([4.6, -2.0, 0])
        cmp_no = Tex(R"P > \alpha").scale(0.75).set_color(CALM).move_to([4.6, -2.0, 0])
        cmp_yes.add_updater(lambda t: t.set_opacity(1.0 if p() < 0.05 else 0.0))
        cmp_no.add_updater(lambda t: t.set_opacity(0.0 if p() < 0.05 else 1.0))
        self.add(verdict, cmp_yes, cmp_no)
        self.wait(1.5)
        for target, pause in ((68.7, 1.5), (68.9, 2.0), (69.3, 2.0), (68.6, 1.0), (69.3, 3.0)):
            self.play(xb.animate.set_value(target), run_time=2.5)
            self.wait(pause)


# ─────────────────────────────────────────────────────────────
# 6. 검정과 신뢰구간 — 20쪽 앞
# ─────────────────────────────────────────────────────────────
class TestAndConfidenceInterval(InteractiveScene):
    """x̄ = 68.5, σ_X̄ = 0.45 의 95 % 신뢰구간은 68.5 ± 1.96(0.45). 귀무가설의 μ₀ 를 움직일 때,
    μ₀ 가 구간 안이면 |z| < 1.96 이라 기각하지 않고 구간 밖으로 나가면 기각한다."""

    def construct(self):
        head = slide_title("Test and Confidence Interval")
        self.play(FadeIn(head[0]), ShowCreation(head[1]))
        xbar, se = 68.5, 3.6 / sqrt(64)
        zc = float(norm.isf(0.025))
        half = zc * se

        axes = shifted_axes(65.8, 71.2, 1.25, 9.4, 3.3, [-2.2, -1.15, 0])
        marks = x_marks(axes, [66, 67, 68, 69, 70, 71])
        self.play(ShowCreation(axes), FadeIn(marks))

        # 고정된 것: x̄ 와 신뢰구간
        dot = Dot(axes.c2p(xbar, 1.1), radius=0.09).set_fill(ACCENT, 1)
        bar = Line(axes.c2p(xbar - half, 1.1), axes.c2p(xbar + half, 1.1)).set_stroke(ACCENT, 7)
        caps = VGroup(*[Line(axes.c2p(v, 1.04), axes.c2p(v, 1.16)).set_stroke(ACCENT, 3) for v in (xbar - half, xbar + half)])
        drops = VGroup(*[dashed(axes.c2p(v, 0), axes.c2p(v, 1.1), ACCENT) for v in (xbar - half, xbar + half)])
        x_tag = Tex(R"\bar x = 68.5").scale(0.6).set_color(ACCENT).next_to(dot, UP, buff=0.12)
        ci_name = label("95% confidence interval", 24, ACCENT).move_to([-3.2, 2.1, 0])
        ci_tex = Tex(R"\bar x \pm (1.96)(0.45):\quad %.2f < \mu < %.2f" % (xbar - half, xbar + half)).scale(0.6).set_color(ACCENT)
        ci_tex.next_to(ci_name, DOWN, buff=0.15).align_to(ci_name, LEFT)
        self.play(FadeIn(dot), Write(x_tag))
        self.play(ShowCreation(bar), FadeIn(caps), FadeIn(ci_name), Write(ci_tex))
        self.play(ShowCreation(drops))
        self.wait(1.0)

        m = ValueTracker(68.0)

        def f(x):
            return npdf(x, m.get_value(), se)

        def z():
            return (xbar - m.get_value()) / se

        g = always_redraw(lambda: curve(axes, f, 65.8, 71.2, MEAN_COLOR))
        tails = always_redraw(lambda: VGroup(region(axes, f, 65.8, m.get_value() - half, WARN, 0.85),
                                             region(axes, f, m.get_value() + half, 71.2, WARN, 0.85)))
        mu_tag = tick_tag(axes, m.get_value, R"\mu_0", MEAN_COLOR, buff=0.45, scale=0.75)
        mu_line = always_redraw(lambda: dashed(axes.c2p(m.get_value(), 0), axes.c2p(m.get_value(), 0.89), MEAN_COLOR))
        probe = always_redraw(lambda: Dot(axes.c2p(xbar, 0), radius=0.08).set_fill(ACCENT, 1))
        self.add(tails, g, mu_line, mu_tag, probe)
        h_num = named(R"H_0:\ \mu_0 =", m.get_value, [4.6, 1.6, 0], places=2, color=MEAN_COLOR)
        z_num = named(R"z = \frac{\bar x - \mu_0}{0.45} =", z, [4.6, 0.7, 0], places=2, color=INK)
        for grp in (h_num, z_num):
            grp.shift(RIGHT * (3.1 - grp[0].get_left()[0]))
        verdict = verdicts([4.7, -0.3, 0], lambda: abs(z()) > zc)
        self.play(FadeIn(h_num), FadeIn(z_num))
        self.add(verdict)
        self.wait(1.5)
        for target, rt, pause in ((69.2, 2.5, 1.5), (69.8, 2.0, 2.0), (67.2, 4.0, 2.0), (67.8, 2.0, 1.5), (69.38, 3.0, 1.0), (69.6, 1.5, 3.0)):
            self.play(m.animate.set_value(target), run_time=rt)
            self.wait(pause)


# ─────────────────────────────────────────────────────────────
# 7. 표본 크기의 선택 — 34쪽 (10.6) 앞
# ─────────────────────────────────────────────────────────────
class SampleSizeForPower(InteractiveScene):
    """H₀: μ = 68 대 H₁: μ > 68, σ = 5, α = 0.05. 참 평균이 70(δ = 2)일 때 n 을 4 에서 54 로 키우면 두 표집분포가
    좁아지고 임계값 68 + 1.645σ/√n 이 68 쪽으로 온다. β 는 n = 54 에서 0.10 아래로 내려간다 —
    n = (z_α + z_β)²σ²/δ² = 53.5. (예제 10.7 과 다른 δ · β 를 썼다.)"""

    def construct(self):
        head = slide_title("Choice of Sample Size")
        self.play(FadeIn(head[0]), ShowCreation(head[1]))
        mu0, mu1, sig = 68.0, 70.0, 5.0
        za, zb = round(float(norm.isf(0.05)), 3), round(float(norm.isf(0.10)), 3)
        n_need = (za + zb) ** 2 * sig ** 2 / (mu1 - mu0) ** 2
        n_max = int(np.ceil(n_need))
        n = ValueTracker(4)

        def se():
            return sig / sqrt(n.get_value())

        def crit():
            return mu0 + za * se()

        def beta():
            return float(norm.cdf((crit() - mu1) / se()))

        people = crowd(n_max, 3, 18, height=0.3, buff=0.05, seed=7).move_to([-3.6, 1.9, 0])
        for i, mob in enumerate(people):
            mob.add_updater(lambda t, i=i: t.set_opacity(1.0 if i < int(n.get_value()) else 0.12))
        n_num = named(R"n =", lambda: float(int(n.get_value())), [0.9, 2.2, 0], places=0, color=INK, scale=0.8)
        hyp = Tex(R"H_0:\ \mu = 68\quad H_1:\ \mu > 68\quad \sigma = 5").scale(0.6).set_color(GREY_B).move_to([4.2, 2.3, 0])
        self.play(FadeIn(people), FadeIn(n_num), Write(hyp))

        axes = shifted_axes(62, 76, 0.62, 9.0, 2.9, [-2.4, -1.55, 0])
        marks = x_marks(axes, [64, 66, 68, 70, 72, 74])
        g0 = always_redraw(lambda: curve(axes, lambda x: npdf(x, mu0, se()), 62, 76, ACCENT))
        g1 = always_redraw(lambda: curve(axes, lambda x: npdf(x, mu1, se()), 62, 76, MEAN_COLOR))
        a_reg = always_redraw(lambda: region(axes, lambda x: npdf(x, mu0, se()), crit(), 76, WARN, 0.85))
        b_reg = always_redraw(lambda: region(axes, lambda x: npdf(x, mu1, se()), 62, crit(), CALM, 0.75))
        cut = always_redraw(lambda: dashed(axes.c2p(crit(), 0), axes.c2p(crit(), 0.62), WHITE))
        cv = label("critical value", 22, WHITE)
        cv.add_updater(lambda t: t.next_to(axes.c2p(crit(), 0.62), UP, buff=0.06))
        t0 = Tex(R"\mu = 68").scale(0.6).set_color(ACCENT).next_to(axes.c2p(66.6, 0), DOWN, buff=0.45)
        t1 = Tex(R"\mu = 70").scale(0.6).set_color(MEAN_COLOR).next_to(axes.c2p(71.4, 0), DOWN, buff=0.45)
        self.play(ShowCreation(axes), FadeIn(marks), FadeIn(t0), FadeIn(t1))
        self.add(b_reg, a_reg, g0, g1, cut, cv)
        self.wait(0.5)

        a_tex = Tex(R"\alpha = 0.05").scale(0.7).set_color(WARN).move_to([3.7, 1.2, 0])
        b_num = named(R"\beta =", beta, [4.6, 0.6, 0], color=CALM)
        p_num = named(R"\text{power} =", lambda: 1 - beta(), [4.6, 0.0, 0], color=INK)
        goal = Tex(R"\text{target: } \beta \le 0.10").scale(0.65).set_color(MEAN_COLOR).move_to([4.6, -0.7, 0])
        for grp in (b_num, p_num):
            grp.shift(RIGHT * (a_tex.get_left()[0] - grp[0].get_left()[0]))
        goal.align_to(a_tex, LEFT)
        self.play(Write(a_tex), FadeIn(b_num), FadeIn(p_num))
        self.play(Write(goal))
        self.wait(1.5)
        self.play(n.animate.set_value(16), run_time=3.0, rate_func=linear)
        self.wait(1.0)
        self.play(n.animate.set_value(36), run_time=3.0, rate_func=linear)
        self.wait(1.0)
        self.play(n.animate.set_value(n_max), run_time=3.0, rate_func=linear)
        self.play(FlashAround(b_num, color=CALM, buff=0.1))
        self.wait(1.0)
        form = Tex(R"n = \frac{(z_\alpha + z_\beta)^2\sigma^2}{\delta^2}").scale(0.62).set_color(INK).move_to([4.6, -1.7, 0]).align_to(a_tex, LEFT)
        val = Tex(R"= \frac{(%.3f + %.3f)^2 (5)^2}{(2)^2} = %.1f" % (za, zb, n_need)).scale(0.55).set_color(INK)
        val.next_to(form, DOWN, buff=0.2).align_to(a_tex, LEFT)
        self.play(Write(form))
        self.play(Write(val))
        self.wait(3.5)


# ─────────────────────────────────────────────────────────────
# 8. 적합도 검정 — 51쪽 (10.11) 앞, 표 10.4
# ─────────────────────────────────────────────────────────────
class GoodnessOfFitDie(InteractiveScene):
    """주사위 120회(표 10.4). 관측도수 20, 22, 17, 18, 19, 24 를 기대도수 20 과 견주어 칸마다 (o − e)²/e 를 더하면
    χ² = 1.7. 자유도 5 의 χ²₀.₀₅ = 11.070 보다 작아 기각하지 않는다."""
    OBS = [20, 22, 17, 18, 19, 24]

    def construct(self):
        head = slide_title("Goodness-of-Fit Test")
        self.play(FadeIn(head[0]), ShowCreation(head[1]))
        obs, e = self.OBS, 20.0
        terms = [(o - e) ** 2 / e for o in obs]
        crit = float(chi2.isf(0.05, 5))

        h0 = Tex(R"H_0:\ f(x) = \tfrac16,\ \ x = 1, \ldots, 6").scale(0.65).set_color(ACCENT).move_to([-3.6, 2.35, 0])
        tosses = label("120 tosses", 24, GREY_B).next_to(h0, RIGHT, buff=0.5)
        self.play(Write(h0), FadeIn(tosses))

        axes = density_axes((0.3, 6.7, 1), (0, 28, 5), width=6.4, height=2.8).move_to([-3.4, 0.3, 0])
        dice = Group(*[die_face(k, size=0.42).next_to(axes.c2p(k, 0), DOWN, buff=0.12) for k in range(1, 7)])
        exp_line = dashed(axes.c2p(0.3, e), axes.c2p(6.7, e), MEAN_COLOR)
        exp_tag = Tex(R"e_i = 20").scale(0.6).set_color(MEAN_COLOR).next_to(exp_line, RIGHT, buff=0.1)
        self.play(ShowCreation(axes), FadeIn(dice))
        self.play(ShowCreation(exp_line), Write(exp_tag))
        b = bars(axes, range(1, 7), obs, ACCENT, 0.55, half=0.3)
        o_tags = VGroup(*[Tex(str(o)).scale(0.6).set_color(WHITE).next_to(r.get_top(), DOWN, buff=0.45) for r, o in zip(b, obs)])
        o_name = Tex(R"o_i").scale(0.6).set_color(ACCENT).next_to(o_tags[0], LEFT, buff=0.45)
        self.play(LaggedStartMap(GrowFromEdge, b, edge=DOWN, lag_ratio=0.1), FadeIn(o_tags), FadeIn(o_name))
        self.wait(1.0)

        # 칸마다 (o − e)²/e
        total = ValueTracker(0.0)
        chi_num = named(R"\chi^2 = \sum_i \frac{(o_i - e_i)^2}{e_i} =", total.get_value, [-3.6, -3.35, 0], places=2, color=MEAN_COLOR, scale=0.65)
        self.play(FadeIn(chi_num))
        run = 0.0
        for k, t in enumerate(terms):
            gap = Line(axes.c2p(k + 1, e), axes.c2p(k + 1, obs[k])).set_stroke(WARN, 6)
            cell = Tex("%.2f" % t).scale(0.6).set_color(WARN if t > 0 else GREY_B).next_to(dice[k], DOWN, buff=0.3)
            run += t
            self.play(ShowCreation(gap), FadeIn(cell), total.animate.set_value(run), run_time=0.7)
        self.wait(1.5)

        # χ²(5) 분포
        ax2 = density_axes((0, 16, 2), (0, 0.17, 0.05), width=5.2, height=2.4).move_to([3.9, 0.4, 0])
        marks2 = x_marks(ax2, [0, 4, 8, 12, 16])

        def f(x):
            return float(chi2.pdf(x, 5))

        g = curve(ax2, f, 0.01, 16, ACCENT)
        name = Tex(R"\chi^2\ \text{distribution},\ v = 6 - 1 = 5").scale(0.55).set_color(ACCENT).next_to(ax2, UP, buff=0.1)
        tail = region(ax2, f, crit, 16, WARN, 0.9)
        c_line = dashed(ax2.c2p(crit, 0), ax2.c2p(crit, 0.1), WARN)
        c_tag = Tex(R"\chi^2_{0.05} = %.3f" % crit).scale(0.55).set_color(WARN).next_to(c_line, UP, buff=0.06)
        self.play(ShowCreation(ax2), FadeIn(marks2), ShowCreation(g), Write(name))
        self.play(FadeIn(tail), ShowCreation(c_line), Write(c_tag))
        spot = Dot(ax2.c2p(run, 0), radius=0.09).set_fill(MEAN_COLOR, 1)
        s_tag = Tex("%.1f" % run).scale(0.6).set_color(MEAN_COLOR).next_to(spot, UP, buff=0.5)
        s_line = Line(spot.get_center(), s_tag.get_bottom() + DOWN * 0.04).set_stroke(MEAN_COLOR, 2)
        moving = chi_num[1].copy().clear_updaters()
        self.play(moving.animate.move_to(s_tag).set_opacity(0), FadeIn(spot), ShowCreation(s_line), FadeIn(s_tag))
        self.remove(moving)
        cmp = Tex(R"%.1f < %.3f" % (run, crit)).scale(0.7).set_color(INK).move_to([3.9, -1.9, 0])
        out = Tex(R"\text{do not reject } H_0").scale(0.75).set_color(CALM).next_to(cmp, DOWN, buff=0.25)
        self.play(Write(cmp))
        self.play(Write(out))
        self.wait(3.5)


# ─────────────────────────────────────────────────────────────
# 9. 독립성 검정 — 55쪽 (10.12) 앞, 표 10.6 · 10.7
# ─────────────────────────────────────────────────────────────
class IndependenceExpectedCounts(InteractiveScene):
    """일리노이 유권자 1000명(표 10.6). 치토 한 마리가 10명이다 — 소득 수준은 색, 찬반은 자세(찬성 앞모습, 반대 뒷모습).
    기대도수는 (열 합)(행 합)/(전체 합) — 336 × 598/1000 = 200.9. χ² = 7.85 > χ²₀.₀₅ = 5.991 (v = 2) 이라 독립을 기각한다."""
    OBS = [[182, 213, 203], [154, 138, 110]]
    ICONS = [[18, 21, 20], [16, 14, 11]]      # 10명에 한 마리(합 100, 최대 나머지 방식)
    TINTS = ["teal", None, "gold"]
    NAMES = ["Low", "Medium", "High"]

    def construct(self):
        head = slide_title("Test for Independence")
        self.play(FadeIn(head[0]), ShowCreation(head[1]))
        o = np.array(self.OBS, dtype=float)
        rows, cols, tot = o.sum(axis=1), o.sum(axis=0), o.sum()
        e = np.round(np.outer(rows, cols) / tot, 1)           # 교재처럼 소수 첫째 자리까지
        chi = float(((o - e) ** 2 / e).sum())
        crit = float(chi2.isf(0.05, 2))

        everyone = crowd(100, 5, 20, height=0.3, buff=0.05, seed=8).move_to([-3.6, 1.2, 0])
        who = label("1000 voters", 24, GREY_B).next_to(everyone, DOWN, buff=0.2)
        unit = label("1 icon = 10 voters", 20, GREY_B).next_to(who, DOWN, buff=0.12)
        self.play(LaggedStartMap(FadeIn, everyone, lag_ratio=0.005), FadeIn(who), FadeIn(unit), run_time=1.5)
        self.wait(0.8)

        # 소득(색) × 찬반(자세) 로 가른다
        blocks = Group()
        col_tags = VGroup()
        for j in range(3):
            pro = Group(*[chito("front", self.TINTS[j], 0.27) for _ in range(self.ICONS[0][j])]).arrange_in_grid(n_cols=6, buff=0.05)
            con = Group(*[chito("back", self.TINTS[j], 0.27) for _ in range(self.ICONS[1][j])]).arrange_in_grid(n_cols=6, buff=0.05)
            pro.move_to([-5.3 + 1.95 * j, 1.0, 0], aligned_edge=UP)
            con.move_to([-5.3 + 1.95 * j, -1.3, 0], aligned_edge=UP)
            blocks.add(pro, con)
            col_tags.add(label(self.NAMES[j], 22, GREY_B).move_to([-5.3 + 1.95 * j, 1.35, 0]))
        income = label("income level", 22, GREY_B).move_to([-3.35, 1.85, 0])
        r_for = label("for", 22, INK).rotate(PI / 2).move_to([-6.6, 0.4, 0])
        r_against = label("against", 22, INK).rotate(PI / 2).move_to([-6.6, -1.8, 0])
        split = Line([-6.8, -1.1, 0], [-0.3, -1.1, 0]).set_stroke(GREY_C, 1.5)
        self.play(FadeOut(everyone), FadeOut(who), FadeOut(unit))
        self.play(LaggedStart(*[FadeIn(g, lag_ratio=0.02) for g in blocks], lag_ratio=0.25),
                  FadeIn(col_tags), FadeIn(income), FadeIn(r_for), FadeIn(r_against), ShowCreation(split), run_time=3.0)
        self.wait(1.5)

        # 분할표
        w, h, x0, y0 = 1.2, 0.85, 1.9, 1.5
        heads_c = self.NAMES + ["Total"]
        heads_r = ["for", "against", "Total"]
        grid = VGroup()
        for c, t in enumerate(heads_c):
            grid.add(label(t, 20, GREY_B).move_to([x0 + w * c, y0, 0]))
        for r, t in enumerate(heads_r):
            grid.add(label(t, 20, GREY_B).move_to([x0 - 1.15, y0 - h * (r + 1), 0]))
        frame = VGroup(Line([x0 - 1.8, y0 - 0.4, 0], [x0 + w * 3.6, y0 - 0.4, 0]), Line([x0 - 1.8, y0 - h * 2.5, 0], [x0 + w * 3.6, y0 - h * 2.5, 0]),
                       Line([x0 + w * 2.5, y0 + 0.3, 0], [x0 + w * 2.5, y0 - h * 3.4, 0])).set_stroke(GREY_C, 1.5)
        cells = [[Tex("%d" % o[r][c]).scale(0.65).set_color(INK).move_to([x0 + w * c, y0 - h * (r + 1) + 0.12, 0]) for c in range(3)] for r in range(2)]
        r_tot = [Tex("%d" % v).scale(0.65).set_color(ACCENT).move_to([x0 + w * 3, y0 - h * (r + 1), 0]) for r, v in enumerate(rows)]
        c_tot = [Tex("%d" % v).scale(0.65).set_color(ACCENT).move_to([x0 + w * c, y0 - h * 3, 0]) for c, v in enumerate(cols)]
        g_tot = Tex("%d" % tot).scale(0.65).set_color(ACCENT).move_to([x0 + w * 3, y0 - h * 3, 0])
        self.play(FadeIn(grid), ShowCreation(frame))
        self.play(LaggedStart(*[FadeIn(t) for line in cells for t in line], lag_ratio=0.15))
        self.play(LaggedStart(*[FadeIn(t) for t in r_tot + c_tot + [g_tot]], lag_ratio=0.1))
        self.wait(1.0)

        # 기대도수 — 첫 칸의 계산을 보이고 나머지를 채운다
        calc = Tex(R"e = \frac{(\text{column total})(\text{row total})}{\text{grand total}} = \frac{(336)(598)}{1000} = %.1f" % e[0][0])
        calc.scale(0.52).set_color(MEAN_COLOR).move_to([3.6, -2.0, 0])
        e_cells = [[Tex("(%.1f)" % e[r][c]).scale(0.5).set_color(MEAN_COLOR).next_to(cells[r][c], DOWN, buff=0.08) for c in range(3)] for r in range(2)]
        boxes = VGroup(SurroundingRectangle(c_tot[0], buff=0.08), SurroundingRectangle(r_tot[0], buff=0.08), SurroundingRectangle(g_tot, buff=0.08)).set_stroke(MEAN_COLOR, 2)
        self.play(ShowCreation(boxes))
        self.play(Write(calc))
        self.play(FadeIn(e_cells[0][0], shift=UP * 0.2))
        self.wait(1.0)
        self.play(FadeOut(boxes), LaggedStart(*[FadeIn(e_cells[r][c]) for r in range(2) for c in range(3) if (r, c) != (0, 0)], lag_ratio=0.2))
        self.wait(1.5)

        total = ValueTracker(0.0)
        chi_num = named(R"\chi^2 = \sum_i \frac{(o_i - e_i)^2}{e_i} =", total.get_value, [2.6, -2.0, 0], places=2, color=WARN, scale=0.62)
        self.play(FadeOut(calc))
        self.play(FadeIn(chi_num))
        run = 0.0
        for r in range(2):
            for c in range(3):
                run += (o[r][c] - e[r][c]) ** 2 / e[r][c]
                self.play(FlashAround(VGroup(cells[r][c], e_cells[r][c]), color=WARN, buff=0.06), total.animate.set_value(run), run_time=0.7)
        self.wait(1.0)
        cmp = Tex(R"%.2f > \chi^2_{0.05} = %.3f\quad (v = (2-1)(3-1) = 2)" % (chi, crit)).scale(0.55).set_color(INK).move_to([3.4, -2.85, 0])
        out = Tex(R"\text{reject } H_0\ (\text{independence})").scale(0.7).set_color(WARN).next_to(cmp, DOWN, buff=0.2)
        self.play(Write(cmp))
        self.play(Write(out))
        self.wait(3.5)

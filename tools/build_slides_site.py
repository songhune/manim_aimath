# -*- coding: utf-8 -*-
"""클릭 진행형 영상 페이지를 만든다: 렌더(manim-slides --GL) → 변환(RevealJS 한 파일) → 목차·표.

    python tools/build_slides_site.py --chapter ps1_02 --module _2026/probstat/slides_ps1_02.py
    python tools/build_slides_site.py --chapter ps1_02 --module ... --only AdditionRule Combinations
    python tools/build_slides_site.py --chapter ps1_02 --module ... --skip-render      # 변환·목차만

만드는 것 (저장소 루트 기준)
    docs/<chapter>/<Scene>.html     씬마다 한 페이지 (영상 base64 내장, reveal.js 내장 → file:// 로도 열린다)
    docs/<chapter>/index.html       목차
    docs/<chapter>/pages.json       [{scene, title, url, slides}] — 덱에 링크를 넣을 때 읽는 표
    docs/index.html                 장 목록
    docs/.nojekyll

렌더 중간물(slides/, video)은 동기화 폴더 밖 $TMPDIR/manim_songhune_slides 에 둔다.
--GL 은 -w 를 스스로 넣으므로 다시 주지 않는다. 한 씬이 실패해도 다음 씬으로 간다.
"""
import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = Path(sys.executable)
MANIM_SLIDES = PY.parent / ("manim-slides.exe" if os.name == "nt" else "manim-slides")
if not MANIM_SLIDES.exists():
    # pip --user 로 깔면 Scripts 가 파이썬 옆이 아니라 AppData/Roaming 아래에 생긴다 (Windows, 2026-10-13).
    import shutil
    MANIM_SLIDES = Path(shutil.which("manim-slides") or MANIM_SLIDES)
STAGE = Path(os.environ.get("MANIM_STAGE_SLIDES", Path(tempfile.gettempdir()) / "manim_songhune_slides"))
SLIDES_DIR = STAGE / "slides"
VIDEO_DIR = STAGE / "video"
SITE = "https://songhune.github.io/manim_aimath"

# ── 과목·장 메타 ─────────────────────────────────────────────────────
# 장 이름의 앞머리(am, ps1)로 과목을 가른다. 새 장을 넣을 때 CHAPTER_TITLE 과
# SECTIONS 두 곳만 채우면 목차가 따라 만들어진다.
COURSE_OF_PREFIX = {"am": "aimath", "ps1": "probstat", "ps2": "probstat", "bd": "bigdata", "ml": "ml"}

COURSE = {
    "aimath": {
        "title": "AI기초수학",
        "sub": "아주대학교 2026-2",
        "how": "영상 하나를 동작 단위로 끊어 둔 페이지다. → 또는 스페이스(화면의 화살표 클릭)로 "
               "다음 단계, ←로 앞 단계. F를 누르면 전체 화면이다.",
        "steps": "단계",
        "back": "다른 장 보기",
    },
    "bigdata": {
        "title": "빅데이터개론및분석",
        "sub": "아주대학교 2026-2",
        "how": "영상 하나를 동작 단위로 끊어 둔 페이지다. → 또는 스페이스(화면의 화살표 클릭)로 "
               "다음 단계, ←로 앞 단계. F를 누르면 전체 화면이다.",
        "steps": "단계",
        "back": "다른 장 보기",
    },
    "ml": {
        "title": "기계학습기초",
        "sub": "아주대학교 2026-2",
        "how": "영상 하나를 동작 단위로 끊어 둔 페이지다. → 또는 스페이스(화면의 화살표 클릭)로 "
               "다음 단계, ←로 앞 단계. F를 누르면 전체 화면이다.",
        "steps": "단계",
        "back": "다른 장 보기",
    },
    "probstat": {
        "title": "Probability and Statistics",
        "sub": "Walpole 9e · Ajou University 2026 Fall",
        "how": "Each page is one animation split into steps. Press → or Space (or click the arrow) "
               "to play the next step; ← goes back. Fullscreen: F.",
        "steps": "steps",
        "back": "All chapters",
    },
}

CHAPTER_TITLE = {
    "am_00": "오리엔테이션 · 강좌소개",
    "am_01": "Chapter 01 · 연립선형방정식과 행렬",
    "am_02": "Chapter 02 · 가우스-조르당 소거법과 여러 가지 행렬",
    "am_03": "Chapter 03 · 벡터공간과 내적",
    "am_04": "Chapter 04 · 선형변환과 랭크 정리",
    "am_05": "Chapter 05 · 고윳값과 케일리-해밀턴 정리",
    "am_06": "Chapter 06 · 행렬 분해",
    "am_09": "Chapter 09 · 편미분과 경사 하강법",
    "am_10": "Chapter 10 · 확률과 확률분포",
    "bd_05": "Chapter 05 · 오픈 API를 이용한 빅데이터 크롤링",
    "ml_03": "Chapter 03 · 회귀 알고리즘과 모델 규제",
    "ps1_02": "Chapter 2 · Probability",
    "ps1_03": "Chapter 3 · Random Variables and Probability Distributions",
    "ps1_04": "Chapter 4 · Mathematical Expectation",
    "ps1_05": "Chapter 5 · Some Discrete Probability Distributions",
    "ps1_06": "Chapter 6 · Some Continuous Probability Distributions",
    "ps1_07": "Chapter 7 · Functions of Random Variables",
    "ps1_08": "Chapter 8 · Fundamental Sampling Distributions and Data Descriptions",
    "ps1_09": "Chapter 9 · One- and Two-Sample Estimation Problems",
    "ps2_10": "Chapter 10 · One- and Two-Sample Tests of Hypotheses",
}


def course_of(chapter):
    """장 이름에서 과목 열쇠를 얻는다. 모르는 앞머리는 확률통계로 둔다."""
    return COURSE_OF_PREFIX.get(chapter.split("_")[0], "probstat")


def load_pages(module_path):
    spec = importlib.util.spec_from_file_location("slides_module", module_path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(ROOT))
    os.environ.setdefault("MANIM_API", "manimgl")
    spec.loader.exec_module(mod)
    return list(mod.PAGES)


def env():
    e = dict(os.environ)
    e["MANIM_API"] = "manimgl"
    # 경로 구분자는 운영체제마다 다르다(맥·리눅스 ":", Windows ";").
    paths = [str(ROOT), str(ROOT / "legacy")] + ([e["PYTHONPATH"]] if e.get("PYTHONPATH") else [])
    e["PYTHONPATH"] = os.pathsep.join(paths)
    e["SLIDES_DIR"] = str(SLIDES_DIR)
    return e


def render(module, scene):
    cmd = [str(MANIM_SLIDES), "render", "--GL", module, scene + "Slides", "--hd",
           "--video_dir", str(VIDEO_DIR)]
    # custom_config.yml 의 mirror_module_path 는 원작자 맥 경로를 전제로 해서 다른 기기에서 멈춘다.
    # 그럴 때는 그 항목만 끈 사본을 MANIM_CONFIG_FILE 로 넘긴다.
    if os.environ.get("MANIM_CONFIG_FILE"):
        cmd += ["--config_file", os.environ["MANIM_CONFIG_FILE"]]
    log = STAGE / f"render_{scene}.log"
    with open(log, "w", encoding="utf-8") as fh:
        r = subprocess.run(cmd, cwd=ROOT, env=env(), stdout=fh, stderr=subprocess.STDOUT)
    return r.returncode == 0, log


def convert(scene, title, out_html):
    out_html.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(MANIM_SLIDES), "convert", "--folder", str(SLIDES_DIR), "--one-file", "--offline",
           "-ccontrols=true", "-cprogress=true", "-cslide_number=true", f"-ctitle={title}",
           scene + "Slides", str(out_html)]
    log = STAGE / f"convert_{scene}.log"
    with open(log, "w") as fh:
        r = subprocess.run(cmd, cwd=ROOT, env=env(), stdout=fh, stderr=subprocess.STDOUT)
    return r.returncode == 0 and out_html.exists(), log


def n_slides(scene, html=None):
    """단계 수. slides/ 의 json 이 있으면 그것을, 없으면(임시 폴더가 비워진 뒤) html 의 <section> 을 센다."""
    p = SLIDES_DIR / f"{scene}Slides.json"
    if p.exists():
        return len(json.loads(p.read_text(encoding="utf-8"))["slides"])
    if html and html.exists():
        return html.read_text(encoding="utf-8", errors="ignore").count("<section")
    return None


STYLE = """
body{margin:0;background:#111;color:#e8e8e8;font-family:-apple-system,'Apple SD Gothic Neo','Noto Sans KR',sans-serif}
main{max-width:860px;margin:0 auto;padding:36px 20px 60px}
h1{font-size:26px;margin:0 0 6px}p.sub{color:#9a9a9a;margin:0 0 26px;font-size:14px}
table{width:100%;border-collapse:collapse;font-size:15px}td,th{padding:9px 8px;border-bottom:1px solid #2a2a2a;text-align:left}
th{color:#9a9a9a;font-weight:500}td.n{color:#9a9a9a;width:2.5em}td.s{color:#9a9a9a;width:5em;text-align:right}
a{color:#8fd3ff;text-decoration:none}a:hover{text-decoration:underline}
tr.sec td{padding-top:22px;color:#f0c419;font-weight:600;border-bottom:none}
p.how{color:#bdbdbd;font-size:14px;line-height:1.6}
h2{font-size:19px;margin:34px 0 4px;color:#e8e8e8}
h2+p.sub{margin-bottom:12px}
"""

SECTIONS = {
    "am_00": [
        ("다루는 내용", ["CourseRoadmap"]),
        ("강의 개요", ["PixelsAreDiscrete", "ImageAsMatrix", "GradientDescentGlimpse"]),
    ],
    "am_01": [
        ("1.2 행렬의 정의", ["EntryNotation", "ArrayDimensions", "SquareMatrixDiagonal",
                          "Transpose", "SymmetricMatrix"]),
        ("1.3 행렬의 연산", ["MatrixAddition", "ScalarMultiple", "MatrixProduct",
                          "ProductOrder", "ProductShapeRule", "MatrixPower"]),
        ("1.4 행렬과 연립선형방정식의 관계", ["RowOperations", "EchelonForms"]),
        ("보충 · 곱이라 부르는 연산들", ["OneExampleThreeProducts", "CrossProduct",
                                "FrobeniusInner", "KroneckerProduct",
                                "ProductSizeMap"]),
    ],
    "am_02": [
        ("2.1 가우스-조르당 소거법", ["AugmentedMatrix", "GaussJordan"]),
        ("2.1 파이썬 코드 리뷰", ["RrefCodeReview"]),
        ("2.2 역행렬", ["InverseByRowOps", "SocksShoes", "InverseSolve"]),
        ("보충 · 행렬식 (수)", ["Determinant2x2", "DeterminantZero",
                           "Determinant3x3", "DeterminantRules"]),
        ("보충 · 행렬식과 역행렬이 하는 일", ["DeterminantGeometry",
                                   "DeterminantCollapse", "InverseAsUndo",
                                   "InverseDenominator"]),
        ("2.3 여러 가지 행렬", ["TransposeRules", "MatrixZoo"]),
        ("구름EDU 6~10번", ["GoormHstack", "GoormRrefSolve", "GoormMatrixPower",
                                       "GoormProductInverse", "GoormTriuTril"]),
    ],
    "am_03": [
        ("3.1 도입 · 좌표평면", ["VectorsOnCoordinatePlane", "VectorSpaceAsPlane"]),
        ("3.1 벡터와 벡터공간", ["VectorOperations", "ClosedUnderOperations", "SubspaceLine",
                          "LinearCombination", "IndependenceCollinear", "SpanLineToPlane",
                          "BasisDimension", "VectorNorm", "TriangleInequality"]),
        ("3.2 벡터의 내적", ["InnerProduct", "InnerProductCosine", "CauchySchwarz",
                        "OrthogonalPythagoras", "ProjectionOntoVector", "InnerProductFamily",
                        "HammingManhattan"]),
        ("3.3 벡터의 미분", ["Gradient", "Jacobian", "CosineOnUnitCircle", "HessianLaplacian"]),
    ],
    "am_04": [
        ("4.1 선형변환", ["LinearTransformationIntro", "NonlinearExamples", "BrokenArrowProblem", "ColumnsAreImages",
                       "StandardMatrixFromPair", "ReflectionTransform", "RotationTransform",
                       "CompositeTransform", "ReflectRotateOrder", "InverseTransform", "OrthogonalOperator",
                       "TransformationGallery"]),
        ("4.2 랭크 정리", ["ColumnSpaceNullSpace", "RowSpaceNullSpace", "RankAndKernel", "RankNullityTheorem"]),
    ],
    "am_05": [
        ("5.1 고윳값과 고유벡터", ["EigenvectorIntro", "CharacteristicEquation", "TriangularEigen",
                           "Eigenspace", "EigenPowers", "DetTraceFromEigen"]),
        ("5.2 케일리-해밀턴 정리", ["CayleyHamiltonCollapse", "CayleyHamiltonUse"]),
    ],
    "am_06": [
        ("6.1 LU 분해", ["LUAsComposition", "ElementaryMatrixGrid", "LUByRowOps", "LUSolve", "PLUPermutation"]),
        ("6.2 특잇값 분해", ["SingularValueScaling", "SVDThreeSteps", "SvdCodeReview", "SVDLowRank"]),
        ("참고 · 주성분분석 (12.4)", ["PCAPreview"]),
    ],
    "am_09": [
        ("9.1 편미분", ["SurfaceAndLevelSets", "PartialDerivativeSlice", "GradientDirection", "ChainRuleCurve"]),
        ("9.2 경사 하강법", ["LagrangeTangency", "QuadraticFormBowl", "HessianCritical", "GradientDescentSteps"]),
    ],
    "am_10": [
        ("10.1 조건부 확률과 베이즈 정리", ["MontyHallSwitch", "ConditionalProbabilityCrowd", "IndependenceDiceGrid", "BayesAreaSpam"]),
        ("10.2 이산확률분포", ["ExpectationBalance", "BinomialCounting", "PoissonLimit"]),
        ("10.3 연속확률분포", ["NormalStandardize", "BinomialNormalApprox", "CentralLimitDice"]),
        ("Supplement · Why π Is in the Normal Distribution", ["BellCurveRootPi", "GaussianBellSurface",
                                   "CylinderShellVolume", "VolumeTwoWays", "HerschelTwoProperties"]),
    ],
    "bd_05": [
        ("5.1 네이버 API를 이용한 크롤링", ["RequestUrlAssembly", "HeaderAndStatus",
                                   "JsonToRecord", "PagingLoop"]),
        ("5.2 공공데이터 API 기반 크롤링", ["MonthlyCollection"]),
    ],
    "ml_03": [
        ("3-1 k-최근접 이웃 회귀 · 확률적 해석", ["RandomVariableToVariance", "ConditionalToKNN"]),
    ],
    "ps1_02": [
        ("2.1 Sample Space", ["SampleSpace"]),
        ("2.2 Events", ["EventsAndSetOps"]),
        ("2.3 Counting Sample Points", ["MultiplicationRule", "Example213Dice", "Example215Club", "Example217EvenNumbers",
                                        "Permutations", "Combinations", "Example218Awards", "Example222Cartridges"]),
        ("2.4 Probability of an Event", ["ProbabilityOfEvent", "Example225LoadedDie", "Example228Poker"]),
        ("2.5 Additive Rules", ["AdditionRule", "Example229Jobs", "Example233Cable"]),
        ("2.6 Conditional Probability, Independence, and the Product Rule",
         ["ConditionalProbability", "Example234Flights", "Independence", "ProductRule", "Example236Fuses", "Example238Emergency", "SuneungConditional"]),
        ("2.7 Bayes' Rule", ["TotalProbability", "Example241Machines", "BayesRule", "Example242Bayes"]),
    ],
    "ps1_03": [
        ("3.1 Concept of a Random Variable", ["RandomVariableAsFunction", "DiscreteVsContinuous"]),
        ("3.2 Discrete Probability Distributions", ["PmfAsBars", "Example38Laptops", "Example32Helmets", "Example310Cdf"]),
        ("3.3 Continuous Probability Distributions", ["PdfAsArea", "Example311Temperature", "Example312Cdf", "Example313Bid"]),
        ("3.4 Joint Probability Distributions",
         ["JointDistributionGrid", "Example314Pens", "Example315DriveIn", "MarginalAsRowSums",
          "ConditionalDistributionSlice", "Example319Spectrum", "Example320Rectangle",
          "IndependenceProductCheck", "Example322ShelfLife"]),
    ],
    "ps1_04": [
        ("4.1 Mean of a Random Variable",
         ["ExpectedValueAsBalance", "Example41Components", "Example42Salesperson", "Example43DeviceLife",
          "ExpectationOfFunction", "Example44CarWash", "Example45FourXPlus3", "Example46TableXY", "Example47RatioYX"]),
        ("4.2 Variance and Covariance of Random Variables",
         ["VarianceAsSpread", "Example48TwoCompanies", "Example49Defectives", "Example410WaterDemand",
          "Example411LinearDiscrete", "Example412LinearContinuous", "CovarianceSign", "CorrelationScale",
          "Example413Covariance", "Example415Correlation"]),
        ("4.3 Means and Variances of Linear Combinations of Random Variables",
         ["LinearShiftScale", "VarianceOfSum", "Example417418Rework", "Example419ShiftSquare",
          "Example420Drink", "Example421Independent", "Example422423Variance"]),
        ("4.4 Chebyshev's Theorem", ["ChebyshevBand", "Example427Chebyshev"]),
    ],
    "ps1_05": [
        ("5.2 Binomial and Multinomial Distributions",
         ["BernoulliToBinomial", "Example52TableA1", "BinomialMeanVariance", "Example55Chebyshev"]),
        ("5.3 Hypergeometric Distribution",
         ["SamplingWithoutReplacement", "Example58Acceptance", "Example512BinomialApproximation"]),
        ("5.4 Negative Binomial and Geometric Distributions",
         ["NegativeBinomialWaiting", "Example514Playoffs", "GeometricFirstSuccess"]),
        ("5.5 Poisson Distribution and the Poisson Process",
         ["PoissonCounts", "BinomialToPoisson", "Example517518Table"]),
    ],
    "ps1_06": [
        ("6.1 Continuous Uniform Distribution", ["UniformDensity"]),
        ("6.2 Normal Distribution", ["NormalCurveShape"]),
        ("6.3 Areas under the Normal Curve", ["StandardizeToZ", "Example62TableA3"]),
        ("6.4 Applications of the Normal Distribution",
         ["Example67Battery", "Example69Bearings", "Example613Grades"]),
        ("6.5 Normal Approximation to the Binomial", ["NormalApproximatesBinomial", "Example615Recovery"]),
        ("6.6 Gamma and Exponential Distributions",
         ["GammaFamily", "PoissonToExponential", "MemorylessExponential", "Example618Calls"]),
        ("6.9 Lognormal Distribution", ["LognormalFromNormal"]),
    ],
    "ps1_07": [
        ("7.2 Transformations of Variables",
         ["DiscreteTransformation", "JacobianStretch", "Example73Linear", "Example74Jacobian2D",
          "NotOneToOne", "Example75ChiSquare"]),
        ("7.3 Moments and Moment-Generating Functions", ["MomentGeneratingFunction", "Example77NormalMGF"]),
    ],
    "ps1_08": [
        ("8.3–8.4 Sampling Distributions and the Central Limit Theorem",
         ["SampleMeanAsRandomVariable", "CentralLimitTheorem"]),
        ("8.5 Sampling Distribution of S²", ["ChiSquareFromVariance"]),
        ("8.6 t-Distribution", ["TDistributionTails"]),
    ],
    "ps1_09": [
        ("9.3 Classical Methods of Estimation", ["UnbiasedEstimator"]),
        ("9.4 Single Sample: Estimating the Mean", ["ConfidenceIntervalCoverage", "Example92ZincInterval", "Example93SampleSize"]),
        ("9.6–9.7 Prediction Intervals and Tolerance Limits", ["PredictionInterval", "ThreeIntervals"]),
        ("9.9 Paired Observations", ["PairedObservations"]),
        ("9.12 Single Sample: Estimating the Variance", ["VarianceIntervalChiSquare"]),
        ("9.14 Maximum Likelihood Estimation", ["LikelihoodFunction"]),
    ],
    "ps2_10": [
        ("10.2 Testing a Statistical Hypothesis",
         ["TypeIAndTypeIIErrors", "CriticalValueTradeoff", "PowerAgainstAlternatives", "OneAndTwoTailedRegions"]),
        ("10.3 The Use of P-Values for Decision Making", ["PValueAsTailArea"]),
        ("10.4 Single Sample: Tests Concerning a Single Mean", ["TestAndConfidenceInterval"]),
        ("10.6 Choice of Sample Size for Testing Means", ["SampleSizeForPower"]),
        ("10.11 Goodness-of-Fit Test", ["GoodnessOfFitDie"]),
        ("10.12 Test for Independence", ["IndependenceExpectedCounts"]),
    ],
}


def write_index(chapter, rows):
    by_scene = {r["scene"]: r for r in rows}
    course = COURSE[course_of(chapter)]
    lang = "en" if course_of(chapter) == "probstat" else "ko"
    head = CHAPTER_TITLE.get(chapter, chapter)
    body = []
    k = 0
    for sec, scenes in SECTIONS.get(chapter, [(head, [r["scene"] for r in rows])]):
        body.append(f'<tr class="sec"><td colspan="3">{sec}</td></tr>')
        for s in scenes:
            r = by_scene.get(s)
            if not r:
                continue
            k += 1
            body.append(f'<tr><td class="n">{k}</td><td><a href="{s}.html">{r["title"]}</a></td>'
                        f'<td class="s">{r["slides"]} {course["steps"]}</td></tr>')
    html = f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{head} · {course["title"]}</title><style>{STYLE}</style></head><body><main>
<h1>{head}</h1><p class="sub">{course["title"]} · {course["sub"]}</p>
<p class="how">{course["how"]}</p>
<table><tr><th>#</th><th>{"영상" if lang == "ko" else "Animation"}</th><th></th></tr>{''.join(body)}</table>
<p class="sub" style="margin-top:28px"><a href="../">{course["back"]}</a></p></main></body></html>"""
    (ROOT / "docs" / chapter / "index.html").write_text(html, encoding="utf-8")


def write_root_index():
    """과목별로 묶은 장 목록. docs/ 에 실제로 있는 장만 싣는다."""
    docs = ROOT / "docs"
    chapters = sorted(p.name for p in docs.iterdir() if p.is_dir() and (p / "index.html").exists())
    blocks = []
    for key in ("aimath", "bigdata", "ml", "probstat"):
        mine = [c for c in chapters if course_of(c) == key]
        if not mine:
            continue
        course = COURSE[key]
        rows = "".join(f'<tr><td><a href="{c}/">{CHAPTER_TITLE.get(c, c)}</a></td></tr>' for c in mine)
        blocks.append(f'<h2>{course["title"]}</h2><p class="sub">{course["sub"]}</p>'
                      f'<table>{rows}</table>')
    html = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>강의 영상 · Lecture Animations</title><style>{STYLE}</style></head><body><main>
<h1>강의 영상 · Lecture Animations</h1>
<p class="sub">클릭으로 한 단계씩 넘기는 강의 영상. 아주대학교 2026-2.<br>
Click-through versions of the lecture animations. Ajou University, 2026 Fall.</p>
{''.join(blocks)}</main></body></html>"""
    (docs / "index.html").write_text(html, encoding="utf-8")
    (docs / ".nojekyll").touch()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapter", required=True)
    ap.add_argument("--module", required=True)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--skip-render", action="store_true")
    ap.add_argument("--skip-convert", action="store_true")
    args = ap.parse_args()

    STAGE.mkdir(parents=True, exist_ok=True)
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    pages = load_pages(str(ROOT / args.module))
    todo = [(s, t) for s, t in pages if not args.only or s in args.only]
    out_dir = ROOT / "docs" / args.chapter
    failures = []

    for scene, title in todo:
        if not args.skip_render:
            ok, log = render(args.module, scene)
            print(f"render  {scene:24s} {'OK' if ok else 'FAIL  ' + str(log)}", flush=True)
            if not ok:
                failures.append(scene)
                continue
        if not args.skip_convert:
            ok, log = convert(scene, title, out_dir / f"{scene}.html")
            print(f"convert {scene:24s} {'OK' if ok else 'FAIL  ' + str(log)}", flush=True)
            if not ok:
                failures.append(scene)

    rows = []
    for scene, title in pages:
        html = out_dir / f"{scene}.html"
        n = n_slides(scene, html)
        if html.exists() and n:
            rows.append({"scene": scene, "title": title, "url": f"{SITE}/{args.chapter}/{scene}.html",
                         "slides": n, "kb": html.stat().st_size // 1024})
    (out_dir / "pages.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    write_index(args.chapter, rows)
    write_root_index()

    print(f"\n{'scene':24s} {'steps':>5s} {'KB':>7s}")
    for r in rows:
        print(f"{r['scene']:24s} {r['slides']:5d} {r['kb']:7d}")
    print(f"{len(rows)} pages · {sum(r['kb'] for r in rows) // 1024} MB · docs/{args.chapter}/")
    if failures:
        print("FAIL:", ", ".join(failures))
        sys.exit(1)


if __name__ == "__main__":
    main()

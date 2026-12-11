"""Хэсэг B: Hypothesis — шинж чанарт суурилсан тестүүд (calc.py-ийн толгойн тайлбар = спецификаци).

Ашигласан шинж чанарын төрлүүд (Лекц 13-ын каталог):
  1. Гаралтын олонлог      — test_letter_grade_in_valid_set, test_scholarship_in_valid_set
  2. Муж / инвариант       — test_gpa_in_range, test_total_score_in_range_for_valid_inputs
  3. Алдааны гэрээ         — test_letter_grade_rejects_out_of_range,
                             test_scholarship_rejects_invalid,
                             test_total_score_rejects_each_field_out_of_spec (талбар БҮРД)
  4. Монотон               — test_letter_grade_monotonic, test_scholarship_monotonic_in_gpa
  5. Метаморф              — test_gpa_permutation_invariant, test_gpa_duplicate_invariant,
                             test_total_score_is_sum_of_parts
  6. Oracle (тест-орацл)   — test_violation_always_zero
"""
import pytest
from hypothesis import given, example, settings, strategies as st

import calc

GRADES = ["F", "D", "C", "B", "A"]  # өсөх дарааллаар
valid_score = st.floats(min_value=0, max_value=100, allow_nan=False)

# total_score-ийн спекийн мужууд
SPEC = {
    "att": (0, 10),
    "lab": (0, 40),
    "quiz1": (0, 10),
    "quiz2": (0, 10),
    "exam": (0, 30),
}
FIELDS = list(SPEC)


def in_range(field):
    lo, hi = SPEC[field]
    return st.integers(min_value=lo, max_value=hi)


def out_of_range(field):
    """Спекийн мужаас гадуур — доод БА дээд талаас."""
    lo, hi = SPEC[field]
    return st.one_of(
        st.integers(min_value=-1000, max_value=lo - 1),
        st.integers(min_value=hi + 1, max_value=1000),
    )


# ---------- letter_grade ----------

# 1. Гаралтын олонлог
@given(score=valid_score)
def test_letter_grade_in_valid_set(score):
    assert calc.letter_grade(score) in {"A", "B", "C", "D", "F"}


# 3. Алдааны гэрээ
@given(score=st.one_of(st.floats(max_value=-1e-9, allow_nan=False, allow_infinity=False),
                       st.floats(min_value=100 + 1e-9, allow_nan=False, allow_infinity=False)))
def test_letter_grade_rejects_out_of_range(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# 4. Монотон: оноо өсөхөд үсгэн дүн буурахгүй
@given(a=valid_score, b=valid_score)
def test_letter_grade_monotonic(a, b):
    lo, hi = sorted((a, b))
    assert GRADES.index(calc.letter_grade(lo)) <= GRADES.index(calc.letter_grade(hi))


# ---------- gpa ----------

# 2. Муж: голч 0..4
@given(scores=st.lists(valid_score, min_size=1, max_size=30))
def test_gpa_in_range(scores):
    assert 0 <= calc.gpa(scores) <= 4


# 5. Метаморф: дарааллыг сольж, эсвэл жагсаалтыг давхарлахад голч өөрчлөгдөхгүй
@given(scores=st.lists(valid_score, min_size=1, max_size=30), data=st.data())
def test_gpa_permutation_invariant(scores, data):
    shuffled = data.draw(st.permutations(scores))
    assert calc.gpa(shuffled) == pytest.approx(calc.gpa(scores))


@given(scores=st.lists(valid_score, min_size=1, max_size=30))
def test_gpa_duplicate_invariant(scores):
    assert calc.gpa(scores + scores) == pytest.approx(calc.gpa(scores))


# 3. Алдааны гэрээ: хоосон жагсаалт
def test_gpa_empty_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


# ---------- scholarship ----------

valid_gpa = st.floats(min_value=0, max_value=4, allow_nan=False)
valid_credits = st.integers(min_value=0, max_value=200)


# 1. Гаралтын олонлог
@given(g=valid_gpa, c=valid_credits, v=st.booleans())
def test_scholarship_in_valid_set(g, c, v):
    assert calc.scholarship(g, c, v) in {0, 50, 70, 100}


# 6. Oracle: зөрчилтэй бол ҮРГЭЛЖ 0
@given(g=valid_gpa, c=valid_credits)
def test_violation_always_zero(g, c):
    assert calc.scholarship(g, c, True) == 0


# 4. Монотон: gpa өсөхөд (credits тогтмол) тэтгэлэг буурахгүй
@given(g1=valid_gpa, g2=valid_gpa, c=valid_credits)
def test_scholarship_monotonic_in_gpa(g1, g2, c):
    lo, hi = sorted((g1, g2))
    assert calc.scholarship(lo, c, False) <= calc.scholarship(hi, c, False)


# 3. Алдааны гэрээ: gpa 0-4, credits 0+ гадуур
@given(data=st.data())
def test_scholarship_rejects_invalid(data):
    which = data.draw(st.sampled_from(["gpa_low", "gpa_high", "credits_low"]))
    g = data.draw(valid_gpa)
    c = data.draw(valid_credits)
    if which == "gpa_low":
        g = data.draw(st.floats(max_value=-1e-9, min_value=-1e6, allow_nan=False))
    elif which == "gpa_high":
        g = data.draw(st.floats(min_value=4 + 1e-9, max_value=1e6, allow_nan=False))
    else:
        c = data.draw(st.integers(max_value=-1, min_value=-10_000))
    with pytest.raises(ValueError):
        calc.scholarship(g, c, data.draw(st.booleans()))


# ---------- total_score ----------

valid_parts = st.fixed_dictionaries({f: in_range(f) for f in FIELDS})


# 2. Муж/инвариант: хүчинтэй оролтод буцаах утга ҮРГЭЛЖ 0-100
@given(parts=valid_parts)
def test_total_score_in_range_for_valid_inputs(parts):
    assert 0 <= calc.total_score(**parts) <= 100


# 5. Метаморф/oracle: хүчинтэй оролтод нийлбэр нь хэсгүүдийн нийлбэр
@given(parts=valid_parts)
def test_total_score_is_sum_of_parts(parts):
    assert calc.total_score(**parts) == sum(parts.values())


# 3. Алдааны гэрээ — ТАЛБАР БҮРД: нэг талбарыг спекийн мужаас гадуур (доод/дээд),
#    бусдыг нь мужид нь үүсгэнэ. Спек: «гадуур бол ValueError».
#    Талбараар parametrize хийсэн тул xfail зөвхөн алдаатай (lab) талбарт үйлчилж,
#    бусад 4 талбарын гэрээ үргэлж бүрэн шалгагдана.
LAB_BUG = pytest.mark.xfail(
    strict=True,
    reason="calc.py:62 нуугдсан алдаа: лабын дээд заагийг 40 биш 50 гэж шалгадаг "
           "(спек: лаб 0-40, гадуур бол ValueError). Hypothesis-ийн хумисан сөрөг "
           "жишээ: lab=41, бусад 0 -> ValueError гараагүй.",
)


@pytest.mark.parametrize(
    "field", ["att", pytest.param("lab", marks=LAB_BUG), "quiz1", "quiz2", "exam"]
)
@settings(max_examples=300)
@given(parts=valid_parts, side=st.sampled_from(["low", "high"]),
       delta=st.integers(min_value=1, max_value=1000))
@example(parts={"att": 0, "lab": 0, "quiz1": 0, "quiz2": 0, "exam": 0},
         side="high", delta=1)  # field="lab" үед: lab = 40 + 1 = 41
def test_total_score_rejects_each_field_out_of_spec(field, parts, side, delta):
    lo, hi = SPEC[field]
    parts = dict(parts)
    parts[field] = lo - delta if side == "low" else hi + delta
    with pytest.raises(ValueError):
        calc.total_score(**parts)

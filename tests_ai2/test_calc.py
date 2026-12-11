"""Тестүүд calc.py модулийн docstring дахь спецификаци дээр суурилсан.

Зааг утгууд, алдааны замууд, parametrize ашиглана.
Ажиллуулахдаа pytest (pythonpath=["."] тохиргоотой) шаардлагатай.
"""

import pytest

import calc

# Хэсэг C-ийн засвар (оюутан): calc.py-гийн нуугдсан алдаа (лаб <= 50 гэж шалгадаг,
# спек 0-40) -г барьсан тестүүдийг УСТГАХГҮЙ, strict xfail-ээр тэмдэглэв.
LAB_BUG = pytest.mark.xfail(
    strict=True,
    reason="calc.py:62 — lab > 50 гэж шалгадаг, спек: лаб 0-40 (код буруу, AI зөв)",
)


# ---------------------------------------------------------------------------
# letter_grade
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        # A: 90-100
        (100, "A"),
        (95, "A"),
        (90, "A"),
        # B: 80-89.99
        (89.99, "B"),
        (89, "B"),
        (80, "B"),
        # C: 70-79.99
        (79.99, "C"),
        (79, "C"),
        (70, "C"),
        # D: 60-69.99
        (69.99, "D"),
        (69, "D"),
        (60, "D"),
        # F: 0-59.99
        (59.99, "F"),
        (59, "F"),
        (0, "F"),
    ],
    ids=lambda v: repr(v),
)
def test_letter_grade_returns_expected_letter(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize(
    "score, expected",
    [
        (90.0, "A"),
        (89.999, "B"),
        (80.0, "B"),
        (79.999, "C"),
        (70.0, "C"),
        (69.999, "D"),
        (60.0, "D"),
        (59.999, "F"),
        (0.0, "F"),
        (100.0, "A"),
    ],
)
def test_letter_grade_float_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, -100, 100.01, 101, 1000])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ---------------------------------------------------------------------------
# gpa
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([95], 4.0),                 # ганц A
        ([85], 3.0),                 # ганц B
        ([75], 2.0),                 # ганц C
        ([65], 1.0),                 # ганц D
        ([55], 0.0),                 # ганц F
        ([95, 85], 3.5),             # A + B
        ([95, 75, 65, 55], 1.75),    # A + C + D + F -> (4+2+1+0)/4  [засвар: AI 2.0 гэж буруу бодсон]
        ([100, 90, 80, 70, 60, 0], 14 / 6),  # (4+4+3+2+1+0)/6  [засвар: AI 2.5 гэж буруу бодсон]
    ],
)
def test_gpa_average_of_points(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_uses_letter_boundaries():
    # 89.99 -> B (3), 90 -> A (4); хоёр дүнгийн голч 3.5
    assert calc.gpa([89.99, 90]) == pytest.approx(3.5)


def test_gpa_single_boundary_grades():
    assert calc.gpa([59.99]) == 0.0
    assert calc.gpa([60]) == 1.0


@pytest.mark.parametrize("scores", [[], ()])
def test_gpa_empty_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


@pytest.mark.parametrize("scores", [[-1], [101], [95, 101], [50, -0.5]])
def test_gpa_invalid_score_propagates_value_error(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


# ---------------------------------------------------------------------------
# scholarship
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        # 100: gpa >= 3.8 ба credits >= 15
        (3.8, 15, 100),
        (4.0, 30, 100),
        # 70: gpa >= 3.4 ба credits >= 12
        (3.4, 12, 70),
        (3.79, 15, 70),   # gpa 3.8-аас бага -> 100 биш
        (3.8, 14, 70),    # credits 15-аас бага -> 100 биш
        # 50: gpa >= 3.0
        (3.0, 0, 50),
        (3.39, 12, 50),   # gpa 3.4-өөс бага -> 70 биш
        (3.4, 11, 50),    # credits 12-оос бага -> 70 биш
        (3.0, 30, 50),
        # 0: бусад
        (2.99, 30, 0),
        (0.0, 0, 0),
        (4.0, 0, 50),     # gpa өндөр ч credits 0 бол зөвхөн 50
    ],
)
def test_scholarship_tiers_and_boundaries(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0, 30), (3.8, 15), (3.4, 12), (3.0, 0), (2.5, 20)],
)
def test_scholarship_violation_always_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(-0.01, 10), (4.01, 10), (3.0, -1), (-1, 0), (5, 20)],
)
def test_scholarship_invalid_input_raises(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


def test_scholarship_gpa_range_edges_are_valid():
    # gpa 0 ба 4 хүчинтэй утга; credits 0 хүчинтэй
    assert calc.scholarship(0, 0, False) == 0
    assert calc.scholarship(4, 0, False) == 50


# ---------------------------------------------------------------------------
# total_score
# ---------------------------------------------------------------------------

def test_total_score_sums_components():
    assert calc.total_score(8, 35, 7, 9, 25) == 84


def test_total_score_minimum_is_zero():
    assert calc.total_score(0, 0, 0, 0, 0) == 0


def test_total_score_maximum_is_one_hundred():
    assert calc.total_score(10, 40, 10, 10, 30) == 100


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    [
        (10, 40, 10, 10, 30),  # бүх дээд зааг
        (0, 0, 0, 0, 0),       # бүх доод зааг
        (10, 0, 0, 0, 30),
        (0, 40, 10, 0, 0),
    ],
)
def test_total_score_result_within_0_100(att, lab, quiz1, quiz2, exam):
    result = calc.total_score(att, lab, quiz1, quiz2, exam)
    assert 0 <= result <= 100


@pytest.mark.parametrize(
    "args",
    [
        (0, 0, 0, 0, 0),
        (10, 40, 10, 10, 30),
        (1, 1, 1, 1, 1),
    ],
)
def test_total_score_accepts_component_bounds(args):
    calc.total_score(*args)  # алдаа гарахгүй


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    [
        (-1, 0, 0, 0, 0),      # ирц доод хязгаараас бага
        (11, 0, 0, 0, 0),      # ирц дээд хязгаараас их
    ],
)
def test_total_score_attendance_out_of_range_raises(att, lab, quiz1, quiz2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)


@pytest.mark.parametrize(
    "lab",
    [-1, pytest.param(41, marks=LAB_BUG), pytest.param(42, marks=LAB_BUG),
     pytest.param(50, marks=LAB_BUG), 100],
)
def test_total_score_lab_out_of_range_raises(lab):
    # Спецификаци: лаб 0-40
    with pytest.raises(ValueError):
        calc.total_score(0, lab, 0, 0, 0)


def test_total_score_lab_upper_boundary_40_is_valid():
    assert calc.total_score(0, 40, 0, 0, 0) == 40


@pytest.mark.parametrize(
    "quiz1, quiz2",
    [(-1, 0), (0, -1), (11, 0), (0, 11)],
)
def test_total_score_quiz_out_of_range_raises(quiz1, quiz2):
    with pytest.raises(ValueError):
        calc.total_score(0, 0, quiz1, quiz2, 0)


@pytest.mark.parametrize("exam", [-1, 31, 100])
def test_total_score_exam_out_of_range_raises(exam):
    with pytest.raises(ValueError):
        calc.total_score(0, 0, 0, 0, exam)


# =============================================================================
# Давталт 1 (хамралтын мөчлөг): AI2-д term-missing гаралтыг өгч нэмүүлсэн тестүүд
# =============================================================================


# ---------------------------------------------------------------------------
# letter_grade: float зааг ба гадна талын ойр утгууд
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        (100.0, "A"), (99.999, "A"), (90.001, "A"), (90.0, "A"),
        (89.999, "B"), (80.001, "B"), (80.0, "B"),
        (79.999, "C"), (70.001, "C"), (70.0, "C"),
        (69.999, "D"), (60.001, "D"), (60.0, "D"),
        (59.999, "F"), (40.001, "F"), (40.0, "F"), (39.999, "F"),
        (0.001, "F"), (0.0, "F"),
    ],
)
def test_letter_grade_float_neighbourhood(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.0001, 100.0001, 100.001])
def test_letter_grade_just_outside_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ---------------------------------------------------------------------------
# gpa: арифметик ба float зааг
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([90, 80, 70, 60], 2.5),                   # (4+3+2+1)/4
        ([89.999, 79.999, 69.999, 59.999], 1.5),   # (3+2+1+0)/4
        ([100.0, 0.0], 2.0),                       # (4+0)/2
        ([79.99, 80], 2.5),                        # (2+3)/2
        ([59.999, 60.0], 0.5),                     # (0+1)/2
        ([90.0, 90.0, 90.0, 59.999], 3.0),         # (4+4+4+0)/4
        ([39.999], 0.0),
        ([40.0, 40.001], 0.0),
    ],
)
def test_gpa_arithmetic_float_boundaries(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


_EDGE_SCORES = [0, 59.99, 59.999, 60, 69.999, 70, 79.999, 80, 89.999, 90, 100]


def test_gpa_pairs_of_edge_scores_stay_in_0_4():
    for a in _EDGE_SCORES:
        for b in _EDGE_SCORES:
            result = calc.gpa([a, b])
            assert 0 <= result <= 4


@pytest.mark.parametrize("scores", [[-0.001], [100.001], [90, 100.001]])
def test_gpa_just_outside_range_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


# ---------------------------------------------------------------------------
# scholarship: олон талбарын хослол ба зааг
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (4.0, 15, 100),
        (4.0, 12, 70),
        (4.0, 14.999, 70),
        (4.0, 11.999, 50),
        (4.0, 0, 50),        # gpa=4.0 ба credits=0 -> зөвхөн 50
        (4.0, 0.0, 50),
        (3.8, 12, 70),
        (3.8, 14.999, 70),
        (3.8, 15.0, 100),
        (3.7999, 15, 70),    # gpa 3.8-аас бага -> 100 биш
        (3.7999, 12, 70),
        (3.3999, 12, 50),    # gpa 3.4-өөс бага -> 70 биш
        (3.4, 11.999, 50),
        (3.4, 12.0, 70),
        (3.0, 11.999, 50),
        (2.9999, 30, 0),
        (2.9999, 0, 0),
        (0, 0, 0),
    ],
)
def test_scholarship_combined_boundaries(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0, 0), (4.0, 0.0), (4.0, 15), (3.8, 15), (3.0, 0), (0, 0)],
)
def test_scholarship_violation_zero_at_edges(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0001, 0), (-0.0001, 0), (2.0, -0.001), (4.0, -1)],
)
def test_scholarship_just_outside_range_raises(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0001, 20), (-0.5, 0), (3.0, -1)],
)
def test_scholarship_invalid_input_raises_even_with_violation(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, True)


# ---------------------------------------------------------------------------
# total_score: талбар бүрийн дээд/доод заагийн хослол, 0-100 шаардлага
# ---------------------------------------------------------------------------

# Спец: att 0-10, lab 0-40, quiz1/quiz2 0-10, exam 0-30 -> нийт 0-100.
# Лабын дээд зааг 40 (спек), 50 биш тул зөвхөн 0 ба 40-ийг ашиглана.
_BOUND_COMBOS = [
    (att, lab, q1, q2, ex)
    for att in (0, 10)
    for lab in (0, 40)
    for q1 in (0, 10)
    for q2 in (0, 10)
    for ex in (0, 30)
]


@pytest.mark.parametrize("args", _BOUND_COMBOS)
def test_total_score_multi_field_boundaries_sum_and_range(args):
    result = calc.total_score(*args)
    assert result == sum(args)
    assert 0 <= result <= 100


def test_total_score_all_max_is_exactly_100():
    assert calc.total_score(10.0, 40.0, 10.0, 10.0, 30.0) == 100


def test_total_score_float_just_inside_upper_bounds():
    # 9.999 + 39.999 + 9.999 + 9.999 + 29.999 = 99.995
    result = calc.total_score(9.999, 39.999, 9.999, 9.999, 29.999)
    assert result == pytest.approx(99.995)
    assert 0 <= result <= 100


@pytest.mark.parametrize(
    "args",
    [
        (10.001, 40, 10, 10, 30),
        (10, 40, 10.001, 10, 30),
        (10, 40, 10, 10.001, 30),
        (10, 40, 10, 10, 30.001),
        (-0.001, 0, 0, 0, 0),
        (0, 0, -0.001, 0, 0),
        (0, 0, 0, -0.001, 0),
        (0, 0, 0, 0, -0.001),
        (0, -0.001, 0, 0, 0),
    ],
)
def test_total_score_float_just_outside_raises(args):
    with pytest.raises(ValueError):
        calc.total_score(*args)


@pytest.mark.parametrize(
    "lab",
    [
        pytest.param(
            40.001,
            marks=pytest.mark.xfail(
                strict=True,
                reason="calc.py:62 — lab > 50 гэж шалгадаг, спек: лаб 0-40",
            ),
        ),
        pytest.param(
            45,
            marks=pytest.mark.xfail(
                strict=True,
                reason="calc.py:62 — lab > 50 гэж шалгадаг, спек: лаб 0-40",
            ),
        ),
    ],
)
def test_total_score_lab_just_above_40_raises(lab):
    with pytest.raises(ValueError):
        calc.total_score(0, lab, 0, 0, 0)


def test_total_score_lab_float_near_upper_bound_valid():
    assert calc.total_score(0, 39.999, 0, 0, 0) == pytest.approx(39.999)
    assert calc.total_score(0, 40.0, 0, 0, 0) == 40

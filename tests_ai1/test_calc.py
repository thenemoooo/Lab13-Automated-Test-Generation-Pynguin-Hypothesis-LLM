import math

import pytest

import calc

# Хэсэг C-ийн засвар (оюутан): calc.py-гийн нуугдсан алдаа (лаб <= 50 гэж шалгадаг,
# спек 0-40) -г барьсан тестүүдийг УСТГАХГҮЙ, strict xfail-ээр тэмдэглэв.
LAB_BUG = pytest.mark.xfail(
    strict=True,
    reason="calc.py:62 — lab > 50 гэж шалгадаг, спек: лаб 0-40 (код буруу, AI зөв)",
)


# ---------------------------------------------------------------- letter_grade

@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"),
        (95, "A"),
        (90, "A"),
        (89.99, "B"),
        (89, "B"),
        (80, "B"),
        (79.99, "C"),
        (70, "C"),
        (69.99, "D"),
        (60, "D"),
        (59.99, "F"),
        (59, "F"),
        (1, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, -100, 100.01, 101, 1000])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ------------------------------------------------------------------------- gpa

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([95], 4.0),
        ([85], 3.0),
        ([75], 2.0),
        ([65], 1.0),
        ([30], 0.0),
        ([100, 0], 2.0),
        ([90, 80, 70, 60, 0], 2.0),
        ([95, 85], 3.5),
        ([95, 95, 85], (4 + 4 + 3) / 3),
        ([89.99, 90], 3.5),
        ([59.99, 60], 0.5),
    ],
)
def test_gpa_values(scores, expected):
    assert math.isclose(calc.gpa(scores), expected)


def test_gpa_empty_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


@pytest.mark.parametrize("bad", [[-1], [101], [90, 101], [-0.5, 80]])
def test_gpa_invalid_score_raises(bad):
    with pytest.raises(ValueError):
        calc.gpa(bad)


# ----------------------------------------------------------------- scholarship

@pytest.mark.parametrize(
    "gpa_val, credits, violation, expected",
    [
        # 100% tier
        (3.8, 15, False, 100),
        (4.0, 30, False, 100),
        (3.8, 14, False, 70),      # credits just below 100% threshold
        (3.79, 15, False, 70),     # gpa just below 100% threshold
        # 70% tier
        (3.4, 12, False, 70),
        (3.7, 12, False, 70),
        (3.4, 11, False, 50),      # credits just below 70% threshold
        (3.39, 12, False, 50),     # gpa just below 70% threshold
        (3.39, 20, False, 50),
        # 50% tier
        (3.0, 0, False, 50),
        (3.0, 1, False, 50),
        (3.2, 18, False, 50),
        # none
        (2.99, 20, False, 0),
        (0, 0, False, 0),
        (2.0, 15, False, 0),
        # violation always yields 0
        (4.0, 30, True, 0),
        (3.8, 15, True, 0),
        (3.0, 0, True, 0),
        (0, 0, True, 0),
    ],
)
def test_scholarship_tiers_and_boundaries(gpa_val, credits, violation, expected):
    assert calc.scholarship(gpa_val, credits, violation) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(-0.01, 15), (-1, 0), (4.01, 15), (5, 15), (3.5, -1), (3.5, -0.5)],
)
@pytest.mark.parametrize("violation", [False, True])
def test_scholarship_invalid_input_raises(gpa_val, credits, violation):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, violation)


# ----------------------------------------------------------------- total_score

def test_total_score_sum():
    assert calc.total_score(8, 35, 7, 9, 25) == 84


def test_total_score_all_zero():
    assert calc.total_score(0, 0, 0, 0, 0) == 0


def test_total_score_all_max_is_100():
    assert calc.total_score(10, 40, 10, 10, 30) == 100


@pytest.mark.parametrize(
    "args",
    [
        (10, 40, 10, 10, 30),
        (0, 0, 0, 0, 0),
        (5, 20, 5, 5, 15),
        (10, 0, 0, 0, 0),
        (0, 40, 0, 0, 0),
        (0, 0, 10, 10, 0),
        (0, 0, 0, 0, 30),
    ],
)
def test_total_score_always_within_0_100(args):
    assert 0 <= calc.total_score(*args) <= 100


# Valid upper-boundary values for each component are accepted.
@pytest.mark.parametrize(
    "args, expected",
    [
        ((10, 0, 0, 0, 0), 10),
        ((0, 40, 0, 0, 0), 40),
        ((0, 0, 10, 0, 0), 10),
        ((0, 0, 0, 10, 0), 10),
        ((0, 0, 0, 0, 30), 30),
    ],
)
def test_total_score_component_upper_bounds_accepted(args, expected):
    assert calc.total_score(*args) == expected


# Just-above-limit and negative values for each component must be rejected.
@pytest.mark.parametrize(
    "args",
    [
        (10.01, 0, 0, 0, 0),    # att too high
        (11, 0, 0, 0, 0),
        (-0.01, 0, 0, 0, 0),    # att negative
        pytest.param((0, 40.01, 0, 0, 0), marks=LAB_BUG),    # lab too high
        pytest.param((0, 41, 0, 0, 0), marks=LAB_BUG),
        pytest.param((0, 50, 0, 0, 0), marks=LAB_BUG),       # lab at the wrongly-accepted limit
        (0, -1, 0, 0, 0),       # lab negative
        (0, 0, 10.01, 0, 0),    # quiz1 too high
        (0, 0, -1, 0, 0),       # quiz1 negative
        (0, 0, 0, 10.01, 0),    # quiz2 too high
        (0, 0, 0, -1, 0),       # quiz2 negative
        (0, 0, 0, 0, 30.01),    # exam too high
        (0, 0, 0, 0, 31),
        (0, 0, 0, 0, -1),       # exam negative
    ],
)
def test_total_score_out_of_range_raises(args):
    with pytest.raises(ValueError):
        calc.total_score(*args)


@LAB_BUG
def test_total_score_lab_over_40_cannot_exceed_100():
    # Regression: lab limit must be 40, otherwise the total could reach 110.
    with pytest.raises(ValueError):
        calc.total_score(10, 50, 10, 10, 30)


# --------------------------------------------------------------- integration

@pytest.mark.parametrize(
    "args, grade",
    [
        ((10, 40, 10, 10, 30), "A"),
        ((9, 36, 9, 9, 27), "A"),
        ((8, 32, 8, 8, 24), "B"),
        ((0, 0, 0, 0, 0), "F"),
    ],
)
def test_total_score_feeds_letter_grade(args, grade):
    assert calc.letter_grade(calc.total_score(*args)) == grade


# =============================================================================
# Давталт 1 (хамралтын мөчлөг): AI1-д term-missing гаралтыг өгч нэмүүлсэн тестүүд
# =============================================================================

def test_total_score_all_corner_combinations_within_0_100():
    import itertools

    limits = (10, 40, 10, 10, 30)
    for args in itertools.product(*[(0, m) for m in limits]):
        result = calc.total_score(*args)
        assert 0 <= result <= 100
        assert result == sum(args)


def test_total_score_all_combinations_with_near_boundary_values_within_0_100():
    import itertools

    limits = (10, 40, 10, 10, 30)
    choices = [(0, m / 2, m - 0.001, m) for m in limits]
    for args in itertools.product(*choices):
        result = calc.total_score(*args)
        assert 0 <= result <= 100
        assert math.isclose(result, sum(args))


@pytest.mark.parametrize(
    "lab, expected",
    [
        (39.999, 99.999),
        (40.0, 100.0),
        (0.001, 60.001),
        (0.0, 60.0),
    ],
)
def test_total_score_lab_float_boundary_accepted(lab, expected):
    assert math.isclose(calc.total_score(10, lab, 10, 10, 30), expected)


@pytest.mark.parametrize("lab", [
    pytest.param(v, marks=LAB_BUG) for v in (40.001, 40.01, 45.5, 49.999, 50.0)
] + [-0.001])
def test_total_score_lab_float_boundary_rejected(lab):
    with pytest.raises(ValueError):
        calc.total_score(10, lab, 10, 10, 30)


@pytest.mark.parametrize(
    "args",
    [
        (9.999, 39.999, 9.999, 9.999, 29.999),
        (10.0, 40.0, 10.0, 10.0, 30.0),
        (0.0, 0.0, 0.0, 0.0, 0.0),
        (-0.0, 0.0, 0.0, 0.0, 0.0),
    ],
)
def test_total_score_float_inputs_at_boundaries(args):
    assert 0 <= calc.total_score(*args) <= 100


@pytest.mark.parametrize(
    "args",
    [
        (10.001, 40, 10, 10, 30),
        pytest.param((10, 40.001, 10, 10, 30), marks=LAB_BUG),
        (10, 40, 10.001, 10, 30),
        (10, 40, 10, 10.001, 30),
        (10, 40, 10, 10, 30.001),
        (10.001, 40.001, 10.001, 10.001, 30.001),
        (-0.001, -0.001, -0.001, -0.001, -0.001),
        (10, 40, 10, 10, -0.001),
        (10, 40, -0.001, 10, 30),
        (10, 40, 10, -0.001, 30),
    ],
)
def test_total_score_multiple_fields_at_or_beyond_boundary_rejected(args):
    with pytest.raises(ValueError):
        calc.total_score(*args)


def test_total_score_max_quizzes_independent():
    assert calc.total_score(0, 0, 10, 0, 0) == 10
    assert calc.total_score(0, 0, 0, 10, 0) == 10
    assert calc.total_score(0, 0, 10, 10, 0) == 20


def test_total_score_result_never_exceeds_100_for_any_valid_max_combo():
    # Every field at its maximum must sum to exactly 100, not more.
    assert calc.total_score(10, 40, 10, 10, 30) == 100


@pytest.mark.parametrize(
    "credits, expected",
    [
        (0, 50),
        (0.0, 50),
        (1, 50),
        (11, 50),
        (11.999, 50),
        (12, 70),
        (14, 70),
        (14.999, 70),
        (15, 100),
        (15.0, 100),
        (100, 100),
    ],
)
def test_scholarship_gpa_4_0_credit_thresholds(credits, expected):
    assert calc.scholarship(4.0, credits, False) == expected


@pytest.mark.parametrize("credits", [0, 12, 15, 100])
def test_scholarship_gpa_4_0_with_violation_is_zero(credits):
    assert calc.scholarship(4.0, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (0.0, 0, 0),
        (0.0, 100, 0),
        (2.999, 15, 0),
        (3.0, 0, 50),
        (3.399, 12, 50),
        (3.4, 11.999, 50),
        (3.4, 12.0, 70),
        (3.799, 15, 70),
        (3.8, 14.999, 70),
        (3.8, 15.0, 100),
        (3.8, 0, 50),
        (4.0, 0, 50),
    ],
)
def test_scholarship_float_boundaries(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize("gpa_val", [4.001, 4.01, -0.001])
def test_scholarship_gpa_float_out_of_range_with_zero_credits(gpa_val):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, 0, False)


def test_scholarship_credits_just_below_zero_rejected():
    with pytest.raises(ValueError):
        calc.scholarship(4.0, -0.001, False)


@pytest.mark.parametrize("score", [89.999, 79.999, 69.999, 59.999, 99.999])
def test_letter_grade_float_just_below_boundaries(score):
    expected = {89.999: "B", 79.999: "C", 69.999: "D", 59.999: "F", 99.999: "A"}
    assert calc.letter_grade(score) == expected[score]


@pytest.mark.parametrize("score", [100.0, 0.0, 90.0, 80.0, 70.0, 60.0])
def test_letter_grade_float_exact_boundaries(score):
    expected = {100.0: "A", 0.0: "F", 90.0: "A", 80.0: "B", 70.0: "C", 60.0: "D"}
    assert calc.letter_grade(score) == expected[score]


def test_gpa_result_always_between_0_and_4():
    for scores in ([0], [100], [0, 100], [59.999, 60, 89.999, 90], [100] * 5):
        assert 0 <= calc.gpa(scores) <= 4


def test_gpa_all_boundary_scores_mixed():
    scores = [100, 90, 89.999, 80, 79.999, 70, 69.999, 60, 59.999, 0]
    assert math.isclose(calc.gpa(scores), (4 + 4 + 3 + 3 + 2 + 2 + 1 + 1 + 0 + 0) / 10)


def test_gpa_feeds_scholarship_end_to_end():
    assert calc.scholarship(calc.gpa([95, 95, 95]), 15, False) == 100
    assert calc.scholarship(calc.gpa([95, 85]), 12, False) == 70
    assert calc.scholarship(calc.gpa([85, 85]), 0, False) == 50
    assert calc.scholarship(calc.gpa([75, 75]), 20, False) == 0

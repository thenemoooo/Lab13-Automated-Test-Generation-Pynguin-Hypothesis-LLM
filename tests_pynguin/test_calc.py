#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    var_5 = b"?O&!"
    var_26 = calc_.gpa(scores=var_5)
    assert var_26 == pytest.approx(0.75, abs=0.01, rel=0.01)


def test_1():
    var_37 = 3
    var_84 = calc_.scholarship(gpa_val=True, credits=var_37, has_violation=var_37)
    assert var_84 == 0


def test_2():
    var_5 = b"?\xbdP&!"
    with pytest.raises(ValueError):
        calc_.gpa(scores=var_5)


def test_3():
    var_37 = False
    var_84 = calc_.scholarship(gpa_val=True, credits=var_37, has_violation=var_37)
    assert var_84 == 0
    with pytest.raises(ValueError):
        calc_.gpa(scores=(True, -2176.46))


def test_4():
    var_37 = 9
    var_149 = calc_.total_score(
        att=var_37, lab=var_37, quiz1=var_37, quiz2=var_37, exam=var_37
    )
    assert var_149 == 45
    var_150 = calc_.scholarship(gpa_val=True, credits=var_37, has_violation=var_37)
    assert var_150 == 0
    with pytest.raises(ValueError):
        calc_.gpa(scores=set())


def test_5():
    var_37 = float
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=-1, credits=var_37, has_violation=var_37)


def test_6():
    var_37 = 9
    var_140 = calc_.total_score(
        att=var_37, lab=var_37, quiz1=var_37, quiz2=var_37, exam=var_37
    )
    assert var_140 == 45


def test_7():
    var_37 = 0
    var_125 = calc_.scholarship(gpa_val=True, credits=var_37, has_violation=var_37)
    assert var_125 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=-175.69, lab=calc_.scholarship, quiz1=int, quiz2=var_37, exam=545.45
        )


def test_8():
    var_5 = b"b\x80"
    with pytest.raises(ValueError):
        calc_.gpa(scores=var_5)


def test_9():
    var_37 = dict
    with pytest.raises(ValueError):
        calc_.total_score(att=2026, lab=var_37, quiz1=var_37, quiz2=var_37, exam=var_37)


def test_10():
    var_37 = 9
    var_144 = calc_.total_score(
        att=var_37, lab=var_37, quiz1=var_37, quiz2=var_37, exam=var_37
    )
    assert var_144 == 45
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=var_37, credits=var_37, has_violation=set())


def test_11():
    with pytest.raises(ValueError):
        calc_.total_score(
            att=False,
            lab=4645.72,
            quiz1=set(),
            quiz2=("r=m6J?;`TOB:_VKZ<'", -2486, "Лаб 0-40 хооронд"),
            exam=("Дүнгүй голч бодох боломжгүй", -2179.05),
        )


def test_12():
    var_5 = b"V)\xdc\xe8\xd6EP\x97\xba4"
    with pytest.raises(ValueError):
        calc_.gpa(scores=var_5)


def test_13():
    var_37 = -724
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=3, credits=var_37, has_violation=b"\x0bN\xb9W\xec")


def test_14():
    var_37 = False
    var_84 = calc_.scholarship(gpa_val=True, credits=var_37, has_violation=var_37)
    assert var_84 == 0


def test_15():
    var_37 = False
    var_84 = calc_.scholarship(gpa_val=True, credits=var_37, has_violation=var_37)
    assert var_84 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_84,
            lab=-2438,
            quiz1=lambda *args, **kwargs: [],
            quiz2=lambda *args, **kwargs: ['u,E_k\\X_o"g%!r"q4]'],
            exam="]F4chc",
        )


def test_16():
    var_37 = 0
    var_133 = calc_.scholarship(gpa_val=True, credits=var_37, has_violation=var_37)
    assert var_133 == 0
    var_135 = abs
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_37, lab=3.4, quiz1=var_37, quiz2=-133.54, exam=var_135
        )


def test_17():
    var_37 = 9
    var_140 = calc_.total_score(
        att=var_37, lab=var_37, quiz1=var_37, quiz2=var_37, exam=var_37
    )
    assert var_140 == 45
    var_146 = calc_.scholarship(gpa_val=True, credits=var_37, has_violation=var_37)
    assert var_146 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_146, lab=var_140, quiz1=var_140, quiz2=478, exam=var_37
        )


def test_18():
    var_37 = 0
    var_138 = calc_.scholarship(gpa_val=True, credits=var_37, has_violation=var_37)
    assert var_138 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_138, lab=False, quiz1=var_37, quiz2=var_37, exam=-510.78
        )


def test_19():
    var_37 = 0
    var_138 = calc_.letter_grade(score=var_37)
    assert var_138 == "F"
    with pytest.raises(ValueError):
        calc_.total_score(att=var_37, lab=var_37, quiz1=-729.76, quiz2=438, exam=var_37)


def test_20():
    var_37 = 1
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_37, lab=var_37, quiz1=var_37, quiz2=2128, exam=(var_37, -16, False)
        )


def test_21():
    var_37 = 36
    with pytest.raises(ValueError):
        calc_.total_score(att=False, lab=var_37, quiz1=False, quiz2=3.8, exam=var_37)


def test_22():
    var_37 = 4
    var_181 = calc_.scholarship(gpa_val=var_37, credits=True, has_violation=set())
    assert var_181 == 50


@pytest.mark.xfail(strict=True)
def test_23():
    var_37 = 4
    var_197 = calc_.scholarship(gpa_val=var_37, credits=676, has_violation=False)
    assert var_197 == 100
    calc_.gpa(scores=var_37)

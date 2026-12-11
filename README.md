# Лаборатори №13: Автомат тест үүсгэлт — Pynguin, Hypothesis, LLM

**Овог нэр:** Н.Ням-Од
**Оюутны код:** B222270805
**Хичээл:** F.CSA313 — Программ хангамжийн чанарын баталгаа ба тест (2026)

```text
$ python3 --version
Python 3.11.17

$ pip freeze | grep -iE "pynguin|hypothesis|pytest|mutmut"
hypothesis==6.170.36
mutmut==3.10.0
pynguin==0.48.0
pytest==8.4.2
pytest-cov==7.1.0
```

Орчин: macOS (Darwin 25.5), `python3.11 -m venv venv`, `pip install -r requirements.txt`.
`calc.py`-г лабын турш өөрчлөөгүй (`git diff Starter HEAD -- calc.py` хоосон; `Starter` tag эхний commit-ыг заана).

## Дахин ажиллуулах

```bash
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
pytest                      # бүх багц: ногоон, xfail-ээр тэмдэглэсэн нь xfailed
```

---

## Хэсэг A: Pynguin — хайлтад суурилсан үүсгэлт

```bash
export PYNGUIN_DANGER_AWARE=1
pynguin --project-path . --module-name calc --output-path tests_pynguin \
        --maximum-search-time 60 -v 2>&1 | tee results/pynguin-run.txt
pytest tests_pynguin --cov=calc --cov-branch --cov-report=term-missing \
       --cov-report=json:results/cov-pynguin.json 2>&1 | tee results/pytest-pynguin.txt
python covpct.py results/cov-pynguin.json
```

(`-v` нь зөвхөн лог дэлгэрэнгүй болгоно; Pynguin-ий статистик `results/pynguin-report/`-д.)

| Хэмжүүр | Утга | Эх файл |
|---|---|---|
| Үүссэн тест | 24 (23 passed, 1 xfailed) | `results/pytest-pynguin.txt` |
| Line % | 38/39 = **97.4%** | `results/covpct-pynguin.txt` (`cov-pynguin.json`) |
| Branch % | 29/30 = **96.7%** | `results/covpct-pynguin.txt` |
| Дутуу мөр | 53 (`scholarship`-ийн `return 70`) | `results/pytest-pynguin.txt` |
| Pynguin-ий дотоод хамралт | 0.9818 | `results/pynguin-report/statistics.csv` |

### Үүссэн тестүүдийн ажиглалт

1. **`test_6`** — `calc_.total_score(att=9, lab=9, quiz1=9, quiz2=9, exam=9)` → `assert var_140 == 45`.
   Энэ бол *regression* маягийн assertion: Pynguin функцийг ажиллуулаад гарсан утгыг (45) «зөв» гэж хадгалсан. Тест спецификацийг мэдэхгүй — хэрэв код 44 буцаадаг байсан бол `assert == 44` гэж бичих байсан. Хүн бичвэл `(10, 40, 10, 10, 30) == 100` гэх мэт заагийн, утга учиртай тохиолдол сонгоно; Pynguin бүх талбарт ижил хувьсагч `var_37 = 9` дахин ашигласан.
2. **`test_0`** — `calc_.gpa(scores=b"?O&!")` → `assert var_26 == pytest.approx(0.75)`.
   `bytes`-ийг давтахад int (63, 79, 38, 33) гарах тул «оноо»-нууд болж ажиллажээ. Тест төрлийн хувьд утгагүй оролт (bytes) өгч, гарсан тоог нь л тэмдэглэсэн — хүн хэзээ ч ингэж бичихгүй, уншихад хэцүү (`var_5`, `var_26` гэх нэрс).
3. **`test_17`** — `total_score(9,9,9,9,9) == 45` гэж тэмдэглээд дараа нь `total_score(att=0, lab=45, quiz1=45, quiz2=478, exam=9)` нь `ValueError` өгнө гэж шалгасан. Энд **`lab=45`** (спекээр 0-40 → хүчингүй) өгсөн боловч `ValueError` нь лабын шалгалтаас биш, **сорилын** шалгалтаас (`quiz1=45`) гарсан. Тест ногоон — гэвч яг энэ нь алдаатай зан төлөвийг нуусан жишээ: ValueError-ийн *шалтгааныг* шалгадаггүй.

Ерөнхийд: Pynguin-ий assertion-ууд **одоогийн зан төлөвийг бичиж авдаг** (snapshot / regression oracle), хүний тест харин **спецификациас гарсан хүлээлтийг** шалгадаг. Мөн Pynguin төрлийн тэмдэглэгээгүй кодод `bytes`, `set`, `lambda`, `dict` зэрэг утгагүй оролт оруулдаг.

### `@pytest.mark.xfail(strict=True)` яагаад тавигдсан бэ (`test_23`)

```python
@pytest.mark.xfail(strict=True)
def test_23():
    var_37 = 4
    var_197 = calc_.scholarship(gpa_val=var_37, credits=676, has_violation=False)
    assert var_197 == 100
    calc_.gpa(scores=var_37)
```

`calc_.gpa(scores=4)` нь `int` давтагдахгүй тул `TypeError: 'int' object is not iterable` өгнө. Pynguin ValueError-ыг «хүлээгдсэн» exception гэж үзэж `pytest.raises(ValueError)` болгодог, харин бусад (TypeError) exception-ыг *ер бусын* гэж үзээд тестийг `xfail(strict=True)` болгодог. Энэ нь **алдаа олсон гэсэн үг биш**: спецификаци `gpa`-д жагсаалт өгнө гэж үздэг, `int` өгөх нь буруу хэрэглээ. Pynguin зөвхөн «энэ дуудлага exception шидэв» гэдгийг тэмдэглэсэн.

### Асуулт: Pynguin нуугдсан алдааг олсон уу?

**Үгүй.** Нуугдсан алдаа: `total_score`-д `if lab < 0 or lab > 50` — спекээр лаб **0-40** (алдааны мессеж хүртэл «Лаб 0-40 хооронд» гэдэг). Тиймээс `lab` 40 < x ≤ 50 үед ValueError гарахгүй бөгөөд нийлбэр 100-аас хэтэрч болно (`total_score(10, 50, 10, 10, 30) == 110`).
Pynguin-ий assertion-ууд одоогийн зан төлөвийг тэмдэглэдэг тул «буруу» гэж хэлэх чадваргүй: спецификацийг (docstring-ийн «0-40», «ҮРГЭЛЖ 0-100») огт уншдаггүй. Энэ ажиллуулалтад лабыг 41-50 болгож *амжилттай* нийлбэр assert хийсэн тест үүсээгүй ч, `test_17` нь `lab=45`-ыг хүлээн авсан кодын замаар явж ногоон гарсан — хэрэв `quiz1` хүчинтэй байсан бол Pynguin `== 9+45+...`-ийг «зөв» гэж хадгалах байсан.
Хамралт 97.4% / 96.7% өндөр гарсан нь **алдаатай мөр (`lab > 50`) ажилласан** гэсэн үг боловч, тухайн мөрийг ажиллуулах нь түүний **зөв эсэхийг шалгах** гэсэн үг биш. Хамралт нь «кодын хаана очсон»-ыг хэмждэг, «юуг баталсан»-ыг биш (Лекц 9/11-ийн mutation/oracle асуудал).

---

## Хэсэг B: Hypothesis — шинж чанарт суурилсан тест

Файл: `tests_hypothesis/test_properties.py` — **13 шинж чанар** (`@given`) + 1 энгийн тест (`gpa([])` → ValueError), **6 өөр төрөл**. B1 commit-д 14 тест цуглуулагдсан; B2-т #13-ыг талбараар `parametrize` хийсэн тул эцсийн хувилбарт **18 тест** (13 + 5 талбар) цуглуулагдана:

| # | Шинж | Төрөл | Функц |
|---|---|---|---|
| 1 | `test_letter_grade_in_valid_set` | Гаралтын олонлог | letter_grade |
| 2 | `test_letter_grade_rejects_out_of_range` | Алдааны гэрээ (доод ба дээд) | letter_grade |
| 3 | `test_letter_grade_monotonic` | Монотон | letter_grade |
| 4 | `test_gpa_in_range` | Муж / инвариант (0..4) | gpa |
| 5 | `test_gpa_permutation_invariant` | Метаморф (дараалал солих) | gpa |
| 6 | `test_gpa_duplicate_invariant` | Метаморф (жагсаалт давхарлах) | gpa |
| 7 | `test_scholarship_in_valid_set` | Гаралтын олонлог {0,50,70,100} | scholarship |
| 8 | `test_violation_always_zero` | Oracle (зөрчилтэй → 0) | scholarship |
| 9 | `test_scholarship_monotonic_in_gpa` | Монотон | scholarship |
| 10 | `test_scholarship_rejects_invalid` | Алдааны гэрээ (gpa<0, gpa>4, credits<0) | scholarship |
| 11 | `test_total_score_in_range_for_valid_inputs` | Муж / инвариант (0..100) | total_score |
| 12 | `test_total_score_is_sum_of_parts` | Метаморф / oracle | total_score |
| 13 | `test_total_score_rejects_each_field_out_of_spec` | Алдааны гэрээ — **талбар бүрд** | total_score |

**Талбар бүрийн алдааны гэрээ (#13):** B1 хувилбарт `bad_case` стратеги эхлээд 5 талбараас **нэгийг** сонгоод (`att`, `lab`, `quiz1`, `quiz2`, `exam`), тэр талбарыг спекийн мужаас **гадуур — доод (−1000..lo−1) эсвэл дээд (hi+1..1000)** талаас, бусад 4 талбарыг **спекийн мужид нь** үүсгэнэ. Ингэснээр «бусад нь хүчинтэй» тохиолдол үргэлж бүрдэж, зөвхөн сонгосон талбарын шалгалт л ValueError шидэх ёстой болно.

### Унасан гаралт ба хумисан сөрөг жишээ (`results/hypothesis-bug.txt`, B1)

```text
E       Failed: DID NOT RAISE <class 'ValueError'>
E       Failing test case: test_total_score_rejects_each_field_out_of_spec(
E           # The test always failed when commented parts were varied together.
E           case=(field, {'att': 0, 'lab': 41, 'quiz1': 0, 'quiz2': 0, 'exam': 0}),
E       )
...
========================= 1 failed, 13 passed in 0.97s =========================
```

Hypothesis сөрөг жишээг **хамгийн жижиг** болгож хумисан: `field='lab'`, бусад бүх талбар `0`, `lab = 41` — яг спекийн дээд заагаас (40) нэгээр илүү.
**Спецификацитай харьцуулбал:** спек «лаб 0-40; гадуур бол ValueError» гэнэ, гэтэл `calc.py:62` дээр `if lab < 0 or lab > 50:` гэж бичигдсэн (мессеж нь хүртэл «Лаб 0-40 хооронд»). Иймд `lab ∈ (40, 50]` хүчингүй оролт ValueError өгөхгүй, үр дүнд нь «Буцаах утга ҮРГЭЛЖ 0-100» гэсэн инвариант ч зөрчигдөнө: `total_score(10, 50, 10, 10, 30) = 110`. **Энэ бол нуугдсан алдаа: «off-by-ten» заагийн алдаа.**

**Найдвартай байдал** (`results/hypothesis-reliability.txt`): `.hypothesis/` санг устгаад #13 шинжийг 20 удаа ажиллуулахад **20/20** удаа алдааг олж, бүгдэд нь ижил хамгийн жижиг жишээ (`lab=41`) гарсан. Багшийн хэмжсэн «таван талбарыг нэгэн зэрэг өргөн мужаас» хувилбар (30-аас 12) -аас илүү найдвартай байгаа нь «нэг талбар гадуур, бусад нь мужид» стратегийн ач тус. Хариуд нь #11 (`0 <= total <= 100`) шинж нь оролтоо **спекийн мужид** (лаб 0..40) үүсгэдэг тул ногоон — *шинж ногоон байх нь алдаагүйн баталгаа биш*.

### B2: сөрөг жишээг `@example` + `xfail(strict=True)`-ээр тогтоосон

Эхний оролдлогод бүхэл #13 шинжид `@example` + `xfail` тавихад (B1-ийн `bad_case` бүтэц) хамралт **Line 89.7% / Branch 86.7%** болж буурсан (Missing: 61, 63, 65, 67). Шалтгаан: Hypothesis `@example`-ийг **эхэлж** ажиллуулдаг; тэр нь унахад тест шууд дуусч, санамсаргүй жишээ огт үүсгэгдэхгүй — өөрөөр хэлбэл **бусад 4 талбарын гэрээ огт шалгагдахгүй** болж байсан (xfail тэдгээрийг ч далдлах байсан). Иймд шинжийг талбараар `parametrize` хийж, `xfail`-ийг **зөвхөн `lab` параметрт** тавьсан:

```python
LAB_BUG = pytest.mark.xfail(strict=True, reason="calc.py:62 нуугдсан алдаа: ... lab=41, бусад 0 -> ValueError гараагүй.")

@pytest.mark.parametrize("field", ["att", pytest.param("lab", marks=LAB_BUG), "quiz1", "quiz2", "exam"])
@settings(max_examples=300)
@given(parts=valid_parts, side=st.sampled_from(["low", "high"]), delta=st.integers(1, 1000))
@example(parts={"att": 0, "lab": 0, "quiz1": 0, "quiz2": 0, "exam": 0}, side="high", delta=1)
def test_total_score_rejects_each_field_out_of_spec(field, parts, side, delta): ...
```

`@example` нь `field="lab"` үед `lab = 40 + 1 = 41` буюу Hypothesis-ийн хумисан сөрөг жишээг яг давтана; бусад талбарт (`att=11`, `quiz1=11`, ...) хүчингүй утга болж ValueError өгнө — ногоон. Ингэснээр олдсон жишээ `.hypothesis/` (gitignore) сангаас хамаарахгүй, багшийн clone дээр ч **заавал** давтагдана; `strict=True` тул алдаа засагдвал XPASS → улаан.

Шинэ бүтцийг `xfail`/`@example`-гүйгээр ажиллуулсан улаан гаралт (`results/hypothesis-bug-parametrized.txt`) мөн адил хамгийн жижиг жишээ өгсөн:

```text
E       Failing test case: test_total_score_rejects_each_field_out_of_spec(
E           field='lab',
E           parts={'att': 0, 'lab': 0, 'quiz1': 0, 'quiz2': 0, 'exam': 0},  # or any other generated value
E           side='high',
E           delta=1,
E       )
FAILED tests_hypothesis/test_properties.py::test_total_score_rejects_each_field_out_of_spec[lab]
========================= 1 failed, 17 passed in 1.08s =========================
```

### Эцсийн хамралт (`results/pytest-hypothesis.txt`, `cov-hypothesis.json`)

```bash
pytest tests_hypothesis --cov=calc --cov-branch --cov-report=term-missing \
       --cov-report=json:results/cov-hypothesis.json 2>&1 | tee results/pytest-hypothesis.txt
python covpct.py results/cov-hypothesis.json
```

| Хэмжүүр | Утга |
|---|---|
| Тест | 18 (**17 passed, 1 xfailed**) |
| Line % | 38/39 = **97.4%** |
| Branch % | 29/30 = **96.7%** |
| Дутуу мөр | 63 (`raise ValueError("Лаб 0-40 хооронд")`) |

Сонирхолтой нь дутуу мөр нь **яг алдаатай талбарын** `raise`: `lab` параметр `@example` дээр унаж (xfail) зогсдог тул `lab < 0` замыг санамсаргүй үүсгэлт хүрдэггүй.

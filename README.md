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

---

## Хэсэг C: LLM — хоёр AI-гийн уралдаан

| | AI 1 | AI 2 |
|---|---|---|
| Туслах / загвар | Claude **Sonnet 5.5** (`claude-sonnet-5-5`) | Claude **Haiku 5.5** (`claude-haiku-5-5`) |
| Хэрэгсэл | Claude Code (desktop) дэд агент | Claude Code (desktop) дэд агент |
| Prompt-ууд | `prompts/ai1.md` | `prompts/ai2.md` |
| Тестийн багц | `tests_ai1/test_calc.py` | `tests_ai2/test_calc.py` |

Хоёр AI-д **ижил** анхны prompt («Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий.») ба `calc.py`-г спецификацитай нь бүтнээр өгсөн. *Тэмдэглэл:* хоёр туслах хоёулаа Anthropic-ийн Claude гэр бүлийн, гэхдээ өөр хэмжээ/чадвартай хоёр загвар (Sonnet — дунд, Haiku — жижиг). Миний ажлын орчинд өөр үйлдвэрлэгчийн (ChatGPT, Copilot) туслах холбогдоогүй байсан тул ийм сонголт хийсэн.

### Анхны ажиллуулалт (AI-гийн гаралт, засваргүй)

| | Тест | Үр дүн | Line % | Branch % | Эх файл |
|---|---|---|---|---|---|
| AI 1 (Sonnet) | 101 | 4 failed, 97 passed | 39/39 = 100.0% | 30/30 = 100.0% | `results/pytest-ai1-raw.txt`, `cov-ai1-raw.json` |
| AI 2 (Haiku) | 95 | 5 failed, 90 passed | 39/39 = 100.0% | 30/30 = 100.0% | `results/pytest-ai2-raw.txt`, `cov-ai2-raw.json` |

### Улаан тестүүдийн засварын бүртгэл

Улаан тест бүрийг `calc.py`-гийн толгойн тайлбартай (спек) тулгасан. «Код буруу» гэсэн тестийг **устгаагүй**, `LAB_BUG = pytest.mark.xfail(strict=True, reason="calc.py:62 — lab > 50 гэж шалгадаг, спек: лаб 0-40 ...")`-ээр тэмдэглэсэн.

| # | Тест | Алдааны мөр | Аль нь буруу | Юу хийсэн |
|---|---|---|---|---|
| 1 | AI1 `test_total_score_out_of_range_raises[args3]` — `(0, 40.01, 0, 0, 0)` | `DID NOT RAISE <class 'ValueError'>` (test_calc.py:183) | **Код** (спек: лаб 0-40) | `pytest.param((0, 40.01, 0, 0, 0), marks=LAB_BUG)` |
| 2 | AI1 `test_total_score_out_of_range_raises[args4]` — `(0, 41, 0, 0, 0)` | `DID NOT RAISE` | **Код** | `marks=LAB_BUG` |
| 3 | AI1 `test_total_score_out_of_range_raises[args5]` — `(0, 50, 0, 0, 0)` | `DID NOT RAISE` | **Код** | `marks=LAB_BUG` |
| 4 | AI1 `test_total_score_lab_over_40_cannot_exceed_100` — `(10, 50, 10, 10, 30)` | `DID NOT RAISE` (test_calc.py:189) | **Код** (нийлбэр 110 > 100) | `@LAB_BUG` |
| 5 | AI2 `test_gpa_average_of_points[scores6-2.0]` — `[95, 75, 65, 55]` | `assert 1.75 == 2.0 ± 2.0e-06` | **AI** — hallucination: тайлбартаа `(4+2+1+0)/4` гэж зөв бичсэн ч үр дүнг 2.0 гэсэн (зөв нь 1.75) | Хүлээгдэх утгыг **1.75** болгож **ЗАССАН** |
| 6 | AI2 `test_gpa_average_of_points[scores7-2.5]` — `[100, 90, 80, 70, 60, 0]` | `assert 2.3333333333333335 == 2.5 ± 2.5e-06` | **AI** — hallucination: `(4+4+3+2+1+0)/6 = 14/6 ≈ 2.33`, 2.5 биш | Хүлээгдэх утгыг **14 / 6** болгож **ЗАССАН** |
| 7 | AI2 `test_total_score_lab_out_of_range_raises[41]` | `DID NOT RAISE` (test_calc.py:226) | **Код** | `pytest.param(41, marks=LAB_BUG)` |
| 8 | AI2 `test_total_score_lab_out_of_range_raises[42]` | `DID NOT RAISE` | **Код** | `marks=LAB_BUG` |
| 9 | AI2 `test_total_score_lab_out_of_range_raises[50]` | `DID NOT RAISE` | **Код** | `marks=LAB_BUG` |
| 10 | AI1 (давталт) `test_total_score_lab_float_boundary_rejected[40.001, 40.01, 45.5, 49.999, 50.0]` (5 тест) | `DID NOT RAISE` (`results/pytest-ai1-iter1-raw.txt`) | **Код** | `pytest.param(v, marks=LAB_BUG)` |
| 11 | AI1 (давталт) `test_total_score_multiple_fields_at_or_beyond_boundary_rejected[args1]` — `(10, 40.001, 10, 10, 30)` | `DID NOT RAISE` | **Код** | `marks=LAB_BUG` |
| 12 | AI2 (давталт) `test_total_score_lab_just_above_40_raises[40.001, 45]` | — (AI өөрөө xfail тавьсан тул улаан болоогүй) | **Код** | AI-гийн тавьсан `xfail(strict=True)`-ийг хэвээр үлдээсэн |

Нийт: **код буруу** — AI1-д 10, AI2-т 5 тест (бүгд нэг л нуугдсан алдаа); **AI буруу (hallucination)** — AI2-т 2 тест (арифметик), AI1-д 0. Алдааг барьсан нэг ч тестийг устгаагүй.

### Хэмжүүрээр давталт (Лекц 13-ын мөчлөг)

Анхны багц хоёулаа 100% / 100% хамралттай гарсан тул `term-missing`-ийн **Missing багана хоосон** байв. Давталтад үүнийг AI-д яг хэлээд, «хамралт 100% боловч спекийн хувьд дутуу шалгагдсан зүйл» (олон талбарын заагийн хослол, float зааг 39.999/40.0/40.001, «ҮРГЭЛЖ 0-100», gpa=4.0/credits=0) дээр тест нэмүүлсэн (`prompts/ai*.md`-ийн Prompt 2).

| | Өмнө (xfail засварын дараа) | Дараа (давталт 1) | Хамралт өмнө → дараа |
|---|---|---|---|
| AI 1 | 97 passed, 4 xfailed (`pytest-ai1-before.txt`) | 164 passed, 10 xfailed (`pytest-ai1-after.txt`) | Line 39/39 = 100.0%, Branch 30/30 = 100.0% → Line 39/39 = 100.0%, Branch 30/30 = 100.0% |
| AI 2 | 92 passed, 3 xfailed (`pytest-ai2-before.txt`) | 201 passed, 5 xfailed (`pytest-ai2-after.txt`) | Line 39/39 = 100.0%, Branch 30/30 = 100.0% → Line 39/39 = 100.0%, Branch 30/30 = 100.0% |

(`results/cov-ai1-before.json`, `cov-ai1-after.json`, `cov-ai2-before.json`, `cov-ai2-after.json`; `covpct-*.txt`.)
Хамралтын тоо өөрчлөгдөөгүй (дээд хэмжээндээ хүрсэн), гэвч давталт **алдаа илрүүлэх чадварыг** нэмсэн: AI1 нуугдсан алдааг барих тестийг 4-өөс 10 болгосон (float зааг 40.001, 49.999 зэрэг). Энэ нь хамралт хэмжүүр «хангалттай тест» гэдгийг хэлж чадахгүйн нэг жишээ.

### Асуулт: аль нэг AI нуугдсан алдааг олсон уу?

**Хоёулаа олсон.** AI1 (Sonnet) анхны багцдаа `(0, 50, 0, 0, 0),  # lab at the wrongly-accepted limit` гэж тайлбар бичиж, `test_total_score_lab_over_40_cannot_exceed_100` («Regression: lab limit must be 40, otherwise the total could reach 110») гэсэн тест зориулж бичсэн — өөрөөр хэлбэл кодыг уншаад спектэй зөрүүг шууд анзаарсан. AI2 (Haiku) лабын 41, 42, 50 утгыг ValueError өгөх ёстой гэж шалгаж, хариундаа «спецификацид лаб 0-40 гэсэн боловч calc.total_score нь lab > 50-д л алдаа өгдөг» гэж тэмдэглэсэн.
**Яагаад зөвхөн спецификацийг өгсөн үед л олох боломжтой вэ:** LLM-ийн oracle нь docstring-ийн «лаб 0-40» гэсэн байгалийн хэлний шаардлага. Хэрэв зөвхөн код (`lab > 50`) өгвөл AI кодыг «зөв» гэж үзээд одоогийн зан төлөвийг тест болгох (Pynguin-тэй адил regression oracle) байсан. Спецификаци ба кодыг **хамт** уншсанаар хоёрын зөрүүг (мөн алдааны мессеж «Лаб 0-40» ба шалгалт `> 50`-ийн зөрүүг) илрүүлж чадсан. Гэхдээ AI2-ийн арифметик hallucination харуулж байгаачлан LLM-ийн oracle **өөрөө алдаатай байж болох** тул улаан тест бүрийг спектэй гараар тулгах шаардлагатай.

---

## Харьцуулалт ба дүгнэлт

Тоо бүр `results/`-ийн JSON-оос `covpct.py`-гоор (AI-ууд давталтын дараах тоогоор):

| Арга | Line % | Branch % | Тест (passed / xfailed) | Нуугдсан алдааг олсон уу? | Эх файл |
|---|---|---|---|---|---|
| Pynguin | 38/39 = 97.4% | 29/30 = 96.7% | 23 / 1 | **Үгүй** — assertion нь одоогийн зан төлөвийг тэмдэглэдэг | `cov-pynguin.json` |
| Hypothesis | 38/39 = 97.4% | 29/30 = 96.7% | 17 / 1 | **Тийм** — `lab=41`, бусад 0 (20/20 ажиллуулалтад) | `cov-hypothesis.json` |
| AI 1 (Claude Sonnet 5.5) | 39/39 = 100.0% | 30/30 = 100.0% | 164 / 10 | **Тийм** — анхны багцад 4, давталтын дараа 10 тест | `cov-ai1-after.json` |
| AI 2 (Claude Haiku 5.5) | 39/39 = 100.0% | 30/30 = 100.0% | 201 / 5 | **Тийм** — 5 тест; гэхдээ 2 hallucination | `cov-ai2-after.json` |

### Дүгнэлт

1. **Pynguin** хамгийн бага хүний хүчээр (60 сек, нэг команд) 97.4% мөр / 96.7% салааны хамралт гаргасан ч, assertion-ууд нь кодын одоогийн гаралтыг «зөв» гэж тэмдэглэдэг regression oracle тул спекийн зөрчлийг (лаб 40 < x ≤ 50) олох чадваргүй байв.
2. Мөн Pynguin утгагүй оролт (`bytes`, `set`, `lambda`) ашигладаг, хувьсагчийн нэр нь уншигдахгүй тул тестүүд нь *хүн засварлах* бус *регресс барих* (refactoring-ийн өмнөх «snapshot») зорилгод илүү тохирно.
3. **Hypothesis** спецификацийг шинж чанар болгож бичсэн үед алдааг олсон бөгөөд хамгийн жижиг сөрөг жишээг (`lab=41`, бусад 0) автоматаар хумьж өгсөн нь алдааг ойлгоход маш үр дүнтэй байв.
4. Гэхдээ Hypothesis-ийн үр дүн **шинжийн зохиомжоос** бүрэн хамаарна: оролтыг спекийн мужид үүсгэсэн «0-100» шинж ногоон гарсан, харин «нэг талбар гадуур, бусад нь мужид» гэсэн алдааны гэрээ 20/20 удаа олсон — шинж ногоон байх нь алдаагүйн баталгаа биш.
5. **LLM** туслахууд хоёулаа спецификаци ба кодыг хамт уншиж алдааг шууд олсон, хамралт 100% хүрсэн; энэ нь байгалийн хэлний спекийг oracle болгон ашиглаж чаддагт оршино.
6. Харин LLM-ийн oracle өөрөө буруу байж болно: Haiku 5.5 `(4+2+1+0)/4`-ийг 2.0 гэх мэт 2 арифметик hallucination гаргасан тул улаан тест бүрийг «AI буруу уу, код буруу юу» гэж спектэй гараар тулгах ажил зайлшгүй.
7. **Хамралт өндөр ≠ алдаа олдог**: Pynguin ба Hypothesis хоёулаа 97.4% / 96.7% — ижил тоо, гэвч нэг нь алдааг олсон, нөгөө нь олоогүй; AI-ийн давталт хамралтыг өөрчлөөгүй ч алдаа барих тестийг 4-өөс 10 болгосон.
8. Энэ нь Лекц 9 (хамралтын шалгуур) ба Лекц 11 (mutation testing)-ийн гол санаатай нийцнэ: хамралт «аль мөр ажилласан»-ыг л хэмждэг, «юуг баталсан» (oracle-ийн хүч)-ыг хэмждэггүй — үүнийг mutation score илүү сайн хэмжинэ.
9. Төслийн хувьд: спецификацигүй хуучин (legacy) кодыг өөрчлөхөөс өмнө Pynguin-ээр regression сүлжээ үүсгэнэ; тодорхой инвариант/гэрээтэй (санхүү, тооцоолол, parser) модульд Hypothesis-ийг CI-д байнга ажиллуулна; шинэ функцийн эхний тестийн ноорог, зааг утгын жагсаалтыг LLM-ээр хурдан гаргаж, хүн хянана.
10. Хамгийн сайн үр дүн нь гурвыг хослуулах: LLM спекээс зааг утга ба гэрээ санал болгоно, Hypothesis түүнийг өргөн мужид шалгана, Pynguin хамралтын цоорхойг нөхнө — эцсийн шүүгч нь хүний уншсан спецификаци.

---

## Нэмэлт даалгавар — Сонголт 1: Mutation шүүлтүүр (mutmut 3.10.0)

Багц бүрд `pyproject.toml`-ын `[tool.mutmut]` хэсгийн `pytest_add_cli_args_test_selection` мөрийг ээлжлэн `["tests_pynguin/"]`, `["tests_hypothesis/"]`, `["tests_ai1/"]`, `["tests_ai2/"]` болгож `mutmut run`, `mutmut results` ажиллуулсан (гаралт: `results/mutmut-pynguin.txt`, `mutmut-hypothesis.txt`, `mutmut-ai1.txt`, `mutmut-ai2.txt`). Дараа нь амьд мутант бүрийг `mutmut show`-оор задалж, зөвхөн `ValueError`-ийн **мессежийг** өөрчилсөн мутант уу, эсвэл **логикийг** өөрчилсөн мутант уу гэж ангилсан (`results/mutmut-pynguin-survivors.txt` гэх мэт, багц бүрд нэг файл). Эцэст нь `pyproject.toml`-ыг анхны (`["tests_hypothesis/"]`) байдалд нь буцаасан.

| Багц | Мутант | Алсан 🎉 | Амьд 🙁 | Mutation score | Амьд: мессеж / логик | Line % / Branch % |
|---|---|---|---|---|---|---|
| Pynguin | 107 | 36 | 71 | **33.6%** | 25 / 46 | 97.4% / 96.7% |
| Hypothesis | 107 | 59 | 48 | **55.1%** | 25 / 23 | 97.4% / 96.7% |
| AI 1 (Sonnet 5.5) | 107 | 81 | 26 | **75.7%** | 25 / **1** | 100.0% / 100.0% |
| AI 2 (Haiku 5.5) | 107 | 81 | 26 | **75.7%** | 25 / **1** | 100.0% / 100.0% |

**Аль багц хамгийн олон мутант ална вэ?** AI1 ба AI2 тэнцүү (81/107). Мессежийн 25 мутант (`"XX...XX"`, `None`, том/жижиг үсэг) бүх багцад амьд үлдсэн — аль ч багц алдааны мессежийг шалгадаггүй (`pytest.raises(ValueError)` төрлийг л шалгана); эдгээрийг хасвал AI багцууд логикийн мутантын **81/82**-ыг алсан.
**Хамралтын хүснэгттэй зөрж байна уу? Тийм.** Pynguin ба Hypothesis **яг ижил** хамралттай (97.4% / 96.7%) боловч mutation score нь 33.6% ба 55.1% — бараг 2 дахин зөрүүтэй. Pynguin-ий 46 логик мутант амьд үлдсэн нь түүний санамсаргүй оролтууд (`credits=2034.62`, `bytes`) заагийн утгыг (90, 3.8, 15 ...) шалгадаггүйг харуулна. Hypothesis-ийн амьд 23 логик мутант нь голдуу заагийн шилжилт (`score >= 90` → `score > 90`, `gpa_val >= 3.8` → `gpa_val > 3.8`, `credits >= 15` → `credits >= 16`): монотон/олонлогийн шинж чанарууд «харьцангуй» тул яг ямар заагт дүн солигдохыг тогтоодоггүй. AI-ууд спекийн заагийг (89.99/90, 3.79/3.8, 14/15) тодорхой жагсаасан тул эдгээрийг алсан.
**AI багцын цорын ганц амьд логик мутант** `lab > 50` → `lab > 51` нь сонирхолтой: энэ хоёр мутант хоёулаа нуугдсан алдаатай (лаб 41-50-ыг хүлээн авдаг), тиймээс түүнийг барих тестүүд аль хэдийн `xfail` тул ялгаж чадахгүй — **xfail-ээр тэмдэглэсэн алдаатай бүс mutation testing-д «сохор цэг» болдог**.
Дүгнэлт: mutation score нь «тест юуг *баталж* байна» гэдгийг хэмждэг тул хамралтаас илүү бодитоор Pynguin < Hypothesis < AI гэсэн чанарын дарааллыг гаргаж, Лекц 11-ийн «хамралт бол шаардлагатай боловч хангалттай нөхцөл биш» гэдгийг баталлаа.

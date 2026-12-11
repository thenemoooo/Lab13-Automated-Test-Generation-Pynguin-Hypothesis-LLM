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

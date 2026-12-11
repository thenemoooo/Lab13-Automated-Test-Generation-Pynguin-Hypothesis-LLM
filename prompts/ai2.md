# AI 2 — Claude Haiku 5.5

- **AI туслах:** Claude (Anthropic), загвар **Claude Haiku 5.5** (`claude-haiku-5-5`) — AI 1-ээс өөр, жижиг/хурдан загвар
- **Хэрэгсэл:** Claude Code (desktop app) — тусдаа дэд агент (subagent)
- **Огноо:** 2026-12-11

## Prompt 1a (19:05) — анхны оролдлого (амжилтгүй)

AI 1-тэй **яг ижил** prompt (`prompts/ai1.md`-ийн Prompt 1: хэрэгсэлгүй, текстээр хариулах, `calc.py`-г бүтнээр нь хавсаргасан). Загвар хариугаа текстээр буцааж чадаагүй (хоосон хариу, дахин асуухад ч мөн адил) — тиймээс файлд бичүүлэх хэлбэрээр дахин өгсөн.

## Prompt 1b — анхны тест үүсгэлт

> Read the module `ai2/calc.py` (its docstring is the specification). Then do this task:
>
> Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий.
>
> Write the complete test file with the Write tool to `ai2/test_calc.py` (it must `import calc`; pytest runs with pythonpath=["."]). Do not run it, do not modify calc.py, use only Read and Write. When done, reply with one line: "written".

(`ai2/` нь Claude Code-ийн түр ажлын хавтас; тэнд байсан `calc.py` нь репогийн `calc.py`-гийн яг хуулбар, `test_calc_current.py` нь тухайн үеийн `tests_ai2/test_calc.py`-ийн хуулбар. Prompt-д бүтэн замыг өгсөн.)

**Хариу:** `tests_ai2/test_calc.py`-ийн эхний хэсэг (`# Давталт 1`-ээс өмнөх). AI хариундаа «спецификацид лаб 0-40 гэсэн боловч `lab > 50`-д л алдаа өгдөг ... зориуд суулгасан алдаа байж магадгүй» гэж тэмдэглэсэн.
Ажиллуулсан үр дүн: `results/pytest-ai2-raw.txt` — 5 failed, 90 passed; хамралт `results/cov-ai2-raw.json`.

## Prompt 2 — хамралтын давталт

> Read `ai2/calc.py` (docstring = specification) and the existing tests `ai2/test_calc_current.py`.
>
> Таны тестүүдийн хамралт (pytest --cov=calc --cov-branch --cov-report=term-missing):
>
> ```
> Name      Stmts   Miss Branch BrPart  Cover   Missing
> calc.py      39      0     30      0   100%
> 92 passed, 3 xfailed (лаб 41/42/50-ийг барьсан 3 тест — код спекийг зөрчсөн тул xfail). Мөн gpa-ийн хоёр хүлээгдэж буй утгыг (2.0 → 1.75, 2.5 → 14/6) арифметикийн алдаатай байсан тул зассан.
> ```
>
> Missing багана хоосон. Хамралт 100% боловч спецификацийн хувьд дутуу шалгагдсан зүйлсэд НЭМЭЛТ pytest тест бич: олон талбар нэгэн зэрэг заагт байх, float зааг (жнь 39.999, 40.0, 40.001), total_score-ийн «буцаах утга ҮРГЭЛЖ 0-100» шаардлагыг талбар бүрийн дээд заагийн хослолоор, scholarship-ийн gpa=4.0 ба credits=0 зааг. Арифметикаа сайн шалга.
>
> Write ONLY the new test functions (with `import pytest` and `import calc` at top) using the Write tool to `ai2/test_calc_extra.py`. Do not run anything, do not modify other files, use only Read and Write. Then reply with one line: "written".

**Хариу:** `tests_ai2/test_calc.py`-ийн `# Давталт 1` хэсэг (давхардсан `import pytest` / `import calc` мөрийг л хассан). Ажиллуулсан үр дүн: `results/pytest-ai2-iter1-raw.txt` — 201 passed, 5 xfailed (AI өөрөө шинэ лабын тестүүддээ `xfail(strict=True)` тавьсан — одоогийн файлын `LAB_BUG` загварыг дуурайсан).

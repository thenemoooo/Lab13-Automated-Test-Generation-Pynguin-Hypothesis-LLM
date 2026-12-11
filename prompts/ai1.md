# AI 1 — Claude Sonnet 5.5

- **AI туслах:** Claude (Anthropic), загвар **Claude Sonnet 5.5** (`claude-sonnet-5-5`)
- **Хэрэгсэл:** Claude Code (desktop app) — тусдаа дэд агент (subagent), хэрэгсэлгүй (no tools) горимд, зөвхөн текст хариу
- **Огноо:** 2026-12-11

## Prompt 1 (19:05) — анхны тест үүсгэлт

> Do NOT use any tools. Answer only with text. Your whole reply must be exactly one fenced python code block containing a complete file `tests_ai/test_calc.py` (it does `import calc`; pytest is configured with pythonpath=["."]). No explanation outside the block.
>
> Энэ Python модульд орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий.
>
> *(Үүний дараа `calc.py`-гийн БҮТЭН агуулга — спецификацийн docstring-тэй нь — ```python блок дотор хавсаргасан.)*

**Хариу:** `tests_ai1/test_calc.py`-ийн эхний хэсэг (`# Давталт 1` тэмдэглэгээнээс өмнөх бүх код). Оюутны хийсэн засвар: зөвхөн `LAB_BUG` xfail тэмдэглэгээ (README-ийн C хэсгийн хүснэгт).
Ажиллуулсан үр дүн: `results/pytest-ai1-raw.txt` — 4 failed, 97 passed; хамралт `results/cov-ai1-raw.json`.

## Prompt 2 — хамралтын давталт (Лекц 13-ын мөчлөг)

> Таны тестүүдийн хамралт (pytest --cov=calc --cov-branch --cov-report=term-missing):
>
> ```
> Name      Stmts   Miss Branch BrPart  Cover   Missing
> calc.py      39      0     30      0   100%
> 97 passed, 4 xfailed (лаб 40-өөс дээш утгыг барьсан 4 тест — код спекийг зөрчсөн тул xfail болгосон).
> ```
>
> Missing багана хоосон. Хамралт 100% боловч спецификацийн хувьд дутуу шалгагдсан зүйлсэд НЭМЭЛТ pytest тест бич: олон талбар нэгэн зэрэг заагт байх, float зааг (жнь 39.999, 40.0), total_score-ийн «буцаах утга ҮРГЭЛЖ 0-100» гэсэн шаардлагыг талбар бүрийн дээд заагийн хослолоор, scholarship-ийн gpa=4.0/credits=0 зааг. Do NOT use any tools. Reply with exactly one python block containing ONLY the new test functions to append to the existing file (it already imports math, pytest, calc).

**Хариу:** `tests_ai1/test_calc.py`-ийн `# Давталт 1` хэсэг. Ажиллуулсан үр дүн: `results/pytest-ai1-iter1-raw.txt` — 6 failed (бүгд лаб > 40), 164 passed, 4 xfailed.

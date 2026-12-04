# PLAN-CV-1 — Финализация сайта-визитки cv/

**Дата:** 2026-12-04
**Заказчик:** Егор Котов
**Статус моков:** утверждены (скрины `cv/shot-desktop.png`, `cv/shot-mobile.png`)
**Дизайн-система:** Apple (замеры wd-scan apple.com: foundations, buttons, links; токены в `:root` / `html[data-theme="dark"]`)

## Контекст

Одностраничная визитка в `cv/index.html` — самодостаточный HTML (инлайн CSS/JS, без сборки).
Сервится nginx-ом **под подпутью `/cv/`** (https://<host>/cv/), поэтому:

- все пути к локальным ресурсам — только относительные (`assets/...`);
- никаких `/home/...`, `http://127.0.0.1`, `file://` в href/src;
- favicon и прочие мелочи — inline (data-URI), без лишних файлов.

Разделы (мок): хиро → о себе → опыт (тезисы) → экспертиза (бенто) → проекты → AI-менторинг → контакты; футер-директория. Тема light/dark, scroll-reveal, count-up, `prefers-reduced-motion`.

## Задачи

| # | Задача | Статус |
|---|--------|--------|
| 1 | Моки хиро/о себе/опыт/экспертиза/проекты/менторинг/контакты утверждены Заказчиком | ✅ done |
| 2 | `cv/index.html` — вёрстка по токенам wd-scan (Apple), светлая/тёмная тема | ✅ done |
| 3 | Семантика: `nav` / `main` > `section` / `footer`, h1 один | ✅ done |
| 4 | Meta: `description` (ru), `og:title`, `og:description`, `og:image` (assets/egor.webp) | ✅ done |
| 5 | Favicon — inline SVG data-URI «ЕК», без отдельного файла | ✅ done |
| 6 | Подсказка про self-signed сертификат у ссылки «Играть ›» (манчкин) | ✅ done |
| 7 | Все пути относительные (под /cv/), без абсолюных/локальных dev-путей | ✅ done |
| 8 | `scripts/check-cv.py` — санити-чекер (парсинг, пути, ресурсы, секреты, .env) | ✅ done |
| 9 | `.github/workflows/ci.yml` — checkout + check-cv на push/PR | ✅ done |
| 10 | `README.md` — описание, структура, локальный просмотр, деплой, проверки | ✅ done |
| 11 | Верификация: check-cv проходит; Playwright 1440/390 — скрины, без разъездов | ✅ done |
| 12 | Коммит и пуш в realax07/ekotov | ⬜ TODO — ПМ |

## Деплой

- Путь публикации: `/cv` (https://<host>/cv/) через nginx — alias на содержимое `cv/`.
- Пайплайн: код готовит агент → ПМ верифицирует (check-cv + скрины) → коммит → пуш → деплой.

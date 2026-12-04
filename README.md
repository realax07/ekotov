# ekotov — сайт-визитка

Одностраничная визитка Егора Котова (Head of Engineering) в `cv/`. Самодостаточный HTML:
инлайн CSS/JS, без сборки и внешних зависимостей. Дизайн — Apple-стиль по замерам
wd-scan apple.com (токены в `:root` и `html[data-theme="dark"]`).

Публикуется **под подпутью `/cv/`**: https://<host>/cv/

## Структура

```
cv/
  index.html            # визитка: хиро / о себе / опыт / экспертиза / проекты / менторинг / контакты
  assets/
    egor.webp           # портрет (также og:image)
    projects/           # скриншоты проектов
scripts/
  check-cv.py           # санити-чекер (пути, ресурсы, секреты, .env)
.github/workflows/ci.yml
PLAN-CV-1.md            # план реализации и статусы
```

## Локальный просмотр

```bash
# путь /cv/ важен: все пути в странице относительные
python3 -m http.server 8000 &
open http://127.0.0.1:8000/cv/index.html
```

Или просто открыть `cv/index.html` в браузере.

## Проверки

```bash
python3 scripts/check-cv.py
```

Чекер проверяет: парсинг `cv/index.html` (html.parser), отсутствие абсолютных/dev-путей
(`/home`, `http://127.0.0.1`) в href/src, существование всех локальных ресурсов на диске,
отсутствие секретов/токенов в value-позициях и файлов `.env` в `cv/`.
Тот же скрипт гоняется в CI (`.github/workflows/ci.yml`) на каждый push/PR.

## Деплой

Nginx отдаёт содержимое `cv/` под подпутью `/cv/`:

```nginx
location /cv/ {
    alias /srv/ekotov/cv/;
    index index.html;
}
```

Пайплайн: код готовит агент → ПМ верифицирует (check-cv + скриншоты Playwright 1440/390)
→ коммит → пуш → деплой на сервер.

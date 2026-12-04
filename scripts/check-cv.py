#!/usr/bin/env python3
"""Санити-чекер сайта-визитки cv/.

Проверки:
  (a) cv/index.html парсится html.parser;
  (b) в href/src нет абсолютных путей /home или http://127.0.0.1;
  (c) все локальные src/href существуют на диске;
  (d) в репо нет секретов/токенов/ключей в value-позициях;
  (e) в cv/ нет файлов .env.

Код возврата 0 — всё чисто, 1 — найдены ошибки.
Запуск из корня репо: python3 scripts/check-cv.py
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CV_DIR = REPO / "cv"
# Все html-страницы сайта (index + проекты и будущие).
PAGES = sorted(CV_DIR.glob("*.html"))

# Схемы и якоря, которые не проверяем на диске.
SKIP_PREFIXES = ("#", "mailto:", "tel:", "http://", "https://", "data:")

ABSOLUTE_BAD = re.compile(r"(/home/|http://127\.0\.0\.1)")

SECRET_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in (
        r"\bapi[_-]?key\s*[=:]\s*[\"'][^\"']{8,}[\"']",
        r"\bapikey\s*[=:]\s*[\"'][^\"']{8,}[\"']",
        r"\btoken\s*[=:]\s*[\"'][^\"']{8,}[\"']",
        r"\bpassword\s*[=:]\s*[\"'][^\"']{4,}[\"']",
        r"\bsecret\s*[=:]\s*[\"'][^\"']{8,}[\"']",
        r"\baws_secret_access_key\s*[=:]\s*[\"'][^\"']{8,}[\"']",
        r"\bbearer\s+[a-z0-9._\-]{20,}",
        r"gh[pousr]_[A-Za-z0-9]{20,}",          # GitHub tokens
        r"sk-[A-Za-z0-9]{20,}",                  # OpenAI-style keys
        r"xox[baprs]-[A-Za-z0-9\-]{10,}",       # Slack tokens
    )
]

SECRET_SKIP_DIRS = {".git", "node_modules", ".hermes", "__pycache__"}
SECRET_TEXT_EXT = {
    ".py", ".md", ".html", ".css", ".js", ".json", ".yml", ".yaml",
    ".toml", ".txt", ".sh", ".cfg", ".ini", ".xml", ".svg",
}


class ParseChecker(HTMLParser):
    """Парсинг + учёт ошибок html.parser (позиция при исключении)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.errors: list[str] = []

    def error(self, message):  # pragma: no cover - вызывается парсером
        self.errors.append(message)


def collect_attrs(html_text: str):
    """Возвращает [(attr, value, line)] для href/src из cv/index.html."""
    out = []
    parser = ParseChecker()
    try:
        parser.feed(html_text)
        parser.close()
    except Exception as exc:  # (a) — нарушение парсинга
        out.append(("__parse_error__", str(exc), parser.getpos()[0]))
        return out, [f"cv/index.html не парсится html.parser: {exc}"], True

    # Повторный проход с фиксацией позиций href/src.
    line = 1
    for match in re.finditer(r'<[^>]+>', html_text):
        line = html_text.count("\n", 0, match.start()) + 1
        tag = match.group(0)
        for m in re.finditer(
            r'\b(href|src)\s*=\s*("([^"]*)"|\'([^\']*)\')', tag
        ):
            attr, val = m.group(1), m.group(2)
            value = val[1:-1] if val[:1] in ('"', "'") else val
            out.append((attr, value, line))
    return out, [], False


def main() -> int:
    errors: list[str] = []

    # (a)+(b)+(c) — все html-страницы cv/
    if not PAGES:
        errors.append("cv/*.html не найдены")
    for page in PAGES:
        html_text = page.read_text(encoding="utf-8")
        attrs, parse_errors, broken = collect_attrs(html_text)
        if broken:
            errors.extend(f"{page.name}: {m}" for m in parse_errors)
        for attr, value, line in attrs:
            if attr == "__parse_error__":
                continue
            if not value or value.startswith(SKIP_PREFIXES):
                continue
            base = value.split("#", 1)[0]  # якорь не влияет на существование файла
            if not base:
                continue
            if ABSOLUTE_BAD.search(value):  # (b)
                errors.append(f"{page.name}, строка {line}: абсолютный путь в {attr}=\"{value}\"")
                continue
            target = (CV_DIR / base).resolve()  # (c) — пути относительны cv/
            if not target.exists():
                errors.append(f"{page.name}, строка {line}: {attr}=\"{value}\" — файл не найден")

    # (d) — секреты по текстовым файлам репо
    for path in sorted(REPO.rglob("*")):
        if path.is_dir():
            continue
        rel = path.relative_to(REPO)
        if any(part in SECRET_SKIP_DIRS for part in rel.parts):
            continue
        if path.name.startswith(".env"):
            continue  # покрыто проверкой (e)
        if path.suffix.lower() not in SECRET_TEXT_EXT:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    errors.append(
                        f"{rel}:{lineno}: похоже на секрет: {line.strip()[:80]}"
                    )

    # (e) — .env в cv/
    for env_file in sorted(CV_DIR.rglob(".env*")):
        errors.append(f"cv/: найден файл окружения {env_file.relative_to(REPO)}")

    if errors:
        print("FAIL:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("OK: html-страницы, пути, ресурсы, секреты, .env — чисто")
    return 0


if __name__ == "__main__":
    sys.exit(main())

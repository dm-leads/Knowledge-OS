---
type: manifest
repo_type: engine
status: active
description: |
  Хуки Claude Code устройства — исходник в каноне. Папка `~/.claude/hooks` — ссылка сюда; подключение хука —
  запись в `~/.claude/settings.json` с путём `C:/Users/<пользователь>/.claude/hooks/<файл>`.
author: Дмитрий + Claude (AI-assistant)
created: 2026-09-28
updated: 2026-09-28
review_cycle: 6m
last_reviewed: 2026-09-28
tags:
  - manifest
  - хуки
---

# Хуки — _manifest

Хук — запрет в коде: промпт нарушается, хук нет. Исходник один, здесь; в `~/.claude/hooks` — ссылка-переход
(Бутстрап канона, шаг 3б), поэтому правка хука сразу действует на устройстве, а на новом устройстве защита не
теряется.

| Хук | Событие | Что запрещает | Тест |
|---|---|---|---|
| `block_last30days_publish.py` | `PreToolUse`, Bash, если в команде `last30days` | Выгрузку отчёта навыка last30days на внешний хостинг (`--publish`, `--publish-html`): исследования наружу — только по явному решению владельца | `test_block_last30days_publish.py` |
| `marketer_answer_check.py` | `Stop` в описании агента `marketer` (у субагента — `SubagentStop`), только для его ответов | Ответ агента-маркетолога с обещанием результата за срок, числом без статуса, без строки происхождения и документа канона, с отменённым правилом из журнала решений проекта, с непрочитанным файлом проекта, с ложным «проверено» — возвращает агенту с цитатами на доработку; повторный проход не блокирует. Журнал срабатываний — переменная `MARKETER_CHECK_LOG` | `test_marketer_answer_check.py` (синтетика и реальные ответы прогона 10.12.2026) |

Хук агента подключается не в `settings.json`, а в описании агента (`_Движок/Исходники агентов/marketer.md`, поле
`hooks`, ADR-0011): работает только на его ответах.

Подключение в `~/.claude/settings.json` (раздел `hooks`):

```json
"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command",
  "command": "PYTHONIOENCODING=utf-8 python \"C:/Users/<пользователь>/.claude/hooks/block_last30days_publish.py\"",
  "if": "Bash(*last30days*)", "timeout": 15, "statusMessage": "Проверка: last30days не публикует наружу"}]}]
```

Тесты: из этой папки `py -3 -m pytest -q -p no:cacheprovider`.

## Синхронизация канона с GitHub (с 04.11.2026)

| Хук | Событие | Что делает | Тест |
|---|---|---|---|
| `git/post-commit` | коммит в репозитории канона | `kos_sync.py push`: скан добавленных строк на секреты и ПДн → `git push --follow-tags`; секрет — отправка останавливается | `../Инструменты/test_kos_sync.py` |
| `kos_sync.py pull --brief` | `SessionStart` Claude Code | Подтягивает GitHub (только перемотка вперёд) и пишет агенту строку «канон: …» | там же |

Подключение: git-хук — `py -3 "D:/Knowledge-OS/_Движок/Инструменты/kos_sync.py" install` (ставит `core.hooksPath`
канона на `_Движок/Хуки/git`); хук сессии — в `~/.claude/settings.json`:

```json
"SessionStart": [{"hooks": [{"type": "command",
  "command": "PYTHONIOENCODING=utf-8 python \"D:/Knowledge-OS/_Движок/Инструменты/kos_sync.py\" pull --brief",
  "timeout": 25, "statusMessage": "Канон: синхронизация с GitHub"}]}]
```

# Связанные документы

- [Бутстрап — Настройка движка Knowledge-OS](<../Сценарии/Бутстрап — Настройка движка Knowledge-OS.md>)
- [Справочник — Сторонние навыки](<../../Экосистема инструментов/03 — Ресурсы/Оценки инструментов/Справочник — Сторонние навыки (источники, версии, установка).md>)

# YTY UNIVERSAL ↔ QA & AQA ENGINE — контракт интеграции

Дата: 2026-12-05 · Статус: `LOCAL_INTEGRATION_VERIFIED / CONSUMER_CONTRACTS_PREPARED`

## 1. Границы ответственности (утверждено владельцем)

- **YTY UNIVERSAL** — знания, SKILL, промпты, стандарты, разрешения, маршрутизация, capability probe и механизмы подключения. Не является вторым QA engine, QA Hub, Cloud Orchestrator или глобальным диспетчером.
- **YTY QA & AQA ENGINE** — самостоятельный программный runtime тестирования; работает локально и не копирует методологию Universal.
- **YTY AI QA Hub** — мониторинг, сбор результатов и управление качеством; получает только read-only JSON-отчёты.
- **YTY Cloud Orchestrator** — координация задач, leases, бюджетов, одобрений и приём доказательств.
- `CHAT - PROMPT` — часть YTY UNIVERSAL, не отдельный проект.

## 2. Версии и закрепление

- Канонический SKILL: `/Скиллы/CHAT - PROMPT/YTY-QA-AQA-ENGINE/`, `skill_version = 1.1.0`.
- Локальный неизменяемый снимок: `YTY-QA-AQA-ENGINE/reference/universal-skill-v1.1.0/` — 24 документа, манифест `YTY-QA-AQA-ENGINE/reference/SHA256SUMS.txt` SHA-256 `707a5c4b325347b420e8e5a8c8593d215fcb51e218099313dbf91287430b5e46`; проверено 24/24, расхождений 0.
- `runtime_version` определяется отдельно вызовом `yty-qa --version`; версия SKILL и версия runtime **никогда не смешиваются**.
- Universal хранит только pin и адрес снимка; копию канонической Library не создаёт.

## 3. Маршрутизация

- 29 QA-алиасов из `QA_QUICK_COMMANDS.md` v1.1.0, включая **7 новых Evidence-First**: `QA EVIDENCE`, `QA STRICT`, `QA REPRODUCE`, `QA FALSE POSITIVE`, `QA VERIFY REPORT`, `QA CODE REVIEW`, `QA CONFIRMED ONLY`.
- Все 22 базовых алиаса сохранены; 66 базовых команд, 60 промптов, 10 модулей и три исходных промпта не изменены.
- Обязательные gates при любом QA-режиме: `QA_EVIDENCE_ENGINE.md`, `QA_FALSE_POSITIVE_GATE.md`, `QA_REQUIREMENTS_ORACLE.md`, `QA_BUG_REPRODUCTION.md`, `QA_SEVERITY_ENGINE.md`, `QA_REPORT_VALIDATOR.md` + master-правила.
- Неизвестный алиас отклоняется (`QA_ALIAS_UNKNOWN`), режим не даёт дополнительных полномочий.

## 4. Контракт задачи (Universal → QA ENGINE / исполнитель)

Поле | Тип | Назначение
---|---|---
`schema_version` | int | сейчас `1`
`task_id`, `project_id`, `target` | str | идентификация задачи и цели
`scope` | str | по умолчанию `read-only`
`permission_receipt_ref` | str/null | ссылка на доверенную квитанцию, не произвольный JSON
`mode` | str | выбранный QA-алиас
`required_gates` | list[str] | шесть Evidence-First модулей
`skill_version` | str | `1.1.0`, pin канонического SKILL
`runtime_version` | str/null | версия реального runtime, отдельно
`runtime_status` | str | `AVAILABLE` / `UNAVAILABLE`
`artifacts` | list[str] | файлы методологии с SHA в `skill_sha256`
`limits` | object | `network=NONE`, `project_writes=false`, `max_attempts=1`, `retries=0`, `extra_spend_usd=0`
`oracle_sources` | list | доверенные источники oracle
`execution_authorized` | bool | всегда `false`
`delivery` | str | `PREPARED_NOT_SENT`

`python -B source/qa_integration.py --prepare-task <request.json>` формирует такой пакет только после верификации снимка SKILL.

## 5. Контракт результата и безопасный fallback

- `verify_result()` fail-closed: требуется `prepared` пакет; runtime-статус берётся только из него; связываются `task_id`, `mode`, `skill_version`, `skill_sha256`, `runtime_version`; схема, известный `verdict`, nonempty `artifacts` с hex SHA-256, обязательный `limitations`. CLI требует `--prepared`.
- Если runtime недоступен или пакет не связан, `verdict=PASS` **никогда** не принимается → `FALSE_PASS_BLOCKED` / `INVALID`; exit code 2.
- При отсутствии runtime Universal генерирует `SKILL_ONLY` с ограничениями `RUNTIME_UNAVAILABLE`, `NO_RUNTIME_EVIDENCE`, `NO_FALSE_PASS`, `AI_GUIDANCE_ONLY` — это рекомендации AI, не доказательство прогона.
- Нет сети, нет dispatch, нет записи в целевой проект, ключи и секреты не выводятся.

## 6. Передача потребителям

- **QA ENGINE**: получает `prepare_task` пакет и локальный снимок SKILL по ссылке; запускает свой fixture/task через собственный CLI; отчёт возвращает с артефактами и SHA.
- **QA Hub**: получает только read-only JSON-отчёт с verdict, счётчиками и ограничениями; Universal не дублирует мониторинг.
- **Cloud Orchestrator**: получает квитанцию/результат через existing intake; Universal не создаёт вторую очередь и не выдаёт допуски.

## 6a. Готовые пакеты передачи

**QA ENGINE:** взять `prepare_task` пакет (schema 1), удостовериться, что `skill_version=1.1.0` и `skill_sha256=707a5c4b…0b5e46`, выполнить собственный fixture/task локально без сети, вернуть JSON с `verdict`, `test_counts`, `artifacts[].sha256`, `limitations`, `runtime_version`. При отсутствии снимка — `NO_ACCESS`, не PASS.

**QA Hub:** принять только read-only JSON-отчёт QA ENGINE; сохранить verdict, счётчики и SHA артефактов; не инициировать повторный прогон и не изменять исходный проект.

**Cloud Orchestrator:** принять квитанцию через существующий `--intake-approved` / verified-packet путь; связать `task_id`, `skill_version`, `runtime_version`, `permission_receipt_ref` и SHA отчёта; новый dispatch требует отдельной одобренной карточки. Universal не создаёт вторую очередь и не выдаёт допуски.

## 7. Фактическая проверка совместимости

| Проверка | Результат |
|---|---|
| `check_catalog.py` | 93 файла, 61 промпт, 10 модулей, 66 команд, 92 SHA-256 — без изменений |
| Windows `run_checks.py --junit ../windows-qa-intents-junit.xml` | **158/158 PASS, exit 0** |
| Linux Docker `python:3.12-slim --network none`, из ZIP | **158 тестов, 7 skip (нет снимка SKILL в контейнере), exit 0** |
| Снимок SKILL v1.1.0 | 24/24 файла, SHA-256 совпали |
| QA-алиасы | 29 = 22 базовых + 7 Evidence-First |
| Auto Installer / adapterы / режимы | регрессия PASS, обратная совместимость сохранена |
| Живой QA-прогон QA ENGINE | **GO, 2/2 PASS** (`https://example.com`, контракт `yty-qa/approved-target`, run `b403aebdef0245bd94fc15e1fa16216b`) |
| Живой QA-прогон через мост Universal | **NOT_RUN** (мост по-прежнему готовит пакет и проверяет результат, но сам внешний target не запускает) |

Архив: `YTY_UNIVERSAL_v4.2.1_QA_REVIEW_FIX_PREVIEW.zip`, 577542 байт, SHA-256 `0e5f8a287360a0689d171b94f4aaa41dbc76919a63ed8e9428420095c4dda3b1`. Bridge доступен через `adapter_engine.py qa`.

## 8. Открытые условия

- Pin Orchestrator указывает на `QA_REVIEW_FIX_PACKAGE_NAME` и не менялся после публичного релиза: смена pin требует отдельного разрешения владельца.
- В соседнем `YTY-QA-AQA-ENGINE` полный `pytest -q` — **104 passed** (90 прежних + 14 тестов нового live-target контура), ruff 0; Universal не копирует и не перезаписывает этот проект.
- Отчёт ChatGPT о v4.2.2 (117/117 Linux) принят как внешнее доказательство другого кандидата; исходников 24 QA-файлов локально нет.
- Живой прогон выполнен самим QA ENGINE против `https://example.com` (публичный демонстрационный сайт, не продукт владельца). Это подтверждает работоспособность контура, но не аттестует удалённую сторону и не заменяет приёмку реального продукта.
- Windows target продукта, API/браузерные smoke-тесты продукта и consumer-приёмка Orchestrator — NOT_RUN.

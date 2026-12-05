---
name: yty-universal
description: Восстановление контекста, разработка, приёмка и передача проекта YTY UNIVERSAL.
---

# YTY UNIVERSAL

YTY UNIVERSAL — переносимый стандарт AI-разработки. Universal Core содержит каталог и маршрутизацию. Capability Engine классифицирует доступные возможности. Universal Adapter Engine готовит локальные интеграции. Reliability Engine проверяет полномочия, доказательства, бюджеты и восстановление. Auto Installer управляет установкой и обновлением. Standalone работает самостоятельно, Orchestrated передаёт контракт внешнему Cloud Orchestrator.

Рабочий каталог — D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Universal. Исходники — source. Канонический локальный CURRENT и handoff — YTY_UNIVERSAL_REAL_STATE_AND_CONSOLIDATED_DOCS_20261125.md. Самодостаточный мегапромпт передачи другому AI — MASTER_CONTINUATION_PROMPT.md. Этот проектный SKILL отличается по назначению от библиотечного source/prompts/SKILL.md, который входит в дистрибутив.

Публичный выпуск: тег `v4.2.1` в `https://github.com/TokhirjonYuldoshev/YTY-Universal`, артефакт `YTY_UNIVERSAL_v4.2.1_QA_REVIEW_FIX_PREVIEW.zip` (SHA-256 `0e5f8a287360a0689d171b94f4aaa41dbc76919a63ed8e9428420095c4dda3b1`), приёмка в `FINAL_ACCEPTANCE.md`, описание выпуска в `RELEASE_NOTES_v4.2.1.md`.

## Восстановление и работа

1. Прочитай AGENTS.md, текущий раздел CURRENT, source/README.md и WINDOWS_ACCEPTANCE.md. Определи границу между рабочими исходниками и проверенным ZIP. Сверь Git при его наличии.
2. Используй Python 3.14, PowerShell и CMD. Для проверки наличия CLI выполни python -B source/prompts/capability_engine.py --probe-local. Наличие инструмента не даёт полномочий.
3. Реализуй минимальное изменение. Запусти целевые тесты, а на значимом checkpoint — python -B prompts/check_catalog.py и python -B run_checks.py --junit ../windows-<checkpoint>-junit.xml из source. Используй отдельный JUnit-файл и изолированные проекты.
4. Сохрани статус, точные команды, коды выхода, хеши, открытые критерии и следующую задачу. При передаче сообщи последний подтверждённый checkpoint и следующую команду. Продолжай утверждённую работу без запроса подтверждения на каждый шаг.

В Antigravity выбери локальный проект YTY-Universal и открой меню `/` без отправки сообщения. Набор из 14 имён должен совпадать с каталогом `.agent/skills`. На Windows это подтверждено в клиенте.

Для ручной проверки выбери `yty-status` и режим Request Review. Запроси чтение LATEST_REPORT.md и сводку из трёх пунктов. Ручной прогон подтверждён в Antigravity. Автоматический пилот Orchestrator проверяется отдельно.

Для смены регистра имени принадлежащего установщику файла или каталога используй закреплённый snapshot и `--allow-retired-paths`. При прерывании используй `--recover-from` с тем же pin. Текущий ZIP `YTY_UNIVERSAL_v4.2.1_QA_REVIEW_FIX_PREVIEW.zip` (577542 байт, SHA-256 `0e5f8a287360a0689d171b94f4aaa41dbc76919a63ed8e9428420095c4dda3b1`) и отчёт Windows `windows-qa-intents-junit.xml` (158/158 PASS, exit 0) указаны в CURRENT. Проверка результата требует `--prepared`: без привязки к пакету PASS невозможен. QA-мост доступен через `adapter_engine.py qa`. Для подключения внешнего QA ENGINE используй `python -B source/qa_integration.py --probe` и контракт `QA_INTEGRATION_CONTRACT.md`; версии SKILL (1.1.0) и runtime разделены, при недоступном runtime PASS запрещён. Проверенный контур внешнего target реализован в самом QA ENGINE: `run-target <envelope.json> --approval-sha256 <sha256>`, затем `validate-target runs/<run-id>/report.json` (контракт `yty-qa/approved-target`, только GET, allow-list хоста, тела не сохраняются); подтверждён живой прогон `https://example.com` — GO, 2/2 PASS, run `b403aebdef0245bd94fc15e1fa16216b`. Для task-aware цепочки используй `executors --task <текст>`: 12 попыток, `executionAuthorized=false`. Архивные checkpoint — `YTY_UNIVERSAL_v4.2.1_RC_DOCS_FIX_PREVIEW.zip`, `YTY_UNIVERSAL_v4.2.1_REL07_VERIFIED_PREVIEW.zip`.

При передаче утверждённой карточки в Work Queue используй `execution_queue` из проверенной политики Orchestrator. Запись должна быть запланирована и привязана к SHA утверждённых байтов карточки. Отмена сохраняется при повторном импорте.

При приёмке сверяй результаты Windows и Linux по платформам. В Linux и на Windows (при включённом Developer Mode) все три symlink-проверки (`REL-07`) прошли: Windows `136/136 PASS, 0 skips, exit 0`. Для живого пилота сверяй READY, предел запросов и нулевой бюджет до отправки. HARD_CAP_NOT_ENFORCEABLE означает остановку до модели.

## Автоматическая синхронизация

После задачи, этапа, существенного изменения, остановки, блокера и до handoff обнови CURRENT, существующие документы по затронутой области, корневые LATEST_REPORT.md и SKILL.md. Экспорт — C:\Users\YTY\Pictures\REPORT\YTY-Universal. В нём хранятся только актуальные LATEST_REPORT.md и SKILL.md.

Проверь путь, его предков и файлы на reparse points и ссылки. Убедись, что в папке находятся только эти два файла либо отдельно подтверждённые управляемые устаревшие копии. При неизвестном файле останови операцию публикации и сохрани остальные документы проекта. Издатель определяет старые копии по имени, поэтому проверка фактической принадлежности обязательна. Для записи выполняй:

    python -B D:\SSD-HDD\QA\YTY_Project\tools\sync_report_skill.py --project YTY-Universal
    python -B D:\SSD-HDD\QA\YTY_Project\tools\sync_report_skill.py --project YTY-Universal --check

Издатель записывает и проверяет временные файлы, атомарно заменяет каждый экспорт и проверяет результат перед очисткой. Удалять только подтверждённые управляемые копии внутри этой папки. Не трогать OneDrive и каталоги других проектов. Отдельный фоновый процесс не нужен.

## Очерёдность исполнителей

OpenCode Go → OpenCode (только внутренний канал, внешний egress недоступен) → Codex → Antigravity → Claude Code → ChatGPT → Gemini Chat → Groq → Gemini CLI → Cursor → GitHub Copilot → локальный AI.

Antigravity подключён workspace Skills в .agent/skills. Файлы Antigravity управляются отдельно от Codex. Список можно получить командой python -B source/prompts/adapter_engine.py executors. Указание --ready означает проверенную оператором готовность; --go-included требует подтверждённого включённого использования без дополнительных расходов.

## Полномочия и ограничения

Локальная разработка, синтетические тесты и сборки разрешены. Дополнительные расходы — 0. Не публикуй, не выполняй push, merge, deploy, live pilot или доставку задач без допуска. Сохраняй пользовательские данные и оригинальные промпты 01–03. Не записывай секреты.

Проверенный локальный архив — YTY_UNIVERSAL_v4.2.1_GO_FIRST_PREVIEW.zip, 564602 байт, SHA-256 223693c77f62fe78968865936c7c4b636761b659113a07589b258d2a79c523b8 (Go первый, Free внутренний канал с `externalEgressUnavailable: ["opencode"]`; обновлены CHECKSUMS, manifest, evidence и документация). Архивная сборка YTY_UNIVERSAL_v4.2.1_RC_DOCS_FIX_PREVIEW.zip, 563470 байт, SHA-256 2f87bcd15b806587abab9393945d519d3ed303770f2fbd565f4544454bc69039 (документальная правка строки 45 в README.md). Архивный checkpoint — YTY_UNIVERSAL_v4.2.1_REL07_VERIFIED_PREVIEW.zip, 563422 байт, SHA-256 b30521d645f55edec16a8349f6db7e796eefb37036dcec299e40b6eecf212288. Для локальной проверки пакета используй task --verify-packet и отдельно закреплённый хеш CHECKSUMS.md через --catalog-pin. При resumed-пакете также используй прежний запрос, checkpoint и сверенный prior-outcome. MATCHED_OFFLINE не даёт полномочий на исполнение. Windows REL-07 закрыт (`136/136 PASS, exit 0`); живой пилот Closed через OpenCode Go (`OPENCODE_GO_LIVE_PILOT_VERIFIED`, HTTP 200, `cost=0`), прежний Free-роут для внешних клиентов непригоден. Остаются discovery клиентов, апгрейд с `v4.1` и независимый аудит. Точное состояние — в CURRENT.

## Непрерывная разработка и AUTO NEXT

Восстанови последний проверенный checkpoint и продолжай утверждённый roadmap по циклу RESTORE → SELECT → PLAN → IMPLEMENT → TEST → FIX → VERIFY → SAVE → DONE → NEXT. После фиксации результата сразу возьми следующую доступную задачу. При частичном блокере запиши его точную причину и продолжи независимую задачу. При неизвестном исходе внешней операции сначала проверь фактический результат. Не повторяй её автоматически.

Работай в утверждённой области без дополнительных расходов. Для необратимых действий, важных удалений, серверов, VPN, секретов, глобальных настроек, других проектов, публикации и production требуется отдельное явное разрешение. При исчерпании доступного сеанса обнови CURRENT, SKILL и LATEST_REPORT, проверь экспорт, оставь следующий точный шаг. Передачу отмечай как подготовленную, пока получение не подтверждено.

Для передачи инструкций клиенту без доступа к каталогу используй task --portable-text. Вывод — локально подготовленный пакет, исполнение NOT_RUN.

При проверке со стороны Cloud Orchestrator используй его tools/universal_resolver.py --verify-packet с независимо полученной привязкой, доверенным архивом и pin. Статус VERIFIED_FOR_RUNTIME_REVIEW оставляет допуск и очередь за runtime.

До допуска проверяй Universal-пакет в Orchestrator с --preview-draft и отдельной проверенной политикой scope. DRAFT_PREVIEW не разрешает отправку, запись очереди или запуск.

Подтверждённую карточку Universal принимай в Cloud Orchestrator через universal_resolver.py --intake-approved с независимым SHA карточки, привязкой и политикой области. Для REL07_VERIFIED_PREVIEW используй `state/universal-v4.2.1-rel07-verified-manifest.json` (113 записей, `UNIVERSAL_PACKAGE_VERIFIED`). Для архивного RC_DOCS_FIX_PREVIEW используй `state/universal-v4.2.1-rc-docs-fix-manifest.json` (113 записей, `UNIVERSAL_PACKAGE_VERIFIED`, pin `2f87bcd15b806587abab9393945d519d3ed303770f2fbd565f4544454bc69039`). Для архивного GROQ_PRIORITY_PREVIEW — `state/universal-v4.2.1-groq-priority-manifest.json` (113 записей, pin `2718bbec968e3d4758ee5d3957a9a937027304f86f6b0ddc502befeb407f3d69`). Для текущего GO_FIRST_PREVIEW — `state/universal-v4.2.1-go-first-manifest.json` (113 записей, pin `223693c77f62fe78968865936c7c4b636761b659113a07589b258d2a79c523b8`). Для OpenCode Free (`opencode/big-pickle`) реализован одноразовый host-pinned контроллер `tools/opencode_free_egress.py` (`--probe-local` → `PINNED_FREE_LOCAL_PROBE_VERIFIED`, повтор `MODEL_RESERVATION_DENIED`). Регрессия Orchestrator 599/599 PASS (exit 0). Живой пилот успешно выполнен через Go-роут (`/inference/go/openai/v1/chat/completions`, `deepseek-v4.1-flash`, обязательный `x-opencode-session`, `cost=0`, повтор `GO_EGRESS_CAP_EXCEEDED`); отчёт `reports/maintenance/opencode-go-live-pilot-report.json`. Free-контракт как постоянный канал для внешних клиентов не использовать. Постоянный Go-контракт: `tools/opencode_go_egress.py` + `tests/test_opencode_go_egress.py` (`--check-policy` → `GO_POLICY_OK`, `--probe-local` → `PINNED_GO_LOCAL_PROBE_VERIFIED`, `--run-live` только по явному флагу); регрессия Orchestrator 613/613 PASS. Ключ по указанию владельца не отзывать. Локальный финал и чеклист независимой проверки — в `FINAL_ACCEPTANCE.md`; аудит-пакет `AUDIT_PACKET.json` (`PREPARED_NOT_SENT`) проверен через `AUDIT_PACKET_VERIFICATION.json`. Проект опубликован в приватном GitHub `TokhirjonYuldoshev/YTY-Universal` (main, коммит `3fec898`), канонический публичный release/tag не создавался.

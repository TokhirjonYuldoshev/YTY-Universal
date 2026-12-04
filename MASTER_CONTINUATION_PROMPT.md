# MASTER CONTINUATION PROMPT — YTY UNIVERSAL

> Самодостаточный промпт передачи (AI Handoff) для продолжения работы над проектом **YTY UNIVERSAL** без потери контекста, прогресса, ограничений и ранее принятых решений.  
> Дата подготовки: **2026-12-04 (Asia/Tashkent)** · Статус передачи: **PREPARED_NOT_CONFIRMED** (до подтверждения получения новым исполнителем).

---

## 1. Проект, цель и точный путь

- **Каноническое название:** `YTY UNIVERSAL`
- **Цель:** `ONE STANDARD — ANY AI — ANY PROJECT — ANY PLATFORM` — переносимый zero-dependency стандарт AI-разработки, маршрутизации задач, контроля надёжности и безопасной локальной установки в любые проекты и AI-клиенты. Поддерживает два режима: `Standalone` (автономно в локальном проекте) и `Orchestrated` (передача проверенного контракта внешнему `YTY Cloud Orchestrator`).
- **Рабочая директория:** `D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Universal`
- **Исходники кандидата:** `D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Universal\source`
- **Смежный разрешённый проект интеграции:** `D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Cloud-Orchestrator`
- **Экспорт отчётов и SKILL:** `C:\Users\YTY\Pictures\REPORT\YTY-Universal`
- **Git:** `NO_GIT_REPOSITORY` (в `YTY-Universal` нет `.git`; версионирование идёт через проверенные ZIP-checkpoint и SHA-256).

---

## 2. Канонические документы (точка входа при восстановлении)

Прочитай в указанном порядке перед началом работы:
1. `D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Universal\AGENTS.md` — правила работы, очерёдность исполнителей, AUTO NEXT.
2. `D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Universal\SKILL.md` — проектный SKILL (отличается от библиотечного `source/prompts/SKILL.md`).
3. `D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Universal\YTY_UNIVERSAL_REAL_STATE_AND_CONSOLIDATED_DOCS_20261125.md` — канонический `CURRENT / HANDOFF` (актуальные checkpoint сверху).
4. `D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Universal\LATEST_REPORT.md` — последний сводный отчёт.
5. `D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Universal\source\WINDOWS_ACCEPTANCE.md`, `source\CHANGELOG.md`, `source\README.md` — приёмка, история изменений и инструкции установщика.

---

## 3. Архитектура и технологический стек

- **Стек ядра `YTY-Universal`:** Python `3.14.10` (Windows) / `3.12` (Linux), **только stdlib** (0 внешних runtime-зависимостей), PowerShell / CMD, JSON Schema Draft `2020-12`.
- **Компоненты ядра (`source/`):**
  - **Universal Core (`source/prompts/`):** 93 файла (`61` нумерованный промпт, `10` модулей `MASTER_*.md`, `66` команд, `92` SHA-256 в `CHECKSUMS.md`, валидатор `check_catalog.py`).
  - **Capability Engine (`source/prompts/capability_engine.py`):** `--probe-local`, классификация профилей `LITE`/`STANDARD`/`FULL`, поддержка `quota=EXHAUSTED`.
  - **Universal Adapter Engine (`source/prompts/adapter_engine.py`):** 6 нативных адаптеров (`opencode`, `claude-code`, `codex`, `gemini-cli`, `cursor`, `github-copilot`, плюс `antigravity` в `.agent/skills`), очерёдность 11 исполнителей (`executors` + `--go-included`), `task --portable-text`, `--with-receipt`, `--verify-packet --catalog-pin`, `--resume-from`, обновление/миграция с закреплённым snapshot, аддитивные и выводимые пути, смена регистра файлов и каталогов, recovery после прерывания.
  - **Reliability Engine (`source/prompts/reliability_engine.py`):** 10/10 требований `RTM.json` (`REL-01`…`REL-10`), включая `REL-07` (symlink/junction/hardlink/ambiguous paths).
  - **Auto Installer (`source/install.py`, `source/INSTALL.cmd`):** план, установка, идемпотентность (`NO_CHANGES`), апгрейд с сохранением `AGENTS.md`, бэкапы, откат, блокировки.
- **Смежный `YTY-Cloud-Orchestrator`:**
  - `tools/universal_resolver.py` + `state/universal-v4.2.1-rel07-verified-manifest.json` (`113` записей, `UNIVERSAL_PACKAGE_VERIFIED`).
  - `tools/opencode_free_egress.py` + `tests/test_opencode_free_egress.py` — одноразовый host-pinned контроллер OpenCode Free (`opencode/big-pickle`, `https://opencode.ai/zen/v1/chat/completions`, порт `443`, только `POST`, `Extra Usage: OFF`, `autoSpendUsd: 0`, `projectWritesAllowed: false`, SQLite-резерв `offline_egress_budget.reserve()` + `SingleUsePinnedConnector` + Docker `--network none` worker).
  - Базовые fail-closed ворота `development_adapter.require_fixture_egress()` и прямой `http.client.HTTPSConnection` сохранены (`HARD_CAP_NOT_ENFORCEABLE`).

---

## 4. Текущий этап и последний подтверждённый checkpoint

- **Версия / статус:** `v4.2.1 GO_FIRST_PREVIEW / WINDOWS_FULL_PASS / LINUX_DOCKER_PASS / ORCHESTRATOR_PINNED / OPENCODE_GO_CONTRACT_PINNED` (локальный MVP готов, **не канонический выпуск**).
- **Последний проверенный ZIP:** `D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Universal\YTY_UNIVERSAL_v4.2.1_GO_FIRST_PREVIEW.zip`
  - Размер: `564 602` байт
  - SHA-256: `223693c77f62fe78968865936c7c4b636761b659113a07589b258d2a79c523b8`
  - Состав: `113` записей, CRC OK, `112` хешей `EVIDENCE_MANIFEST.json`, чистая распаковка с установкой `VERIFIED` → `NO_CHANGES`. Отличается от архивного `REL07_VERIFIED_PREVIEW.zip` только правкой строки 45 в `source/README.md` и её хешем в `source/EVIDENCE_MANIFEST.json`.
- **Подтверждённые проверки (повторять только при изменении кода/сборки):**
  - **Windows (Developer Mode `AllowDevelopmentWithoutDevLicense=1`):** `python -B run_checks.py --junit ../windows-rc-readme-fix-junit.xml` → **136/136 PASS, 0 ошибок, 0 пропусков, `exit 0`** (JUnit SHA-256 `e1cbeab277bd4b4ca91064d612a0f1467a83dbaddbddb202b0de768fc315ade1`). Ранее `windows-rel07-verified-junit.xml` — **136/136 PASS, 0 пропусков, `exit 0`**, `10/10 RTM PASS`.
  - **Офлайн Linux Docker (`python:3.12-slim`, `--network none`, tmpfs):** **135/136 PASS, 0 ошибок, `exit 0`** (3/3 symlink PASS, 1 Windows-only пропуск, 25.276 с).
  - **Cloud Orchestrator:** `universal_resolver.verify_universal_package()` для `RC_DOCS_FIX_PREVIEW.zip` + `state/universal-v4.2.1-rc-docs-fix-manifest.json` → `UNIVERSAL_PACKAGE_VERIFIED`; `opencode_free_egress.py --check-policy` → `POLICY_OK`, `authEnvPresent: false`; `Run-Fast-Checks.cmd` → **613/613 PASS, `exit 0`**; живой Control Center (`http://127.0.0.1:8787`) → `verifiedArtifacts: 7/7`, `notifications` workflow → `PASS` (`executionId: 393`).
  - **Client discovery:** Codex `0.172.0` (`14` Skills), OpenCode `2.4.3` (`13` команд + `yty-universal` + `yty-reviewer`), Antigravity (`14` Skills в `.agent/skills` + ручной `yty-status`) — `NATIVE_DISCOVERY_VERIFIED`.

---

## 5. Что осталось реализовать (по приоритетам)

1. **P0 — Живой пилот закрыт через OpenCode Go (`OPENCODE_GO_LIVE_PILOT_VERIFIED`, 2026-12-04/05):**
   - Free-роут непригоден для внешнего клиента: free-модели доступны только внутри OpenCode. Старый контракт `tools/opencode_free_egress.py` (`/zen/v1/chat/completions`, `opencode/big-pickle`) дал HTTP 400 по обоим попыткам.
   - Успешный вызов: `POST https://opencode.ai/inference/go/openai/v1/chat/completions`, модель `deepseek-v4.1-flash`, обязательные `User-Agent` и `x-opencode-session`, 1 попытка, 0 retry, HTTP 200, `usage.cost=0`, `billing_source=go`, 72 токена, ответ `PILOT`, повтор `GO_EGRESS_CAP_EXCEEDED` без сети, записей в проекты нет. Отчёт `reports/maintenance/opencode-go-live-pilot-report.json`. Всего живых POST за сессию — 4 (2 Free + 2 Go).
   - Сценарий оформлен постоянным контрактом (`OPENCODE_GO_CONTRACT_PINNED`): `tools/opencode_go_egress.py` + `tests/test_opencode_go_egress.py` (9/9 PASS, полная регрессия 608/608). CLI `--check-policy` → `GO_POLICY_OK`, `--probe-local` → `PINNED_GO_LOCAL_PROBE_VERIFIED`, `--run-live` только по явному флагу. По указанию владельца ключ не отзывать.
2. **P1 — Финальная полировка документации и сборка RC ZIP — ВЫПОЛНЕНО (2026-12-04, `RC_DOCS_FIX_PREVIEW`):**
   - В `source/README.md` (строка 45) заменена устаревшая фраза `"Case-only directory changes require manual review."` на описание поддержанной смены регистра каталогов (pinned snapshot + `--allow-retired-paths`, проверка всех компонентов пути, блокировка сторонних файлов до записи, удаление пустых каталогов, восстановление после прерывания).
   - Обновлён `EVIDENCE_MANIFEST.json`, пересобран ZIP `YTY_UNIVERSAL_v4.2.1_RC_DOCS_FIX_PREVIEW.zip`, прогон `check_catalog.py` (exit 0), Windows `run_checks.py` (**136/136 PASS, exit 0**), Linux Docker (**135/136 PASS, exit 0**), Orchestrator **599/599 PASS, exit 0**; добавлены pin `RC_DOCS_FIX_PACKAGE_NAME` и манифест `state/universal-v4.2.1-rc-docs-fix-manifest.json`.
3. **P2 — Внешние клиентские и апгрейд-проверки (при наличии условий):**
   - **Cursor discovery:** после интерактивного входа владельца в Cursor проверить 14 Skills в изолированном проекте и откатить их.
   - **Upgrade `v4.1 → v4.2.1`:** если владелец предоставит доверенный полный `YTY_AUTO_INSTALLER_v4.1_UNIVERSAL.zip`, прогнать реальное обновление в изолированной фикстуре.
   - **Неустановленные CLI:** `claude`, `gemini`, Copilot CLI отсутствуют в `PATH` (выполнять только если владелец их установит).
4. **P2/Release — Канонический выпуск:**
   - Независимая внешняя верификация доказательств (`EVIDENCE_CONSISTENT_NOT_INDEPENDENTLY_VERIFIED` → внешняя проверка).
   - Инициализация Git / публикация в GitHub — **только после отдельного явного разрешения владельца**.

---

## 6. Ключевые команды проверки и синхронизации

```powershell
# 1. Проверка каталога YTY-Universal (из корня проекта)
python -B source/prompts/check_catalog.py
python -B source/prompts/capability_engine.py --probe-local
python -B source/prompts/adapter_engine.py executors

# 2. Полная Windows-регрессия (из source/)
Push-Location source
python -B run_checks.py --junit ../windows-<checkpoint>-junit.xml
Pop-Location

# 3. Проверка OpenCode Free политики и локального Docker-контура (из YTY-Cloud-Orchestrator)
Push-Location D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Cloud-Orchestrator
python -B tools/opencode_free_egress.py --check-policy
python -B tools/opencode_free_egress.py --probe-local
.\Run-Fast-Checks.cmd
Pop-Location

# 4. Обязательная синхронизация и проверка экспорта отчёта и SKILL
python -B D:\SSD-HDD\QA\YTY_Project\tools\sync_report_skill.py --project YTY-Universal
python -B D:\SSD-HDD\QA\YTY_Project\tools\sync_report_skill.py --project YTY-Universal --check
```

---

## 7. Разрешённые действия, ограничения и безопасность

- **Бюджет:** дополнительные расходы строго **$0**, `Extra Usage: OFF`.
- **Очерёдность исполнителей:** `OpenCode Go → OpenCode (только внутренний канал) → Codex → Antigravity → Claude Code → ChatGPT → Gemini Chat → Groq → Gemini CLI → Cursor → GitHub Copilot → локальный AI`.
- **Неприкосновенно:**
  - Оригинальные промпты `01_MASTER_AUTOPILOT_ENGINEERING.md`, `02_FULL_CONTEXT_MIGRATION.md`, `03_MASTER_AI_DEVELOPER_TRANSFER.md` (проверяются по `LEGACY_SHA`).
  - Базовые fail-closed ворота `development_adapter.require_fixture_egress()` (`HARD_CAP_NOT_ENFORCEABLE`) и запрет прямого `http.client.HTTPSConnection` без одноразового host-pinned контроллера.
  - Пользовательские файлы, секреты, API-ключи (никогда не выводить значения ключей в логи, квитанции, отчёты и чат).
- **Отдельное явное разрешение владельца требуется для:** `git push`, `merge`, публикации/релиза, production-deploy, необратимых удалений, изменений серверов, VPN, глобальных настроек ОС и других неразрешённых проектов.
- **Правило синхронизации документации:** после каждого этапа, изменения, блокера и перед handoff обновлять `CURRENT`, `SKILL.md`, `LATEST_REPORT.md` и публиковать через `sync_report_skill.py --project YTY-Universal` + `--check` (предварительно проверив `C:\Users\YTY\Pictures\REPORT\YTY-Universal` на reparse points и посторонние файлы).

---

## 8. Режим AUTOPILOT для нового исполнителя

Работай непрерывно по циклу:
**RESTORE → SELECT → PLAN → IMPLEMENT → TEST → FIX → VERIFY → SAVE → DONE → NEXT**

Правила:
- Продолжай разработку строго с последнего подтверждённого checkpoint (`YTY_UNIVERSAL_v4.2.1_GO_FIRST_PREVIEW.zip`), **не начинай проект заново**.
- Не меняй согласованную архитектуру без основания и согласования; не удаляй ранее утверждённые функции.
- Самостоятельно принимай технические решения в пределах разрешённого scope: пиши код, исправляй ошибки, запускай необходимые тесты и сборки, **не спрашивая подтверждения на каждый промежуточный шаг**.
- После фиксации результата автоматически переходи к следующей утверждённой задаче.
- При частичном внешнем блокере зафиксируй точную причину и продолжи независимую задачу. При неизвестном исходе внешней операции сначала проверь фактический результат, не повторяй операцию автоматически.
- Ставь работающий проверенный результат выше бесконечных аудитов; не повторяй уже пройденные проверки без изменения сборки.
- Не расширяй полномочия и не обходи проверки безопасности.

---

## 9. Конкретная первая задача для нового исполнителя

1. Восстанови контекст (прочитай `AGENTS.md`, `SKILL.md`, `LATEST_REPORT.md` и верхний checkpoint в `YTY_UNIVERSAL_REAL_STATE_AND_CONSOLIDATED_DOCS_20261125.md`).
2. Проверь готовность ключа для живого 1-запросного пилота OpenCode Free (не выводя сам ключ):
   ```powershell
   python -B D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-Cloud-Orchestrator\tools\opencode_free_egress.py --check-policy
   ```
   - **Если `authEnvPresent: true`** (и ключ не является заглушкой `<ваш_ключ_OpenCode>`): подготовь и зарегистрируй 1 безопасную пилотную карточку `READY` в изолированной фикстуре (`notes/pilot.txt`), выполни ровно 1 ограниченный запрос к `opencode/big-pickle` через `opencode_free_egress.py`, сверь квитанцию (`$0`, `containerRemoved=true`, повтор `MODEL_RESERVATION_DENIED`), сохрани отчёт и переходи к задаче P1 (правка строки 45 в `source/README.md` + финальный RC ZIP).
   - **Если `authEnvPresent: false`** (или в переменной осталась заглушка): сразу переходи к независимой задаче **P1** (обновление строки 45 в `source/README.md`, пересборка RC ZIP, проверка Windows `136/136` + Linux Docker `135/136` + Orchestrator pin `598/598`, синхронизация документации), а по живому пилоту кратко сообщи владельцу, что требуется реальное значение `OPENCODE_FREE_API_KEY`.

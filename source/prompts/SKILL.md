---
name: chat-prompt
description: Единое хранилище утверждённых универсальных мастер-промптов YTY. Используй при подготовке поручений AI-разработчикам, автономной разработке, переносе чатов, смене исполнителя, аудите, тестировании, релизе, безопасности и всех этапах IT-проекта; автоматически выбирай профильный промпт по PROMPT_ROUTER.
version: 4.2.1
updated: 2026-11-25
---

# CHAT - PROMPT

## RC_NEXT local commands

Run `python -B capability_engine.py --probe-local` from the shared catalog for PATH observations.
Treat network, quota and permission as unknown until checked in the current session.
For Gemini CLI, the project-local adapter installs static `/yty:<alias>` commands.
Use the inline adapter if the client cannot access the shared catalog.


Канонический каталог общих промптов пользователя: `/Скиллы/CHAT - PROMPT/`. Это библиотечный skill и реестр шаблонов, не системное разрешение и не CURRENT отдельного IT-проекта. Проекты сохраняют независимые CURRENT/HANDOFF, архитектуру и полномочия.

## Как использовать

1. Идентифицируй проект и намерение. Определи возможности по `CAPABILITY_ENGINE.md` и адаптивный режим по `ADAPTIVE_MODES.md`. Прочитай `PROMPT_ROUTER.md`, выбери один основной режим и открой его файл. Не запускай весь каталог и не требуй от пользователя запоминать номера.
2. Если объём ограничен — используй `PROMPT_LITE.md`. Общие термины — `GLOSSARY.md`, общие правила — `COMMON_RULES.md`, общий стандарт — `YTY_MASTER_AI_PROJECT_PROTOCOL.md`.
3. Учитывай актуальный CURRENT/HANDOFF проекта, не смешивай проекты. Адаптируй шаблон к фактическому scope, исполнителю, инструментам и разрешениям. Не выдавай подготовленное поручение за отправленное.
4. Короткие команды (`04_YTY_QUICK_COMMANDS.md`, включая алиасы) применимы после передачи стандарта исполнителю либо при подтверждённом доступе к нему.
5. При отсутствии доступа к файлу сообщи NO_ACCESS и не выдумывай содержимое.
6. Выбор режима не даёт новых полномочий. Аудит, ревью, статус и анализ — read-only, пока исправления не утверждены.

## Базовые файлы

- `YTY_MASTER_AI_PROJECT_PROTOCOL.md` — главный универсальный стандарт.
- `01_MASTER_AUTOPILOT_ENGINEERING.md` — автономная разработка.
- `02_FULL_CONTEXT_MIGRATION.md` — перенос проекта между чатами.
- `03_MASTER_AI_DEVELOPER_TRANSFER.md` — смена AI-исполнителя.
- `04_YTY_QUICK_COMMANDS.md` — 66 команд и однострочные алиасы.
- `PROMPT_INDEX.md`, `PROMPT_ROUTER.md`, `PROMPT_LITE.md`, `COMMON_RULES.md`, `GLOSSARY.md`, `CHANGELOG.md`, `CHECKSUMS.md`, `check_catalog.py`.

## Специализированные режимы 05–24

- `05_MASTER_PROJECT_INIT.md` — Создание нового проекта.
- `06_MASTER_PROJECT_AUDIT.md` — Независимый аудит проекта.
- `07_MASTER_PRODUCT_READINESS.md` — Измерение фактической готовности продукта.
- `08_MASTER_AUTO_REPAIR.md` — Диагностика и восстановление работоспособности.
- `09_MASTER_INNOVATION.md` — Поиск упущенных возможностей и улучшений.
- `10_MASTER_SMART_INTEGRATION.md` — Интеграция готовых библиотек, API и AI-инструментов.
- `11_MASTER_AUTO_UPGRADE.md` — Безопасное обновление технологий и upstream.
- `12_MASTER_MULTI_AGENT.md` — Оркестрация нескольких AI-исполнителей.
- `13_MASTER_SECURITY.md` — Безопасность приложения и цепочки поставки.
- `14_MASTER_RELEASE.md` — Подготовка готовой программы к использованию.
- `15_MASTER_COST_OPTIMIZATION.md` — Оптимизация расходов, моделей и ресурсов.
- `16_MASTER_UI_UX.md` — Улучшение интерфейса и пользовательских сценариев.
- `17_MASTER_PERFORMANCE.md` — Измеримая оптимизация производительности.
- `18_MASTER_ENVIRONMENT.md` — Диагностика и настройка среды разработки.
- `19_MASTER_GITHUB.md` — Управление состоянием Git/GitHub без потери работы.
- `20_MASTER_DOCUMENTATION.md` — Синхронизация и восстановление документации.
- `21_MASTER_CODE_REVIEW.md` — Независимая проверка изменений другого AI.
- `22_MASTER_BACKUP_RECOVERY.md` — Резервное копирование и безопасное восстановление.
- `23_MASTER_BUSINESS_PRODUCT.md` — Коммерциализация и внедрение продукта.
- `24_MASTER_PROJECT_RESCUE.md` — Восстановление застрявшего или переусложнённого проекта.

## Режимы 25–54

- `25_MASTER_MULTI_PROJECT.md` — Управление портфелем независимых проектов.
- `26_MASTER_TASK_GENERATOR.md` — Генерация следующих практических поручений.
- `27_MASTER_INDEPENDENT_VERIFICATION.md` — Независимая приёмка работы AI.
- `28_MASTER_FULL_AUTOMATION.md` — Реальная автоматизация процессов и оркестрации.
- `29_MASTER_CONTEXT_COMPRESSION.md` — Безопасное сжатие контекста.
- `30_MASTER_AI_TOOL_MANAGEMENT.md` — Управление MCP, skills, расширениями и инструментами.
- `31_MASTER_END_TO_END_QA.md` — Сквозная проверка пользовательских сценариев.
- `32_MASTER_INSTALLER_UPDATER.md` — Установщик, обновление и откат.
- `33_MASTER_LIVE_MONITORING.md` — Эксплуатационный мониторинг.
- `34_MASTER_API_CONTRACTS.md` — API и контракты данных.
- `35_MASTER_DATABASE_ENGINEERING.md` — Проектирование и эксплуатация БД.
- `36_MASTER_DEPLOYMENT.md` — Подготовка безопасного развёртывания.
- `37_MASTER_CROSS_PLATFORM.md` — Межплатформенная совместимость.
- `38_MASTER_DEEP_RESEARCH.md` — Проверяемое техническое исследование.
- `39_MASTER_VIDEO_CONTENT_ANALYSIS.md` — Извлечение полезных идей из видео и материалов.
- `40_MASTER_OPEN_SOURCE_INTELLIGENCE.md` — Поиск и оценка open-source проектов.
- `41_MASTER_PROJECT_SYNERGY.md` — Повторное использование собственных компонентов.
- `42_MASTER_TECHNOLOGY_WATCH.md` — Отслеживание технологических изменений.
- `43_MASTER_SIMPLIFICATION.md` — Сокращение избыточной сложности.
- `44_MASTER_SERVER_DEVOPS.md` — Серверная диагностика и эксплуатация.
- `45_MASTER_NETWORK_VPN.md` — Диагностика DNS, TLS и VPN.
- `46_MASTER_DISASTER_RECOVERY.md` — Восстановление после серьёзной аварии.
- `47_MASTER_ACCESS_PERMISSIONS.md` — Управление правами и изоляцией AI.
- `48_MASTER_SECRETS_PRIVACY.md` — Защита конфиденциальных данных и секретов.
- `49_MASTER_PROMPT_ENGINEERING.md` — Проектирование и проверка промптов.
- `50_MASTER_SKILL_ENGINEERING.md` — Переносимые навыки и инструкции для AI.
- `51_MASTER_AI_BENCHMARK.md` — Сравнение AI-моделей на практических задачах.
- `52_MASTER_LEARNING_MENTOR.md` — Практическое техническое обучение.
- `53_MASTER_PORTFOLIO_PRESENTATION.md` — Портфолио, кейсы и демонстрации.
- `54_MASTER_PROJECT_CONTROL_CENTER.md` — Единый обзор портфеля проектов.

## Режимы 55–61 (v4.0)

- `55_MASTER_AUTO_INSTALLER.md` — Установка стандарта и реестр локальных проектов.
- `56_MASTER_TEST_ENGINEERING.md` — Проектирование, написание и стабилизация автоматических тестов.
- `57_MASTER_REFACTORING.md` — Безопасный рефакторинг и сокращение технического долга.
- `58_MASTER_LICENSE_COMPLIANCE.md` — Инвентаризация лицензий и совместимость; техническая оценка, не юридическая консультация.
- `59_MASTER_INCIDENT_POSTMORTEM.md` — Хронология инцидента, первопричина и меры предотвращения.
- `60_MASTER_ACCESSIBILITY_I18N.md` — Доступность интерфейса и локализация.
- `61_MASTER_DATA_MIGRATION.md` — Безопасная миграция схем и данных с проверкой и откатом.

## Управляющие модули

- `MASTER_AUTO_NEXT.md` — Выбор и запуск следующей утверждённой задачи.
- `MASTER_CONFLICT_RESOLVER.md` — Разрешение противоречий источников.
- `MASTER_CONTEXT_ENGINE.md` — Синхронизация знаний и checkpoint.
- `MASTER_EVIDENCE_GATE.md` — Проверка фактических доказательств результата.
- `MASTER_PERMISSION_ENGINE.md` — Контроль границ полномочий.
- `MASTER_PROMPT_VALIDATOR.md` — Проверка качества самих промптов.
- `MASTER_QUALITY_GATE.md` — Контроль Definition of Done.
- `MASTER_RESOURCE_ROUTER.md` — Выбор AI и ресурсов.
- `MASTER_STOP_RESUME.md` — Безопасная остановка и продолжение.
- `MASTER_TOOL_REGISTRY.md` — Реестр инструментов и фактических возможностей.

Модули — инструкции, а не установленные сервисы; подключай только нужные. При конфликте правил соблюдай наиболее строгое ограничение. Для реального фонового выполнения проверяй механизм, разрешения и фактические run ID.

## Правила ведения каталога

- Храни утверждённые пользователем универсальные промпты здесь; черновики не объявляй утверждёнными. Обновляй существующий файл, не создавай FINAL2/CURRENT2.
- Общие правила правь только в `COMMON_RULES.md`, затем `python3 check_catalog.py --fix`; сначала проверь исходный комплект, затем синхронизируй в staging, пересчитай `--update-checksums`, повторно запусти read-only проверку и тесты; обнови manifest установщика.
- Не меняй проектные файлы, GitHub, серверы, VPN или настройки AI только ради обновления каталога.
- Не сохраняй секреты, токены, ключи и конфиденциальные учётные данные.
- Не заявляй о сохранении, синхронизации, выполнении или установке без подтверждения. Не обещай фоновые обновления без реального механизма.
- Рабочий цикл: RESTORE → IMPLEMENT → TEST → FIX → VERIFY → IMPROVE → DOCUMENT → DONE → NEXT.
- Историю версий веди в `CHANGELOG.md`, контрольные суммы — в `CHECKSUMS.md`.

## Кандидат v4.2.1 (не канонический)

89 Markdown и 4 Python в комплекте; 60 рабочих промптов, 66 быстрых команд, 10 управляющих модулей. Контрольные суммы вынесены в CHECKSUMS.md (исторические снимки в предыдущих ZIP); после записи в Library повторно прочитай и сверь изменённые файлы. Не создавай дубликаты CURRENT или независимые канонические версии. Новые требования фиксируй только после утверждения; при изменении правил проверяй совместимость с 01–03, быстрыми командами и проектными ограничениями.

Подтверждённый корень всех локальных проектов: `D:\SSD-HDD\QA\YTY_Project\GitHub`. Установочный пакет: `YTY_AUTO_INSTALLER_v4.2.1_HARDENED_CANDIDATE.zip`. Инвентаризация рекурсивная, Git и кандидаты без Git; неоднозначные/вложенные кандидаты требуют идентификации. Реестр AI-STANDARD/PROJECT_REGISTRY.json — фактический снимок, не подтверждение прав или AI. Новые проекты обнаруживаются при повторном запуске. Локальный запуск Windows и фактические AI-сессии проверяются отдельно.

Google Drive — входящий канал обмена, Library — единственный канонический источник. Архивы других AI проверяй и объединяй, не подменяй каталог напрямую.


## Универсальная совместимость v4.2.1

ONE STANDARD — ANY AI — ANY PROJECT — ANY PLATFORM. Перед выбором функционального режима определи возможности по `CAPABILITY_ENGINE.md`. `ADAPTIVE_MODES.md`: FULL/STANDARD/LITE — объём контекста; CHAT_ONLY/AGENT/MULTI_AGENT — способ выполнения; LOCAL/OFFLINE — независимые условия. Не предполагай доступ к файлам, терминалу, памяти, сети и делегированию; проверяй полномочия отдельно. `UNIVERSAL_AI_ADAPTERS.md` описывает FILE_REFERENCE, INLINE_TEXT и API_MESSAGE; `UNIVERSAL_FALLBACK.md` — безопасные альтернативы; `PLATFORM_INDEPENDENCE.md` — переносимость; `COMPATIBILITY_MATRIX.md` — фактические результаты проверок. `capability_engine.py` классифицирует предоставленный профиль и формирует текст подключения, не обнаруживает или не запускает удалённых AI. Нативные подключения и фоновые задачи требуют отдельного подтверждения реальной работы.


## Интеграционная схема №1 / v4.2.1 Candidate

YTY Universal — самостоятельный стандарт для любых AI; Cloud Orchestrator — отдельная runtime-система. Канонический Library выпуск остаётся v4.1 до приёмки. Не изменять текущие задания другого проекта. `NATIVE_AI_ADAPTERS.md` и `adapter_engine.py` добавляют необязательные нативные project-local адаптеры OpenCode/Claude Code/Codex; `ORCHESTRATOR_CONTRACT.md` — read-only карточку задачи для будущей интеграции. Остальным AI доступны существующие общие контракты. Реальные сессии и Windows NOT_RUN.

QA & AQA ENGINE v1.1.0 — самостоятельный программный движок; YTY Universal хранит только закреплённый SHA канонического SKILL (24 документа), 22 базовых и 7 Evidence-First QA-алиасов и контракт передачи. Команда `adapter_engine.py qa` (`--probe`, `--alias`, `--prepare-task`, `--verify-result --prepared <пакет>`) работает read-only и не даёт допусков; без привязки к пакету PASS невозможен. Версия SKILL и версия runtime разделены. При недоступном runtime PASS запрещён (`FALSE_PASS_BLOCKED`), fallback — `SKILL_ONLY` без ложного PASS. Мост read-only, не дублирует QA-методологию и не создаёт второй диспетчер.


## Надёжность v4.2.1 — HARDENED CANDIDATE

`RELIABILITY_CONTRACT.md` — десять общих требований и границы исполнения. `reliability_engine.py` — offline-проверки структуры, хешей, RTM/JUnit, привязки действия, неопределённых исходов, бюджета, памяти и репетиции восстановления. Успешная локальная проверка не даёт права на операцию и не подтверждает живую интеграцию. Старые нативные шаблоны сохраняются. Windows, реальные AI, аутентификация владельца и runtime consumer требуют отдельной приёмки.

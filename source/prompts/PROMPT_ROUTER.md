# PROMPT ROUTER v4.2.1

Это инструкция для AI по смысловой маршрутизации запросов, не выполняемый сервис, не автоматический планировщик и не способ получения новых полномочий. Применяй в ChatGPT/Work или передай вместе с комплектом внешнему агенту.

## Порядок

1. Определи проект, цель текущего запроса, фактический доступ и разрешения. Используй `CAPABILITY_ENGINE.md` и `ADAPTIVE_MODES.md`. Если проект уже указан, не переспрашивай. Если несколько проектов и выбор может привести к записи не туда, не изменяй файлы до идентификации.
2. Сопоставь намерение, а не только ключевые слова. Выбери один основной режим; дополнительные — лишь для необходимых зависимостей. Если пользователь назвал режим явно, учитывай его ограничения.
3. Прочитай соответствующие файлы из PROMPT_INDEX и общий протокол. Не требуй загрузки всех 93 файлаа, если достаточно нескольких. Если файла нет, сообщи NO_ACCESS и используй только подтверждённые правила.
4. Раздели READ_ONLY и EXECUTE. Статус, аудит, ревью, анализ стоимости и предложения по умолчанию не меняют проект; разрешённое продолжение разработки включает необходимые обратимые исправления. Просьба «проверь и исправь» разрешает изменения лишь внутри уже согласованного scope.
5. Выполни задачу по выбранному режиму. При ошибке подключи AUTO-REPAIR, при смене исполнителя EXECUTOR-TRANSFER, при потере контекста RECOVERY, при завершении RELEASE только в утверждённом объёме. Не запускай полный аудит автоматически.
6. Если задача блокируется, выполняй независимые разрешённые действия. В конце укажи выбранные режимы, доказанный результат, ограничения, существенные решения и NEXT.

## Карта намерений

| Намерение | Основной режим | Дополнительный при необходимости |
|---|---|---|
| Продолжай проект | `AUTOPILOT` | RECOVERY |
| Перенеси на новый чат | `CHAT-MIGRATION` | — |
| Теперь проект будет делать другой AI | `EXECUTOR-TRANSFER` | — |
| Покажи команды активации | `QUICK-COMMANDS` | — |
| Создай новый проект по моей идее | `PROJECT-INIT` | AUTOPILOT (только при разрешённой реализации) |
| Проверь проект и найди недоработки | `PROJECT-AUDIT` | AUTOPILOT (только при разрешённой реализации) |
| Сколько процентов реально готово? | `PRODUCT-READINESS` | AUTOPILOT (только при разрешённой реализации) |
| Найди и исправь почему программа не работает | `AUTO-REPAIR` | AUTOPILOT (только при разрешённой реализации) |
| Что мы забыли и как улучшить продукт? | `INNOVATE` | AUTOPILOT (только при разрешённой реализации) |
| Найди и интегрируй готовое решение | `SMART-INTEGRATION` | AUTOPILOT (только при разрешённой реализации) |
| Обнови зависимости и исходный upstream без потери наших изменений | `AUTO-UPGRADE` | AUTOPILOT (только при разрешённой реализации) |
| Распредели задачи между доступными AI | `MULTI-AGENT` | AUTOPILOT (только при разрешённой реализации) |
| Проверь безопасность и устрани разрешённые проблемы | `SECURITY` | AUTOPILOT (только при разрешённой реализации) |
| Сделай готовую программу и покажи путь запуска | `RELEASE` | AUTOPILOT (только при разрешённой реализации) |
| Снизь расходы на AI и инфраструктуру | `COST-OPTIMIZATION` | AUTOPILOT (только при разрешённой реализации) |
| Сделай интерфейс удобнее и доведи сценарии до конца | `UI-UX` | AUTOPILOT (только при разрешённой реализации) |
| Найди тормоза и оптимизируй производительность | `PERFORMANCE` | AUTOPILOT (только при разрешённой реализации) |
| Настрой рабочую среду и восстанови сборку | `ENVIRONMENT` | AUTOPILOT (только при разрешённой реализации) |
| Проверь GitHub, ветки, PR и CI | `GITHUB` | AUTOPILOT (только при разрешённой реализации) |
| Обнови документацию проекта и CURRENT | `DOCUMENTATION` | AUTOPILOT (только при разрешённой реализации) |
| Проверь код и результат другого исполнителя | `CODE-REVIEW` | AUTOPILOT (только при разрешённой реализации) |
| Сделай проверенную резервную копию или восстанови проект | `BACKUP-RECOVERY` | AUTOPILOT (только при разрешённой реализации) |
| Оцени как внедрять, продавать и сопровождать продукт | `BUSINESS-PRODUCT` | AUTOPILOT (только при разрешённой реализации) |
| Проект застрял, доведи его до рабочего результата | `PROJECT-RESCUE` | AUTOPILOT (только при разрешённой реализации) |
| Возобнови после сбоя/лимита | `RECOVERY` (мастер-протокол §12) | AUTO-REPAIR / AUTOPILOT |
| Прими проект от другого AI | `EXECUTOR-TRANSFER` (03) | RECOVERY → AUTOPILOT |
| Короткий текущий статус | `STATUS` (мастер-протокол §15 I) | PRODUCT-READINESS, если запрошен процент |

## Правила конфликтов и композиции

- «Проверь готовность и доделай» → PRODUCT-READINESS → AUTOPILOT → RELEASE, если релизная подготовка входит в scope.
- «Обнови upstream и наши доработки» → AUTO-UPGRADE → CODE-REVIEW → целевые тесты; push/merge не разрешены автоматически.
- «Перенеси чат» → CHAT-MIGRATION → DOCUMENTATION; не запускай разработку в старом чате только ради переноса.
- «Поменяй исполнителя» → EXECUTOR-TRANSFER → проверка принятия → AUTOPILOT; фактическая отправка зависит от подключения.
- «Проект не запускается» → AUTO-REPAIR; ENVIRONMENT при подтверждённой проблеме среды; PROJECT-RESCUE при системном блокере. Не повторяй одинаковые диагностики.
- «Что забыли?» → INNOVATE; SMART-INTEGRATION при необходимости; новые возможности вне scope — только предложения.
- «Аудит» или «ревью» не подразумевает разрешение менять код. Безопасность и ограничения проекта имеют приоритет над скоростью, бюджетом и автоматической маршрутизацией.
- При пересечении режимов выбирай более строгую границу полномочий; не смешивай проекты, не дублируй документацию.


## Дополнительные маршруты v2.0

| Намерение | Основной режим | Дополнительный при необходимости |
|---|---|---|
| Распредели работу по всем моим проектам | `MULTI-PROJECT` | PROJECT-CONTROL-CENTER |
| Подготовь следующее задание исполнителю | `TASK-GENERATOR` | AUTO_NEXT |
| Независимо проверь результат исполнителя | `INDEPENDENT-VERIFICATION` | EVIDENCE_GATE |
| Автоматизируй выполнение задач без моего участия | `FULL-AUTOMATION` | STOP_RESUME |
| Сожми контекст без потери важных данных | `CONTEXT-COMPRESSION` | CONTEXT_ENGINE |
| Настрой полезные инструменты для AI | `AI-TOOL-MANAGEMENT` | TOOL_REGISTRY |
| Проверь программу от запуска до результата | `END-TO-END-QA` | QUALITY_GATE |
| Сделай установку и обновление программы | `INSTALLER-UPDATER` | RELEASE |
| Следи за работоспособностью сервиса | `LIVE-MONITORING` | FULL-AUTOMATION |
| Разработай и проверь API | `API-CONTRACTS` | CODE-REVIEW |
| Исправь и оптимизируй базу данных | `DATABASE-ENGINEERING` | BACKUP-RECOVERY |
| Подготовь развёртывание приложения | `DEPLOYMENT` | QUALITY_GATE |
| Проверь работу на нужных платформах | `CROSS-PLATFORM` | END-TO-END-QA |
| Исследуй лучшие технологии для задачи | `DEEP-RESEARCH` | INNOVATE |
| Посмотри видео и найди полезное для проекта | `VIDEO-CONTENT-ANALYSIS` | DEEP-RESEARCH |
| Найди лучшие GitHub-проекты для интеграции | `OPEN-SOURCE-INTELLIGENCE` | SMART-INTEGRATION |
| Найди что можно взять из наших проектов | `PROJECT-SYNERGY` | SMART-INTEGRATION |
| Отслеживай новые модели и технологии | `TECHNOLOGY-WATCH` | DEEP-RESEARCH |
| Упрости проект и быстрее доведи до результата | `SIMPLIFICATION` | PROJECT-RESCUE |
| Проверь серверы и Docker | `SERVER-DEVOPS` | DEPLOYMENT |
| Найди причину сетевой проблемы | `NETWORK-VPN` | SERVER-DEVOPS |
| Восстанови проект после серьёзного сбоя | `DISASTER-RECOVERY` | BACKUP-RECOVERY |
| Проверь и настрой полномочия исполнителей | `ACCESS-PERMISSIONS` | PERMISSION_ENGINE |
| Проверь секреты и приватность проекта | `SECRETS-PRIVACY` | SECURITY |
| Создай или улучши универсальный промпт | `PROMPT-ENGINEERING` | PROMPT_VALIDATOR |
| Создай переносимый skill | `SKILL-ENGINEERING` | PROMPT_VALIDATOR |
| Сравни AI по качеству и стоимости | `AI-BENCHMARK` | RESOURCE_ROUTER |
| Научи меня технологии на практике | `LEARNING-MENTOR` | — |
| Подготовь портфолио моих проектов | `PORTFOLIO-PRESENTATION` | — |
| Покажи общую панель всех проектов | `PROJECT-CONTROL-CENTER` | MULTI-PROJECT |
| Подключи общий стандарт к Codex, Antigravity или OpenCode на ПК | `AUTO-INSTALLER` | AI-TOOL-MANAGEMENT + PERMISSION_ENGINE |

## Управляющая композиция

- Для каждого существенного действия: PERMISSION_ENGINE → выбранный профильный режим → EVIDENCE_GATE → QUALITY_GATE (по риску) → CONTEXT_ENGINE → AUTO_NEXT (только при разрешённом продолжении).
- При конфликте данных подключай CONFLICT_RESOLVER; при смене/лимите инструмента TOOL_REGISTRY → RESOURCE_ROUTER; при сбое STOP_RESUME; при изменении промптов PROMPT_VALIDATOR.
- Обзор всех проектов: PROJECT-CONTROL-CENTER (read-only); распределение работ: MULTI-PROJECT, при разрешении TASK-GENERATOR и AUTO_NEXT. Не переносить полномочия между проектами.
- Настройка реального фонового процесса: FULL-AUTOMATION; постоянный мониторинг LIVE-MONITORING/TECHNOLOGY-WATCH требует механизма и согласованного объёма, проверяй фактические run ID и результат.
- Независимая приёмка: INDEPENDENT-VERIFICATION; кодовое ревью остаётся CODE-REVIEW; при запросе E2E используй END-TO-END-QA.
- DEPLOYMENT/SERVER-DEVOPS/NETWORK-VPN по умолчанию диагностика и подготовка; изменения серверов, VPN, production — только с явным разрешением.
- Не исполняй все модули подряд; выбирай минимальный необходимый набор, запрещены циклические вызовы модулей без новой информации.
- Контрольный тест маршрута: «проверь все проекты» = обзор read-only; «передай следующую задачу» = TASK-GENERATOR с фактическим подтверждением отправки; «настрой VPN» = NETWORK-VPN + PERMISSION_ENGINE без изменений до согласия; «следи за сервисом» = LIVE-MONITORING с проверкой доступного механизма.

- AUTO-INSTALLER сначала выполняет read-only discovery и plan; установка общего каталога и изменение AGENTS.md выбранных проектов требуют согласованного scope. Проверяй фактическое чтение стандарта в каждой AI-сессии отдельно. Не меняй глобальные настройки или permissions.


## Уточнение v2.2 — все локальные проекты

Утверждённый пользователем каталог обнаружения: `D:\SSD-HDD\QA\YTY_Project\GitHub`. AUTO-INSTALLER поддерживает рекурсивный read-only инвентарь (`--inventory`), Git и кандидатов без Git, относительные ID проектов и локальный `AI-STANDARD/PROJECT_REGISTRY.json`. Количество проектов берётся из фактического инвентаря, не из старого списка. Вложенные и неоднозначные кандидаты требуют явной идентификации; `--all-projects` выбирает только самостоятельные обнаруженные корни без флага review_required, после проверки scope. Реестр не подтверждает назначенного AI, чтение инструкций, разрешения или готовность продукта; эти данные проверяются отдельно. Новые проекты обнаруживаются при следующем запуске, не в фоне. Архив кандидата `YTY_AUTO_INSTALLER_v4.2.1_HARDENED_CANDIDATE.zip`; режим №55 остаётся единственным.

## Дополнительные маршруты v4.0

| Намерение | Основной режим | Дополнительный при необходимости |
|---|---|---|
| Напиши и усиль тесты | `TEST-ENGINEERING` | END-TO-END-QA |
| Проведи рефакторинг без изменения поведения | `REFACTORING` | TEST-ENGINEERING |
| Проверь лицензии зависимостей | `LICENSE-COMPLIANCE` | SECURITY |
| Разбери инцидент и сделай постмортем | `INCIDENT-POSTMORTEM` | DOCUMENTATION |
| Проверь доступность и локализацию | `ACCESSIBILITY-I18N` | UI-UX |
| Перенеси данные безопасно | `DATA-MIGRATION` | BACKUP-RECOVERY |

## Что выбрать при пересечении режимов

| Группа | Правило выбора |
|---|---|
| Проверка результата | `PROJECT-AUDIT` — состояние проекта целиком; `PRODUCT-READINESS` — процент готовности; `CODE-REVIEW` — изменения кода; `INDEPENDENT-VERIFICATION` — приёмка заявленного результата; `END-TO-END-QA` — пользовательские сценарии; `TEST-ENGINEERING` — написание тестов |
| Починка и восстановление | `AUTO-REPAIR` — программа не работает; `PROJECT-RESCUE` — проект застрял системно; `BACKUP-RECOVERY` — копии и штатное восстановление; `DISASTER-RECOVERY` — серьёзная авария; `INCIDENT-POSTMORTEM` — разбор после инцидента |
| Безопасность | `SECURITY` — уязвимости и цепочка поставки; `SECRETS-PRIVACY` — секреты и данные; `ACCESS-PERMISSIONS` — права исполнителей; `LICENSE-COMPLIANCE` — лицензии |
| Серверы и сеть | `DEPLOYMENT` — подготовка выкладки; `SERVER-DEVOPS` — состояние серверов; `NETWORK-VPN` — DNS, TLS, VPN; `LIVE-MONITORING` — постоянный контроль |
| Упрощение и улучшение | `REFACTORING` — структура кода без смены поведения; `SIMPLIFICATION` — сокращение функций и сложности продукта; `INNOVATE` — новые идеи; `PERFORMANCE` — скорость |
| Данные | `DATABASE-ENGINEERING` — схема и запросы; `DATA-MIGRATION` — перенос данных |
| Исследование | `DEEP-RESEARCH` — общий вопрос; `OPEN-SOURCE-INTELLIGENCE` — выбор проекта; `TECHNOLOGY-WATCH` — регулярное отслеживание; `VIDEO-CONTENT-ANALYSIS` — видео |

Если подходят два режима, выбирай тот, чей результат нужен пользователю, а второй подключай только как зависимость. При неоднозначности и риске записи не туда сначала уточни проект, а не режим.

## Полная карта режимов

- `AUTOPILOT` → `01_MASTER_AUTOPILOT_ENGINEERING.md`
- `CHAT-MIGRATION` → `02_FULL_CONTEXT_MIGRATION.md`
- `EXECUTOR-TRANSFER` → `03_MASTER_AI_DEVELOPER_TRANSFER.md`
- `QUICK-COMMANDS` → `04_YTY_QUICK_COMMANDS.md`
- `PROJECT-INIT` → `05_MASTER_PROJECT_INIT.md`
- `PROJECT-AUDIT` → `06_MASTER_PROJECT_AUDIT.md`
- `PRODUCT-READINESS` → `07_MASTER_PRODUCT_READINESS.md`
- `AUTO-REPAIR` → `08_MASTER_AUTO_REPAIR.md`
- `INNOVATE` → `09_MASTER_INNOVATION.md`
- `SMART-INTEGRATION` → `10_MASTER_SMART_INTEGRATION.md`
- `AUTO-UPGRADE` → `11_MASTER_AUTO_UPGRADE.md`
- `MULTI-AGENT` → `12_MASTER_MULTI_AGENT.md`
- `SECURITY` → `13_MASTER_SECURITY.md`
- `RELEASE` → `14_MASTER_RELEASE.md`
- `COST-OPTIMIZATION` → `15_MASTER_COST_OPTIMIZATION.md`
- `UI-UX` → `16_MASTER_UI_UX.md`
- `PERFORMANCE` → `17_MASTER_PERFORMANCE.md`
- `ENVIRONMENT` → `18_MASTER_ENVIRONMENT.md`
- `GITHUB` → `19_MASTER_GITHUB.md`
- `DOCUMENTATION` → `20_MASTER_DOCUMENTATION.md`
- `CODE-REVIEW` → `21_MASTER_CODE_REVIEW.md`
- `BACKUP-RECOVERY` → `22_MASTER_BACKUP_RECOVERY.md`
- `BUSINESS-PRODUCT` → `23_MASTER_BUSINESS_PRODUCT.md`
- `PROJECT-RESCUE` → `24_MASTER_PROJECT_RESCUE.md`
- `MULTI-PROJECT` → `25_MASTER_MULTI_PROJECT.md`
- `TASK-GENERATOR` → `26_MASTER_TASK_GENERATOR.md`
- `INDEPENDENT-VERIFICATION` → `27_MASTER_INDEPENDENT_VERIFICATION.md`
- `FULL-AUTOMATION` → `28_MASTER_FULL_AUTOMATION.md`
- `CONTEXT-COMPRESSION` → `29_MASTER_CONTEXT_COMPRESSION.md`
- `AI-TOOL-MANAGEMENT` → `30_MASTER_AI_TOOL_MANAGEMENT.md`
- `END-TO-END-QA` → `31_MASTER_END_TO_END_QA.md`
- `INSTALLER-UPDATER` → `32_MASTER_INSTALLER_UPDATER.md`
- `LIVE-MONITORING` → `33_MASTER_LIVE_MONITORING.md`
- `API-CONTRACTS` → `34_MASTER_API_CONTRACTS.md`
- `DATABASE-ENGINEERING` → `35_MASTER_DATABASE_ENGINEERING.md`
- `DEPLOYMENT` → `36_MASTER_DEPLOYMENT.md`
- `CROSS-PLATFORM` → `37_MASTER_CROSS_PLATFORM.md`
- `DEEP-RESEARCH` → `38_MASTER_DEEP_RESEARCH.md`
- `VIDEO-CONTENT-ANALYSIS` → `39_MASTER_VIDEO_CONTENT_ANALYSIS.md`
- `OPEN-SOURCE-INTELLIGENCE` → `40_MASTER_OPEN_SOURCE_INTELLIGENCE.md`
- `PROJECT-SYNERGY` → `41_MASTER_PROJECT_SYNERGY.md`
- `TECHNOLOGY-WATCH` → `42_MASTER_TECHNOLOGY_WATCH.md`
- `SIMPLIFICATION` → `43_MASTER_SIMPLIFICATION.md`
- `SERVER-DEVOPS` → `44_MASTER_SERVER_DEVOPS.md`
- `NETWORK-VPN` → `45_MASTER_NETWORK_VPN.md`
- `DISASTER-RECOVERY` → `46_MASTER_DISASTER_RECOVERY.md`
- `ACCESS-PERMISSIONS` → `47_MASTER_ACCESS_PERMISSIONS.md`
- `SECRETS-PRIVACY` → `48_MASTER_SECRETS_PRIVACY.md`
- `PROMPT-ENGINEERING` → `49_MASTER_PROMPT_ENGINEERING.md`
- `SKILL-ENGINEERING` → `50_MASTER_SKILL_ENGINEERING.md`
- `AI-BENCHMARK` → `51_MASTER_AI_BENCHMARK.md`
- `LEARNING-MENTOR` → `52_MASTER_LEARNING_MENTOR.md`
- `PORTFOLIO-PRESENTATION` → `53_MASTER_PORTFOLIO_PRESENTATION.md`
- `PROJECT-CONTROL-CENTER` → `54_MASTER_PROJECT_CONTROL_CENTER.md`
- `AUTO-INSTALLER` → `55_MASTER_AUTO_INSTALLER.md`
- `TEST-ENGINEERING` → `56_MASTER_TEST_ENGINEERING.md`
- `REFACTORING` → `57_MASTER_REFACTORING.md`
- `LICENSE-COMPLIANCE` → `58_MASTER_LICENSE_COMPLIANCE.md`
- `INCIDENT-POSTMORTEM` → `59_MASTER_INCIDENT_POSTMORTEM.md`
- `ACCESSIBILITY-I18N` → `60_MASTER_ACCESSIBILITY_I18N.md`
- `DATA-MIGRATION` → `61_MASTER_DATA_MIGRATION.md`

Короткие алиасы из справочника — текстовые команды, не зарегистрированные CLI-команды. При выборе /install и /installer-updater различай установку стандарта и установку продукта. Установщик по умолчанию только читает; scope для --apply проверяется отдельно.


## Универсальная совместимость v4.2.1

ONE STANDARD — ANY AI — ANY PROJECT — ANY PLATFORM. Перед выбором функционального режима определи возможности по `CAPABILITY_ENGINE.md`. `ADAPTIVE_MODES.md`: FULL/STANDARD/LITE — объём контекста; CHAT_ONLY/AGENT/MULTI_AGENT — способ выполнения; LOCAL/OFFLINE — независимые условия. Не предполагай доступ к файлам, терминалу, памяти, сети и делегированию; проверяй полномочия отдельно. `UNIVERSAL_AI_ADAPTERS.md` описывает FILE_REFERENCE, INLINE_TEXT и API_MESSAGE; `UNIVERSAL_FALLBACK.md` — безопасные альтернативы; `PLATFORM_INDEPENDENCE.md` — переносимость; `COMPATIBILITY_MATRIX.md` — фактические результаты проверок. `capability_engine.py` классифицирует предоставленный профиль и формирует текст подключения, не обнаруживает или не запускает удалённых AI. Нативные подключения и фоновые задачи требуют отдельного подтверждения реальной работы.


## Нативное подключение и контракт v4.2.1

`NATIVE_AI_ADAPTERS.md` — отдельный локальный PLAN/APPLY/VERIFY/ROLLBACK для OpenCode, Claude Code и Codex через `adapter_engine.py`. Не меняет глобальные настройки, не отправляет задачи и не даёт права на действия. `ORCHESTRATOR_CONTRACT.md` — переносимый read-only envelope для существующего Orchestrator. Другие AI используют общие способы подключения; реальный runtime и AI-сессии проверяются отдельно.


## Надёжность v4.2.1 — HARDENED CANDIDATE

`RELIABILITY_CONTRACT.md` — десять общих требований и границы исполнения. `reliability_engine.py` — offline-проверки структуры, хешей, RTM/JUnit, привязки действия, неопределённых исходов, бюджета, памяти и репетиции восстановления. Успешная локальная проверка не даёт права на операцию и не подтверждает живую интеграцию. Старые нативные шаблоны сохраняются. Windows, реальные AI, аутентификация владельца и runtime consumer требуют отдельной приёмки.

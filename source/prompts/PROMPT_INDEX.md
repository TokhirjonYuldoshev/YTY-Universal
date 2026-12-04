# PROMPT INDEX v4.2.1

Дата: 2026-11-25. Канонический каталог: `/Скиллы/CHAT - PROMPT/`. Главный SKILL — `SKILL.md`, общий протокол — `YTY_MASTER_AI_PROJECT_PROTOCOL.md`, маршрутизация — `PROMPT_ROUTER.md`, термины — `GLOSSARY.md`, общие правила — `COMMON_RULES.md`, облегчённый комплект — `PROMPT_LITE.md`, проверка — `check_catalog.py`. В каталоге 61 нумерованный файл (60 рабочих промптов и справочник команд), 10 модулей; 93 файла каталога (89 Markdown + 4 Python). Кандидат, не канонический выпуск.

<!-- COUNTS numbered=61 modules=10 total=93 commands=66 -->

| Файл | Режим | Назначение | Пример команды |
|---|---|---|---|
| `01_MASTER_AUTOPILOT_ENGINEERING.md` | `AUTOPILOT` | Автономная разработка | Продолжай проект |
| `02_FULL_CONTEXT_MIGRATION.md` | `CHAT-MIGRATION` | Перенос чата | Перенеси на новый чат |
| `03_MASTER_AI_DEVELOPER_TRANSFER.md` | `EXECUTOR-TRANSFER` | Смена AI-исполнителя | Теперь проект будет делать другой AI |
| `04_YTY_QUICK_COMMANDS.md` | `QUICK-COMMANDS` | Быстрые команды | Покажи команды активации |
| `05_MASTER_PROJECT_INIT.md` | `PROJECT-INIT` | Создание нового проекта | Создай новый проект по моей идее |
| `06_MASTER_PROJECT_AUDIT.md` | `PROJECT-AUDIT` | Независимый аудит проекта | Проверь проект и найди недоработки |
| `07_MASTER_PRODUCT_READINESS.md` | `PRODUCT-READINESS` | Измерение фактической готовности продукта | Сколько процентов реально готово? |
| `08_MASTER_AUTO_REPAIR.md` | `AUTO-REPAIR` | Диагностика и восстановление работоспособности | Найди и исправь почему программа не работает |
| `09_MASTER_INNOVATION.md` | `INNOVATE` | Поиск упущенных возможностей и улучшений | Что мы забыли и как улучшить продукт? |
| `10_MASTER_SMART_INTEGRATION.md` | `SMART-INTEGRATION` | Интеграция готовых библиотек, API и AI-инструментов | Найди и интегрируй готовое решение |
| `11_MASTER_AUTO_UPGRADE.md` | `AUTO-UPGRADE` | Безопасное обновление технологий и upstream | Обнови зависимости и исходный upstream без потери наших изменений |
| `12_MASTER_MULTI_AGENT.md` | `MULTI-AGENT` | Оркестрация нескольких AI-исполнителей | Распредели задачи между доступными AI |
| `13_MASTER_SECURITY.md` | `SECURITY` | Безопасность приложения и цепочки поставки | Проверь безопасность и устрани разрешённые проблемы |
| `14_MASTER_RELEASE.md` | `RELEASE` | Подготовка готовой программы к использованию | Сделай готовую программу и покажи путь запуска |
| `15_MASTER_COST_OPTIMIZATION.md` | `COST-OPTIMIZATION` | Оптимизация расходов, моделей и ресурсов | Снизь расходы на AI и инфраструктуру |
| `16_MASTER_UI_UX.md` | `UI-UX` | Улучшение интерфейса и пользовательских сценариев | Сделай интерфейс удобнее и доведи сценарии до конца |
| `17_MASTER_PERFORMANCE.md` | `PERFORMANCE` | Измеримая оптимизация производительности | Найди тормоза и оптимизируй производительность |
| `18_MASTER_ENVIRONMENT.md` | `ENVIRONMENT` | Диагностика и настройка среды разработки | Настрой рабочую среду и восстанови сборку |
| `19_MASTER_GITHUB.md` | `GITHUB` | Управление состоянием Git/GitHub без потери работы | Проверь GitHub, ветки, PR и CI |
| `20_MASTER_DOCUMENTATION.md` | `DOCUMENTATION` | Синхронизация и восстановление документации | Обнови документацию проекта и CURRENT |
| `21_MASTER_CODE_REVIEW.md` | `CODE-REVIEW` | Независимая проверка изменений другого AI | Проверь код и результат другого исполнителя |
| `22_MASTER_BACKUP_RECOVERY.md` | `BACKUP-RECOVERY` | Резервное копирование и безопасное восстановление | Сделай проверенную резервную копию или восстанови проект |
| `23_MASTER_BUSINESS_PRODUCT.md` | `BUSINESS-PRODUCT` | Коммерциализация и внедрение продукта | Оцени как внедрять, продавать и сопровождать продукт |
| `24_MASTER_PROJECT_RESCUE.md` | `PROJECT-RESCUE` | Восстановление застрявшего или переусложнённого проекта | Проект застрял, доведи его до рабочего результата |
| `25_MASTER_MULTI_PROJECT.md` | `MULTI-PROJECT` | Управление портфелем независимых проектов | Распредели работу по всем моим проектам |
| `26_MASTER_TASK_GENERATOR.md` | `TASK-GENERATOR` | Генерация следующих практических поручений | Подготовь следующее задание исполнителю |
| `27_MASTER_INDEPENDENT_VERIFICATION.md` | `INDEPENDENT-VERIFICATION` | Независимая приёмка работы AI | Независимо проверь результат исполнителя |
| `28_MASTER_FULL_AUTOMATION.md` | `FULL-AUTOMATION` | Реальная автоматизация процессов и оркестрации | Автоматизируй выполнение задач без моего участия |
| `29_MASTER_CONTEXT_COMPRESSION.md` | `CONTEXT-COMPRESSION` | Безопасное сжатие контекста | Сожми контекст без потери важных данных |
| `30_MASTER_AI_TOOL_MANAGEMENT.md` | `AI-TOOL-MANAGEMENT` | Управление MCP, skills, расширениями и инструментами | Настрой полезные инструменты для AI |
| `31_MASTER_END_TO_END_QA.md` | `END-TO-END-QA` | Сквозная проверка пользовательских сценариев | Проверь программу от запуска до результата |
| `32_MASTER_INSTALLER_UPDATER.md` | `INSTALLER-UPDATER` | Установщик, обновление и откат | Сделай установку и обновление программы |
| `33_MASTER_LIVE_MONITORING.md` | `LIVE-MONITORING` | Эксплуатационный мониторинг | Следи за работоспособностью сервиса |
| `34_MASTER_API_CONTRACTS.md` | `API-CONTRACTS` | API и контракты данных | Разработай и проверь API |
| `35_MASTER_DATABASE_ENGINEERING.md` | `DATABASE-ENGINEERING` | Проектирование и эксплуатация БД | Исправь и оптимизируй базу данных |
| `36_MASTER_DEPLOYMENT.md` | `DEPLOYMENT` | Подготовка безопасного развёртывания | Подготовь развёртывание приложения |
| `37_MASTER_CROSS_PLATFORM.md` | `CROSS-PLATFORM` | Межплатформенная совместимость | Проверь работу на нужных платформах |
| `38_MASTER_DEEP_RESEARCH.md` | `DEEP-RESEARCH` | Проверяемое техническое исследование | Исследуй лучшие технологии для задачи |
| `39_MASTER_VIDEO_CONTENT_ANALYSIS.md` | `VIDEO-CONTENT-ANALYSIS` | Извлечение полезных идей из видео и материалов | Посмотри видео и найди полезное для проекта |
| `40_MASTER_OPEN_SOURCE_INTELLIGENCE.md` | `OPEN-SOURCE-INTELLIGENCE` | Поиск и оценка open-source проектов | Найди лучшие GitHub-проекты для интеграции |
| `41_MASTER_PROJECT_SYNERGY.md` | `PROJECT-SYNERGY` | Повторное использование собственных компонентов | Найди что можно взять из наших проектов |
| `42_MASTER_TECHNOLOGY_WATCH.md` | `TECHNOLOGY-WATCH` | Отслеживание технологических изменений | Отслеживай новые модели и технологии |
| `43_MASTER_SIMPLIFICATION.md` | `SIMPLIFICATION` | Сокращение избыточной сложности | Упрости проект и быстрее доведи до результата |
| `44_MASTER_SERVER_DEVOPS.md` | `SERVER-DEVOPS` | Серверная диагностика и эксплуатация | Проверь серверы и Docker |
| `45_MASTER_NETWORK_VPN.md` | `NETWORK-VPN` | Диагностика DNS, TLS и VPN | Найди причину сетевой проблемы |
| `46_MASTER_DISASTER_RECOVERY.md` | `DISASTER-RECOVERY` | Восстановление после серьёзной аварии | Восстанови проект после серьёзного сбоя |
| `47_MASTER_ACCESS_PERMISSIONS.md` | `ACCESS-PERMISSIONS` | Управление правами и изоляцией AI | Проверь и настрой полномочия исполнителей |
| `48_MASTER_SECRETS_PRIVACY.md` | `SECRETS-PRIVACY` | Защита конфиденциальных данных и секретов | Проверь секреты и приватность проекта |
| `49_MASTER_PROMPT_ENGINEERING.md` | `PROMPT-ENGINEERING` | Проектирование и проверка промптов | Создай или улучши универсальный промпт |
| `50_MASTER_SKILL_ENGINEERING.md` | `SKILL-ENGINEERING` | Переносимые навыки и инструкции для AI | Создай переносимый skill |
| `51_MASTER_AI_BENCHMARK.md` | `AI-BENCHMARK` | Сравнение AI-моделей на практических задачах | Сравни AI по качеству и стоимости |
| `52_MASTER_LEARNING_MENTOR.md` | `LEARNING-MENTOR` | Практическое техническое обучение | Научи меня технологии на практике |
| `53_MASTER_PORTFOLIO_PRESENTATION.md` | `PORTFOLIO-PRESENTATION` | Портфолио, кейсы и демонстрации | Подготовь портфолио моих проектов |
| `54_MASTER_PROJECT_CONTROL_CENTER.md` | `PROJECT-CONTROL-CENTER` | Единый обзор портфеля проектов | Покажи общую панель всех проектов |
| `55_MASTER_AUTO_INSTALLER.md` | `AUTO-INSTALLER` | Подключение общего стандарта к локальным AI и проектам | Подключи наш стандарт к AI на ПК |
| `56_MASTER_TEST_ENGINEERING.md` | `TEST-ENGINEERING` | Проектирование, написание и стабилизация автоматических тестов | Напиши и усиль тесты |
| `57_MASTER_REFACTORING.md` | `REFACTORING` | Безопасный рефакторинг и сокращение технического долга | Проведи рефакторинг без изменения поведения |
| `58_MASTER_LICENSE_COMPLIANCE.md` | `LICENSE-COMPLIANCE` | Инвентаризация лицензий и совместимость; техническая оценка, не юридическая консультация | Проверь лицензии зависимостей |
| `59_MASTER_INCIDENT_POSTMORTEM.md` | `INCIDENT-POSTMORTEM` | Хронология инцидента, первопричина и меры предотвращения | Разбери инцидент и сделай постмортем |
| `60_MASTER_ACCESSIBILITY_I18N.md` | `ACCESSIBILITY-I18N` | Доступность интерфейса и локализация | Проверь доступность и локализацию |
| `61_MASTER_DATA_MIGRATION.md` | `DATA-MIGRATION` | Безопасная миграция схем и данных с проверкой и откатом | Перенеси данные безопасно |

## Правила

Читай соответствующий файл целиком при первом применении. Сочетай режимы через PROMPT_ROUTER; не считай выбор режима разрешением на дополнительные операции. Для переноса используй существующие 02/03, не заменяй их сокращённым описанием.


## Управляющие модули

| Файл | Модуль | Назначение |
|---|---|---|
| `MASTER_AUTO_NEXT.md` | `AUTO_NEXT` | Выбор и запуск следующей утверждённой задачи |
| `MASTER_EVIDENCE_GATE.md` | `EVIDENCE_GATE` | Проверка фактических доказательств результата |
| `MASTER_PERMISSION_ENGINE.md` | `PERMISSION_ENGINE` | Контроль границ полномочий |
| `MASTER_CONTEXT_ENGINE.md` | `CONTEXT_ENGINE` | Синхронизация знаний и checkpoint |
| `MASTER_CONFLICT_RESOLVER.md` | `CONFLICT_RESOLVER` | Разрешение противоречий источников |
| `MASTER_RESOURCE_ROUTER.md` | `RESOURCE_ROUTER` | Выбор AI и ресурсов |
| `MASTER_STOP_RESUME.md` | `STOP_RESUME` | Безопасная остановка и продолжение |
| `MASTER_QUALITY_GATE.md` | `QUALITY_GATE` | Контроль Definition of Done |
| `MASTER_PROMPT_VALIDATOR.md` | `PROMPT_VALIDATOR` | Проверка качества самих промптов |
| `MASTER_TOOL_REGISTRY.md` | `TOOL_REGISTRY` | Реестр инструментов и фактических возможностей |

Модули — общие инструкции, не самостоятельные фоновые службы. Режимы 25–54 не расширяют полномочия.

## Вспомогательные файлы

| Файл | Назначение |
|---|---|
| `COMMON_RULES.md` | Единый источник общих правил, вставляемых во все режимы и модули |
| `GLOSSARY.md` | Единый словарь статусов, приоритетов, обратимости и формат итога |
| `PROMPT_LITE.md` | Облегчённый самодостаточный комплект для чатов с ограничением объёма |
| `CHANGELOG.md` | История версий |
| `CHECKSUMS.md` | SHA-256 всех файлов текущей версии |
| `check_catalog.py` | Автопроверка каталога: счётчики, ссылки, версии, правила, статусы, суммы |

Архив кандидата (не установлен в Library как канонический выпуск): `YTY_AUTO_INSTALLER_v4.2.1_HARDENED_CANDIDATE.zip`. Версии v2.1/v2.2/v4.0 исторические. Архивы не входят в счёт установленного каталога.


## Универсальная совместимость v4.2.1

ONE STANDARD — ANY AI — ANY PROJECT — ANY PLATFORM. Перед выбором функционального режима определи возможности по `CAPABILITY_ENGINE.md`. `ADAPTIVE_MODES.md`: FULL/STANDARD/LITE — объём контекста; CHAT_ONLY/AGENT/MULTI_AGENT — способ выполнения; LOCAL/OFFLINE — независимые условия. Не предполагай доступ к файлам, терминалу, памяти, сети и делегированию; проверяй полномочия отдельно. `UNIVERSAL_AI_ADAPTERS.md` описывает FILE_REFERENCE, INLINE_TEXT и API_MESSAGE; `UNIVERSAL_FALLBACK.md` — безопасные альтернативы; `PLATFORM_INDEPENDENCE.md` — переносимость; `COMPATIBILITY_MATRIX.md` — фактические результаты проверок. `capability_engine.py` классифицирует предоставленный профиль и формирует текст подключения, не обнаруживает или не запускает удалённых AI. Нативные подключения и фоновые задачи требуют отдельного подтверждения реальной работы.


## Нативное подключение и контракт v4.2.1

`NATIVE_AI_ADAPTERS.md` — отдельный локальный PLAN/APPLY/VERIFY/ROLLBACK для OpenCode, Claude Code и Codex через `adapter_engine.py`. Не меняет глобальные настройки, не отправляет задачи и не даёт права на действия. `ORCHESTRATOR_CONTRACT.md` — переносимый read-only envelope для существующего Orchestrator. Другие AI используют общие способы подключения; реальный runtime и AI-сессии проверяются отдельно.


## Надёжность v4.2.1 — HARDENED CANDIDATE

`RELIABILITY_CONTRACT.md` — десять общих требований и границы исполнения. `reliability_engine.py` — offline-проверки структуры, хешей, RTM/JUnit, привязки действия, неопределённых исходов, бюджета, памяти и репетиции восстановления. Успешная локальная проверка не даёт права на операцию и не подтверждает живую интеграцию. Старые нативные шаблоны сохраняются. Windows, реальные AI, аутентификация владельца и runtime consumer требуют отдельной приёмки.

# COMPATIBILITY MATRIX v4.2.1

Реестр доказательств, не список обещанной поддержки. Обновлять после фактических тестов в указанных версиях и средах. Отдельно проверять передачу текста, чтение проектных инструкций, доступность инструментов, приёмку задачи и права. NOT_RUN/UNKNOWN нельзя превращать в VERIFIED на основании названия AI.

| Исполнитель / среда | Возможный способ | Нативная загрузка / E2E AI-сессия |
|---|---|---|
| ChatGPT / Work | INLINE_TEXT / доступные файлы | NOT_RUN |
| Codex | FILE_REFERENCE / INLINE_TEXT | NOT_RUN |
| Claude / Claude Code | FILE_REFERENCE / INLINE_TEXT | NOT_RUN |
| Gemini / Antigravity | FILE_REFERENCE / INLINE_TEXT | NOT_RUN |
| OpenCode | FILE_REFERENCE / INLINE_TEXT | NOT_RUN |
| Cursor / Copilot / Windsurf | FILE_REFERENCE / INLINE_TEXT | NOT_RUN |
| Grok / DeepSeek / Qwen / Kimi / Mistral | INLINE_TEXT / разрешённый API | NOT_RUN |
| OpenRouter | API_MESSAGE при доступном API | NOT_RUN |
| Ollama / LM Studio | INLINE_TEXT / локальный API при наличии | NOT_RUN |
| Собственный или будущий AI | Один из общих контрактов | UNKNOWN |

| Компонент | Среда | Результат |
|---|---|---|
| Стандарт v4.0, установщик и структурный валидатор | Изолированная Linux-среда | 39/39 исходных тестов PASS, повторно проверено перед обновлением |
| Установщик на реальном ПК пользователя | Windows | NOT_RUN |
| Нативная загрузка инструкций и полный автономный цикл | Все внешние AI | NOT_RUN |
| Постоянная автоматизация 24/7 | Оркестратор | NOT_RUN |

Формат новой записи: timestamp, executor, version, OS/runtime, adapter_id, project_id (без секретов), capability, test_case, expected, actual, evidence, status, limitations. Статусы по GLOSSARY. Результаты тестов текущего программного пакета — TEST_RESULTS.txt внутри ZIP; они не доказывают совместимость реальных AI-сессий. При изменении версии или среды старые доказательства сохраняй как исторические и при необходимости перепроверяй.


## Кандидат v4.2.1

OpenCode, Claude Code, Codex: формат native-файлов сверён по официальным документам, локальные программные тесты — TEST_RESULTS.txt; реальные приложения/сессии NOT_RUN. Остальные AI: общие текстовые и файловые адаптеры, native UNKNOWN. Windows и Cloud Orchestrator live integration NOT_RUN.


## Надёжность v4.2.1 — HARDENED CANDIDATE

`RELIABILITY_CONTRACT.md` — десять общих требований и границы исполнения. `reliability_engine.py` — offline-проверки структуры, хешей, RTM/JUnit, привязки действия, неопределённых исходов, бюджета, памяти и репетиции восстановления. Успешная локальная проверка не даёт права на операцию и не подтверждает живую интеграцию. Старые нативные шаблоны сохраняются. Windows, реальные AI, аутентификация владельца и runtime consumer требуют отдельной приёмки.

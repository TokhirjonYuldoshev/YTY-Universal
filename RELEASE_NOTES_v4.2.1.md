# YTY UNIVERSAL v4.2.1

Универсальный стандарт AI-разработки: единый каталог промптов и Skills, движок возможностей, адаптеры исполнителей, движок надёжности и автоустановщик. Работает автономно и как исполнитель в связке с YTY Cloud Orchestrator.

## Артефакт

- `YTY_UNIVERSAL_v4.2.1_QA_REVIEW_FIX_PREVIEW.zip`
- 577542 байт
- SHA-256: `0e5f8a287360a0689d171b94f4aaa41dbc76919a63ed8e9428420095c4dda3b1`
- 116 записей, CRC OK, `source/` побайтно совпадает с архивом.

## Главное в v4.2.1

- **QA Bridge с Evidence-First 1.1.0.** Канонический SKILL (24 документа) закреплён по `SHA256SUMS.txt`; 29 алиасов с каноническими intent-описаниями; runtime и SKILL версионируются раздельно.
- **Fail-closed приёмка.** Результат принимается только вместе с `prepared`-пакетом; runtime-статус берётся только из пакета; связка task/mode/skill/runtime проверяется; отказ даёт exit 2 (`FALSE_PASS_BLOCKED`). Ложный PASS при недоступном runtime невозможен.
- **Единая цепочка из 12 исполнителей** с OpenCode Go первым и task-aware fallback-планом.
- **Task/portable envelopes** с проверкой пинов, `PREPARED_NOT_SENT` по умолчанию и запретом побочных записей.

## Проверено

| Проверка | Результат |
|---|---|
| Каталог `check_catalog.py` | 93 файла, 61 номерной промпт, 10 модулей, 66 команд, 92 SHA-256, exit 0 |
| Windows `run_checks.py` | 158/158 PASS, exit 0 |
| Linux Docker `python:3.12-slim`, offline | 158 тестов, 7 skip, exit 0 |
| QA bridge | 16 unit + 2 e2e PASS |
| Orchestrator | 640/640 PASS, `UNIVERSAL_PACKAGE_VERIFIED` (116 записей) |
| QA ENGINE | 79/79 PASS |
| Скан дерева и истории Git на секреты | 0 совпадений |

## Быстрый старт

```powershell
Expand-Archive YTY_UNIVERSAL_v4.2.1_QA_REVIEW_FIX_PREVIEW.zip -DestinationPath .
cd source
python -B prompts/check_catalog.py
python -B run_checks.py
python -B prompts/adapter_engine.py executors
```

## Ограничения

- Независимый внешний аудит ещё не подтверждал доказательства: `EVIDENCE_CONSISTENT_NOT_INDEPENDENTLY_VERIFIED`.
- Cursor discovery требует интерактивного входа владельца.
- Upgrade `v4.1 → v4.2.1` требует доверенного полного архива `YTY_AUTO_INSTALLER_v4.1_UNIVERSAL.zip`.
- `claude` / `gemini` / Copilot CLI в текущем окружении отсутствуют.
- Живой внешний QA-target прогон выполняется отдельным шагом и не входит в этот архив.

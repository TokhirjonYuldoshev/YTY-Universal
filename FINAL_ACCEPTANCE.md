# YTY UNIVERSAL — итоговая приёмка и публичный выпуск

Дата: 2026-12-06 (Asia/Tashkent) · Статус: `PUBLIC_RELEASE_v4.2.1`

Проект опубликован в репозитории `https://github.com/TokhirjonYuldoshev/YTY-Universal` (ветка `main`). Публичный тег — `v4.2.1`, релиз содержит проверенный ZIP-артефакт и эти приёмочные материалы.

## 1. Закреплённый артефакт

- `YTY_UNIVERSAL_v4.2.1_QA_REVIEW_FIX_PREVIEW.zip`
- Размер: 577542 байт
- SHA-256: `0e5f8a287360a0689d171b94f4aaa41dbc76919a63ed8e9428420095c4dda3b1`
- 116 записей ZIP, CRC OK, `source/` побайтно совпадает с ZIP (0 расхождений).
- `source/EVIDENCE_MANIFEST.json` — хеши всех включённых файлов; `source/prompts/CHECKSUMS.md` — пины каталога.
- Архивные контрольные точки (остаются в репозитории): `QA_BRIDGE_PREVIEW` (571107), `AUTO_FALLBACK_PREVIEW` (565462), `GO_FIRST_PREVIEW` (564602), `GROQ_PRIORITY_PREVIEW` (564355), `RC_DOCS_FIX_PREVIEW` (563470).

## 2. Подтверждённые проверки

| Проверка | Результат |
|---|---|
| `python -B source/prompts/check_catalog.py` | 93 файла, 61 номерной промпт, 10 модулей, 66 команд, 92 SHA-256, exit 0 |
| Windows `run_checks.py` (JUnit `windows-qa-intents-junit.xml`) | **158/158 PASS**, 0 ошибок, 0 пропусков, exit 0 |
| Linux Docker `python:3.12-slim`, `--network none`, tmpfs, из ZIP | **158 тестов, 7 skip, exit 0** |
| QA bridge unit-тесты | **16/16 PASS** |
| QA bridge end-to-end (`prepare → run → verify`) | **2/2 PASS** |
| Orchestrator `Run-Fast-Checks.cmd` | **640/640 PASS**, 4 группы, exit 0 |
| Orchestrator `universal_resolver` pin | `UNIVERSAL_PACKAGE_VERIFIED`, 116 записей |
| QA ENGINE `.venv pytest -q` | **104 passed** (90 прежних + 14 live-target), ruff 0, exit 0 |
| QA ENGINE `run-target` живой прогон | **GO, 2/2 PASS** (`https://example.com`, run `b403aebdef0245bd94fc15e1fa16216b`) |
| QA ENGINE `validate-target` отчёта | `VALID b403aebdef0245bd94fc15e1fa16216b GO`, exit 0 |
| OpenCode Go `--probe-local` | `PINNED_GO_LOCAL_PROBE_VERIFIED`, офлайн, `$0` |
| `sync_report_skill.py --auto` / `--check` | exit 0, размеры и SHA-256 совпали |

## 3. QA Bridge (Evidence-First 1.1.0)

- Канонический SKILL v1.1.0 (24 документа) закреплён по `SHA256SUMS.txt`; SHA-256 набора `707a5c4b325347b420e8e5a8c8593d215fcb51e218099313dbf91287430b5e46`.
- 29 алиасов (22 базовых + 7 Evidence-First) с каноническими intent-описаниями из `QA_QUICK_COMMANDS.md`.
- Fail-closed: результат принимается только вместе с `prepared`-пакетом; runtime-статус берётся только из пакета; связка task/mode/skill/runtime проверяется; при отказе CLI возвращает exit 2 (`FALSE_PASS_BLOCKED`).
- Runtime и SKILL версионируются раздельно; неизвестный runtime никогда не даёт PASS.

## 4. Живой пилот

- Контракт: `YTY-Cloud-Orchestrator/tools/opencode_go_egress.py`, тесты `tests/test_opencode_go_egress.py` (9/9 PASS).
- Закреплено: `https://opencode.ai/inference/go/openai/v1/chat/completions`, модель `deepseek-v4.1-flash`, стабильный `x-opencode-session`.
- Живой вызов: HTTP 200, `usage.cost=0`, `billing_source=go`; повтор блокируется до сети (`GO_EGRESS_CAP_EXCEEDED`). Записей в проекты нет, patch не применялся.
- Free-роут для внешних клиентов неработоспособен (HTTP 400/403) и сохранён только как локальный fail-closed контракт.
- Ключ владельца не отзывался и не выводился в отчёты/логи.

## 5. Пакет для независимого аудита

- `AUDIT_PACKET.json` — `task --portable-text`, `PREPARED_NOT_SENT`, `execution_authorized=false`, 6 документов.
  SHA-256: `b3619674a9b70c73f67f007ade8cc30991f54d7aec591da6bd133465e18872a1`
- `AUDIT_PACKET_VERIFICATION.json` — `AUDIT_PACKET_VERIFIED`, `errors=[]`.
- Пакет не уполномочивает исполнение и не содержит секретов.

## 6. Чеклист независимой проверки (read-only)

1. Скачать ZIP из раздела Releases и сверить SHA-256 `0e5f8a28…95c4dda3b1`.
2. Проверить CRC всех 116 записей и отсутствие symlink/encrypted/ambiguous путей.
3. Пересчитать `sha256` каждого файла и сверить с `source/EVIDENCE_MANIFEST.json`.
4. Запустить `check_catalog.py` из распакованной копии; подтвердить 93/61/10/66/92 и exit 0.
5. Сверить `source/prompts/CHECKSUMS.md` с независимо полученным пином.
6. Повторить Windows-регрессию (158/158) и Linux Docker (158, 7 skip).
7. В Orchestrator сверить манифест (116 записей) и `UNIVERSAL_PACKAGE_VERIFIED`.
8. Проверить `opencode_go_egress.py`: константы, одноразовость запроса, отказ повтора, `$0`, отсутствие ключа в отчёте.
9. Проверить `AUDIT_PACKET.json` по `AUDIT_PACKET_VERIFICATION.json`.
10. Убедиться, что в артефактах нет секретов, токенов, ключей и приватных данных (полный скан дерева и истории Git: 0 совпадений).

## 7. Открытые пункты

- Независимый внешний аудитор ещё не подтверждал пункты 1–10: текущий статус доказательств — `EVIDENCE_CONSISTENT_NOT_INDEPENDENTLY_VERIFIED`.
- Живой QA-прогон утверждённого внешнего target выполнен самим QA ENGINE против `https://example.com` (GO, 2/2 PASS). Приёмка реального продукта владельца и consumer-проверка отчёта в Orchestrator/QA Hub — NOT_RUN, нужен отдельный дизайн и разрешение.
- Cursor discovery требует интерактивного входа владельца.
- Upgrade `v4.1 → v4.2.1` требует доверенного полного архива `YTY_AUTO_INSTALLER_v4.1_UNIVERSAL.zip`.
- `claude` / `gemini` / Copilot CLI отсутствуют в `PATH`; проверка возможна после установки владельцем.

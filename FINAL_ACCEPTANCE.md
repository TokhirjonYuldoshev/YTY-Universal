# YTY UNIVERSAL — итоговая локальная приёмка

Дата: 2026-12-05 (Asia/Tashkent) · Статус: `PRIVATE_GITHUB_PUBLISHED / CANONICAL_PUBLIC_RELEASE_PENDING`

Проект опубликован в приватном репозитории `https://github.com/TokhirjonYuldoshev/YTY-Universal` (ветка `main`, коммит `3fec898089622b9d2d9b0fb21d0dc70483b8b691`, 190 файлов). Канонический публичный release/tag **не создавался**.

## 1. Закреплённый артефакт

- `YTY_UNIVERSAL_v4.2.1_QA_REVIEW_FIX_PREVIEW.zip`
- Размер: 576312 байт
- SHA-256: `a78437921e66e7b3e89b3faf9e8d5ca9ad3554ad29b8cd4fa49b17b55318b664`
- Архивный: `YTY_UNIVERSAL_v4.2.1_QA_BRIDGE_PREVIEW.zip` (571107 байт, `501e4e27c9bce0a234c51d0ba13950470eaeee2d06e61a60775d33ff6af35e91`)
- Архивный: `YTY_UNIVERSAL_v4.2.1_AUTO_FALLBACK_PREVIEW.zip` (565462 байт, `f34153f134c1125a55dd4ac68c85f7f853965c3f9bd6197a30b38306ae65a156`)
- Архивный: `YTY_UNIVERSAL_v4.2.1_GO_FIRST_PREVIEW.zip` (564602 байт, `223693c77f62fe78968865936c7c4b636761b659113a07589b258d2a79c523b8`)
- Архивный: `YTY_UNIVERSAL_v4.2.1_GROQ_PRIORITY_PREVIEW.zip` (564355 байт, `2718bbec968e3d4758ee5d3957a9a937027304f86f6b0ddc502befeb407f3d69`)
- Архивный checkpoint: `YTY_UNIVERSAL_v4.2.1_RC_DOCS_FIX_PREVIEW.zip` (563470 байт, SHA-256 `2f87bcd15b806587abab9393945d519d3ed303770f2fbd565f4544454bc69039`)
- 113 записей, CRC OK, 112 хешей в `source/EVIDENCE_MANIFEST.json`, `source/` побайтно совпадает с ZIP.
- Отличается от архивного `RC_DOCS_FIX_PREVIEW` добавлением `groq` в очередь исполнителей (`adapter_engine.py`, `test_adapters.py`, документация, CHECKSUMS, manifest, evidence). От `REL07_VERIFIED_PREVIEW` — дополнительно правкой строки 45 README.

## 2. Подтверждённые проверки

| Проверка | Результат |
|---|---|
| `python -B source/prompts/adapter_engine.py executors` | 12 исполнителей, `groq` после `gemini-chat`, `execution_authorized=false` |
| `python -B source/prompts/check_catalog.py` | 93 файла, 61 номерной промпт, 10 модулей, 66 команд, 92 SHA-256, exit 0 |
| Windows `windows-groq-priority-verified-junit.xml` | **136/136 PASS**, exit 0 |
| Linux Docker (из `GROQ_PRIORITY_PREVIEW.zip`) | **135/136 PASS**, 3/3 symlink, exit 0 |
| Orchestrator `Run-Fast-Checks.cmd` | **613/613 PASS**, exit 0 |
| Windows `python -B run_checks.py --junit ../windows-rc-readme-fix-junit.xml` (из `source`) | **136/136 PASS**, 0 ошибок, 0 пропусков, exit 0; JUnit SHA-256 `e1cbeab277bd4b4ca91064d612a0f1467a83dbaddbddb202b0de768fc315ade1` |
| Linux Docker `python:3.12-slim`, `--network none`, tmpfs, из ZIP | `check_catalog.py` exit 0; **135/136 PASS**, 3/3 symlink PASS, 1 Windows-only пропуск, exit 0 |
| Чистая распаковка на Windows | `VERIFIED` → `NO_CHANGES`, exit 0 |
| Cloud Orchestrator `universal_resolver` | `UNIVERSAL_PACKAGE_VERIFIED`, 113 записей, manifest `state/universal-v4.2.1-rc-docs-fix-manifest.json` |
| Cloud Orchestrator `Run-Fast-Checks.cmd` | **608/608 PASS**, 4 группы, exit 0 |
| OpenCode Go `--probe-local` | `PINNED_GO_LOCAL_PROBE_VERIFIED`, офлайн, `$0` |
| Отчёты `sync_report_skill.py --auto` / `--check` | exit 0, размеры и SHA-256 совпали |

## 3. Живой пилот

- Контракт: `YTY-Cloud-Orchestrator/tools/opencode_go_egress.py`, тесты `tests/test_opencode_go_egress.py` (9/9 PASS).
- Закреплено: `https://opencode.ai/inference/go/openai/v1/chat/completions`, модель `deepseek-v4.1-flash`, `User-Agent: yty-universal-go-pilot/1.0`, стабильный `x-opencode-session`, boundary SHA `917730951ee6317440583218e014474c6d238b4700870f373e7b6060a730b619`.
- Живой вызов: HTTP 200, `usage.cost=0`, `billing_source=go`, 72 токена, повтор `GO_EGRESS_CAP_EXCEEDED` до сети. Записей в проекты нет, patch не применялся.
- Free-роут для внешних клиентов не работоспособен (HTTP 400/403; free-модели доступны только внутри OpenCode) — сохранён только как локальный fail-closed контракт.
- Ключ владельца не отзывался (явное указание) и не выводился в отчёты/логи.

## 4. Пакет для независимого аудита

- `AUDIT_PACKET.json` — `task --portable-text`, `PREPARED_NOT_SENT`, `execution_authorized=false`, 6 документов.
  SHA-256: `3981fb637fc77691ab46611142404ca5cf602dc8e21fb0b0eb4db5c2a3a61992`
- `AUDIT_PACKET_VERIFICATION.json` — `AUDIT_PACKET_VERIFIED`, `errors=[]`.
- Пакет не уполномочивает исполнение и не содержит секретов.

## 5. Чеклист независимой проверки (read-only)

1. Скачать ZIP из доверенного источника и сверить SHA-256 `223693…523b8`.
2. Проверить CRC всех записей, количество записей (113) и отсутствие symlink/encrypted/ambiguous путей.
3. Пересчитать `sha256` каждого файла и сверить с `source/EVIDENCE_MANIFEST.json` (112 записей).
4. Запустить `check_catalog.py` из распакованной копии; подтвердить 93/61/10/66/92 и exit 0.
5. Сверить `source/prompts/CHECKSUMS.md` с независимо полученным pin; запустить `task --verify-packet` с исходным запросом и `NO_SEND_VERIFIED`.
6. Повторить Windows-регрессию (136/136) и Linux Docker (135/136, 3/3 symlink).
7. В Orchestrator сверить manifest (113 записей) и `UNIVERSAL_PACKAGE_VERIFIED`.
8. Проверить `opencode_go_egress.py`: константы, одноразовость запроса, отказ повтора, отказ заглушки, `$0`, отсутствие ключа в отчёте; запустить `--check-policy` и `--probe-local`.
9. Проверить `AUDIT_PACKET.json` по `AUDIT_PACKET_VERIFICATION.json` (6 документов, `execution_authorized=false`, каждая `content_sha256` совпадает).
10. Убедиться, что в артефактах нет секретов, токенов, ключей и приватных данных.

## 6. Осталось до публичного выпуска

- Независимый внешний аудитор должен подтвердить пункты 1–10 (сейчас `EVIDENCE_CONSISTENT_NOT_INDEPENDENTLY_VERIFIED`).
- Cursor discovery: нужен интерактивный вход владельца в тестовый профиль; затем проверка 14 Skills и откат.
- Upgrade `v4.1 → v4.2.1`: нужен доверенный полный `YTY_AUTO_INSTALLER_v4.1_UNIVERSAL.zip`; по локальным путям отсутствует.
- `claude` / `gemini` / Copilot CLI отсутствуют в `PATH` — проверять только после установки владельцем.
- Инициализация Git и push в приватный репозиторий выполнены по явному разрешению владельца. Публичный release/tag и передача наружу — по отдельному решению.

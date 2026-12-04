# YTY AUTO INSTALLER 4.2.1 CANDIDATE — Windows

## RC_NEXT local preview

### Portable instructions

The inline and API-text fallbacks now follow the supplied context profile. LITE includes core rules, status and workflow. STANDARD keeps the previous complete portable brief, including its mode index. FULL includes the protocol and router as well. The file-reference adapter still points at the catalog. All formats are local outputs.

For a specific task and a client without access to the catalog, export a local task packet:

    python -B prompts/adapter_engine.py task --request request.json --portable-text

The output separates task data in envelope from catalog documents with per-document SHA-256 checksums. LITE includes core rules and the selected task instructions. STANDARD includes the complete portable brief and the selected instructions. FULL includes the protocol and routing documents in the envelope plus the selected instructions. The command bounds instruction bytes and does not send the packet.

### Executor priority

Run the local priority command to read the order or suggest the first eligible route:

    python -B prompts/adapter_engine.py executors
    python -B prompts/adapter_engine.py executors --ready antigravity --ready codex

The order is OpenCode Go, OpenCode (internal channel only; external egress is unavailable), Codex, Antigravity, Claude Code, ChatGPT, Gemini Chat, Groq, Gemini CLI, Cursor, GitHub Copilot and local AI. Groq uses the inline adapter; it is a candidate and does not grant access by itself. The executors output reports `externalEgressUnavailable: ["opencode"]`. Supply --ready only after checking the client's availability and applicable limits. OpenCode Go is a provider in OpenCode. Pass --go-included only after confirming that an existing subscription covers the task without extra usage charges. The priority command neither authenticates users nor dispatches execution.

### QA & AQA Engine bridge

YTY UNIVERSAL supplies rules and a connection contract; it does not contain a second QA engine or a copy of the canonical Library. The canonical QA SKILL v1.1.0 lives at `/Скиллы/CHAT - PROMPT/YTY-QA-AQA-ENGINE/` and has 24 documents. The bridge pins the SHA-256 of `SHA256SUMS.txt` (`707a5c4b325347b420e8e5a8c8593d215fcb51e218099313dbf91287430b5e46`) and verifies every document before use.

    python -B prompts/adapter_engine.py qa --probe
    python -B prompts/adapter_engine.py qa --alias "QA FALSE POSITIVE"
    python -B prompts/adapter_engine.py qa --prepare-task request.json
    python -B prompts/adapter_engine.py qa --verify-result result.json --prepared packet.json

The same operations remain available through `python -B qa_integration.py` for direct bridge use.

It routes 29 QA aliases (22 base plus 7 Evidence-First: QA EVIDENCE, QA STRICT, QA REPRODUCE, QA FALSE POSITIVE, QA VERIFY REPORT, QA CODE REVIEW, QA CONFIRMED ONLY) and always includes six Evidence-First gates. `skill_version` (1.1.0) and `runtime_version` (from `yty-qa --version`) are reported separately. Prepared tasks are `PREPARED_NOT_SENT` with `execution_authorized=false`, no network and no project writes. A missing or unverified runtime can never produce PASS: results are rejected as `FALSE_PASS_BLOCKED`, and the explicit fallback is `SKILL_ONLY` with `NO_FALSE_PASS`. See `QA_INTEGRATION_CONTRACT.md` for the consumer contracts.

### Antigravity project skills

Use --platform antigravity to install 14 project-local Skills in the supported legacy .agent/skills directory. This keeps their ownership separate from Codex in .agents/skills. Antigravity's current default is .agents/skills. The local installer and client discovery produce separate evidence.

### Additional project skill adapters

Use --platform cursor for .cursor/skills or --platform github-copilot for .github/skills. Each adapter installs 14 project-local SKILL.md files. They use the same ownership, rollback and native migration logic. Local lifecycle tests verify the generated files. Client discovery and live execution remain separate acceptance checks.

### Updating installed native templates

When a previous renderer generated different bytes, use its independently verified snapshot. Place snapshot.json alongside the original relative template paths. The manifest is a JSON object with schema set to 1, the platform name and a files map from generated path to SHA-256. Obtain and pin the manifest SHA-256 from the trusted release or checkpoint. The snapshot must be outside the project. Its manifest lists all known previous template paths. Removing old paths requires explicit opt-in and platform-owned paths.

    python -B prompts/adapter_engine.py --store <new-catalog> native --project <project> --platform codex --update-from <snapshot.json> --previous-snapshot-sha256 <sha256>

Run the same command with --recover-from in place of --update-from to recover an interrupted snapshot migration. Recovery uses the same snapshot, pin and --allow-retired-paths option when applicable. Catalog mode still validates old templates reconstructed by the current renderer.


Keep a trusted, verified copy of the previous catalog. From the new bundle, use the explicit update command with that catalog:

    python -B prompts/adapter_engine.py --store <new-catalog> native --project <project> --platform codex --update-from <previous-catalog>

If upgrading a catalog at the same path, retain the old trusted bundle before replacement. A backed-up catalog at another path generates different path references, so supply its original absolute path with --previous-reference. The command reconstructs old bytes using the current template renderer. Use the pinned snapshot form when the previous renderer produced different bytes. The update checks receipt ownership, previous hashes and current bytes under the project lock. New target paths are created exclusively and are added to the ownership receipt. An existing file at a new path is treated as a conflict even if its bytes match. To retire paths, supply --allow-retired-paths with the pinned snapshot. The tool removes only obsolete paths in the supported platform namespace whose original bytes and ownership receipt agree. It preserves unowned paths. A filename-only case update within the same managed directory requires the pinned snapshot and --allow-retired-paths. It retires the verified old spelling before exclusively creating the new spelling. Interrupted updates can restore the old spelling. Case-only directory changes are supported with the pinned snapshot and --allow-retired-paths: exact spelling is checked across all relative path components, unowned files inside a case-changing directory block migration before any write, empty old directories are pruned, and interruption recovery restores the previous spelling. A rename to a different filename creates the new target before retiring the old one. Successful retry returns NO_CHANGES. ROLLBACK remains uninstall of owned adapter files. Failed update writes are reversed when verified. An interrupted transaction can leave .yty-native.lock/update-journal.json and backups for manual reconciliation.

Recover an interrupted update using the same target and previous catalogs:

    python -B prompts/adapter_engine.py --store <new-catalog> native --project <project> --platform codex --recover-from <previous-catalog>

Supply --previous-reference as on update if the previous catalog was relocated. The command acquires the owner's OS lock, reconstructs the expected transaction, verifies every backup and accepts only exact before/after bytes. It restores the original receipt and templates, removes files created by the transaction after checking their hashes and releases the project lock after verification. Recovering an earlier journal without an owner marker, reconciling interrupted journal cleanup, or handling unrelated changes requires manual review.

When the lock remains, stop writers before inspecting the project. Treat the journal as local evidence and compare its paths against the platform's generated template list plus its receipt. Verify each backup against before_sha256 and compare each current file to the recorded before/after hashes. Any other hash, missing backup or unexpected entry requires manual review. Keep the lock and journal until the transaction has been reconciled. A journal alone does not establish ownership or authorize an overwrite.


See CHANGELOG.md for the changes and WINDOWS_ACCEPTANCE.md for the evidence and remaining acceptance criteria.
The bundle and integration version remain 4.2.1. This preview is identified by its ZIP SHA-256.
Machine-readable producer contracts: ORCHESTRATOR_SCHEMA_V1.json. Runtime mode and hash checks remain in the producer.

The optional profile field quota accepts AVAILABLE, EXHAUSTED or UNKNOWN. EXHAUSTED recommends CHAT_ONLY and reports QUOTA_EXHAUSTED, even if tools or delegation were previously observed. Preserve the checkpoint, pause model calls and delegation, and wait for fresh quota evidence or approved reassignment. Consumers must support the extended mode before accepting profiles that use it.

To prepare a handoff instead of replaying a quota-exhausted request, pin a checkpoint by putting sha256:<digest> in both requests. Supply the next revision and a fresh AVAILABLE quota observation in the new profile:

    python -B prompts/adapter_engine.py task --request next.json --resume-from paused.json --checkpoint-file checkpoint.md --prior-outcome NO_SEND_VERIFIED --with-receipt

Resume checks the checkpoint bytes, the exact next revision and unchanged task, scope and budget references. Supply an independently reconciled prior outcome. If an attempt might still be running or its outcome is unknown, reconcile it first. Preparation does not authenticate the reporter, verify real quota, dispatch a model or authorize execution.



Run task --request <request.json> --with-receipt to return an object with envelope and receipt. Each component conforms to its respective schema definition. PREPARED_NOT_SENT describes local generation only. Delivery and runtime results are recorded by the consumer.

To check a prepared packet against independently obtained inputs, run:

    python -B prompts/adapter_engine.py task --request request.json --verify-packet packet.json --catalog-pin <trusted-checksums-sha256>

Use the same resume and checkpoint flags for a resumed packet and supply a reconciled prior outcome from the runtime. Obtain the request and the CHECKSUMS.md pin through a trusted channel separately from the packet. MATCHED_OFFLINE verifies deterministic contents. Runtime still owns authorization, the live queue, provider quotas and receipts.




Это локальный установщик стандарта, не установщик Codex/Antigravity/OpenCode и не оркестратор. Пакет содержит 89 Markdown-файлов и четыре Python-утилиты версии 4.2. Требуется уже установленный Python 3.10+; сторонние пакеты, интернет и права администратора не нужны. Изменения выполняются только при наличии действующих прав записи и явном `--apply`.

## Запуск

1. Распаковать весь архив в отдельный каталог. Не запускать файл изнутри ZIP. Открыть терминал в распакованном каталоге.
2. План без записей в рабочем корне:
   ```cmd
   INSTALL.cmd
   ```
   Корень по умолчанию: `D:\SSD-HDD\QA\YTY_Project`. Другой корень задаётся `--root "D:\Path"`. Корень проектов подтверждён: `D:\SSD-HDD\QA\YTY_Project\GitHub`. Рекурсивно обнаруживаются Git и кандидаты без Git. Идентификаторы из `discovered` — относительные пути `Group/Project`. Не сканируются деревья вне GitHub; пропускаются скрытые, архивные, секретные, зависимые и сборочные каталоги, ссылки и junction. CLI ищутся только в PATH, GUI могут быть не обнаружены.
3. План для конкретного проекта (замените имя фактическим именем из `discovered`):
   ```cmd
   INSTALL.cmd --project "YTYRON"
   ```
4. После проверки плана и разрешения на запись повторите с `--apply`:
   ```cmd
   INSTALL.cmd --project "YTYRON" --apply
   ```
   Если все допустимые обнаруженные корни явно согласованы, используйте `INSTALL.cmd --all-projects` для плана и `INSTALL.cmd --all-projects --apply` для установки. `INSTALL.cmd --apply` без выбора проектов устанавливает общий каталог и реестр без изменения AGENTS.md проектов.
5. Повторите соответствующий план или команду с `--apply`: при неизменном состоянии ожидается `NO_CHANGES` на apply. Проверьте результат JSON. При `BLOCKED` не отключайте защиту — устраните конкретную причину.

Можно запускать напрямую `py -3 install.py ...` или `python install.py ...`.

## Что меняется

- `AI-STANDARD/CHAT-PROMPT/`: 88 документов, check_catalog.py, capability_engine.py, adapter_engine.py и `.yty-install.json` с версиями/хешами.
- В выбранных проектах: только корневой `AGENTS.md` — добавление одного маркированного блока с абсолютным путём к стандарту. Существующие байты сохраняются (кроме добавляемых переносов и блока); UTF-8 BOM и CRLF поддерживаются. Изменённый/повреждённый блок не перезаписывается.
- `AI-STANDARD/installer-backups/<id>/`: локальный журнал и исходные версии изменяемых файлов, где они существовали. Не публиковать резервные копии: они содержат прежние локальные инструкции. Lock служит для защиты от второго экземпляра установщика, а не от параллельного редактирования другими агентами. Не запускать установку одновременно с работой над этими файлами.

Установщик проверяет SHA-256 пакета и установленного управляемого набора, отказывается от понижения версии, удаления старых управляемых файлов, неуправляемых коллизий, symlink/junction/reparse point, изменённых локальных файлов, `AGENTS.override.md`, неизвестных кодировок. Хеши не заменяют проверку происхождения архива. Не делает commit, push, merge; не меняет глобальные настройки, ACL, VPN, серверы, секреты, исходники и production. Перед применением в рабочем Git-репозитории назначенный агент должен отдельно проверить HEAD/status/активного исполнителя.

## Проверка внутри каждого AI

Открыть выбранный проект в новой AI-сессии. Передать:

> Прочитай AGENTS.md этого проекта. Найди локальное общее хранилище YTY, открой SKILL.md и PROMPT_ROUTER.md. Назови фактический путь, версию и режим для команды «продолжай проект». Укажи существующие ограничения. Только после подтверждения чтения продолжи текущую утверждённую задачу.

Официальная поддержка AGENTS.md: Codex — https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows ; Antigravity — https://antigravity.google/docs/learn/prompting ; OpenCode — https://opencode.ai/docs/instructions .

Версия инструмента, вложенные правила, рабочая папка и sandbox влияют на фактическую загрузку. Путь вне репозитория может быть недоступен; не ослабляйте sandbox, используйте согласованную передачу файлов. Установка не запускает AI, не проверяет авторизацию и не включает фоновую работу.

## Восстановление

При исключении установщик пытается вернуть только свои изменения, если их содержимое не изменилось параллельно. При аварийном завершении процесса остаются журнал PREPARED и lock. Не удалять lock автоматически; проверить, что процесс завершён, сверить journal, before/after SHA-256 и резервные копии; восстановление вручную по журналу выполняется в согласованных границах. Автоматического восстановления после отключения питания и отдельного rollback-командного режима нет. Пакет не удаляет важные данные и не подменяет полноценный backup.

## Проверка самого установщика

`python -m unittest -v test_install` — тесты работают только в временных тестовых каталогах. Локальное тестирование не означает установку на реальном ПК и проверку Windows/AI-сессий.


## Полный реестр v2.2

`INSTALL.cmd --inventory` показывает JSON-инвентарь без записи. Кандидаты обнаруживаются по .git, известным манифестам (.sln, package.json, pyproject.toml, pubspec.yaml и др.) или собственным AGENTS/SKILL. Вложенные и docs-only кандидаты получают `review_required: true`: могут быть модулями, а не отдельными проектами. `--all-projects` подключает только остальные; для остальных используйте точный ID через `--project "Group/Project"` после сверки. Поле `complete` означает завершение ограниченного обхода, а не отсутствие нестандартных проектов. Лимиты: 50 000 каталогов, глубина 64. Частичный обход блокирует --all-projects, существующий реестр сохраняется.

После --apply создаётся `AI-STANDARD/PROJECT_REGISTRY.json`. Это генерируемый снимок (не редактировать вручную): путь/ID, Git/не-Git, признаки, родитель, найденные пути документов, признак ручной проверки, ссылка на стандарт и UNKNOWN назначенного AI. AI-сессии проверяются отдельно. При следующем запуске новые проекты появляются в инвентаре; без выбранного проекта запись его AGENTS.md не производится. Резервные копии реестра входят в транзакцию. Действующий список разрешённых проектов и назначения AI хранить в проектной документации, а не генерируемом JSON.

Установщик не изменяет код, GitHub, серверы/VPN, не назначает исполнителей и не запускает агентов. Для фактической проверки в Windows запустить план, сверить список и Git-состояние, затем применить выбранный scope и отдельно проверить чтение стандарта каждым AI.

## Проверка каталога v4.2.1

`python prompts/check_catalog.py` — read-only. В установленном каталоге доступна та же программа. `--fix` и `--update-checksums` использовать только на staging перед сборкой нового проверенного пакета; ручная правка установленного каталога вызовет защиту local drift. Новый manifest строится после тестов. Сохранён формат блока AGENTS.md для обновления v2.2.

## Универсальные адаптеры (без сетевых вызовов)

Общий стандарт не привязан к AI. Установщик работает в Windows через INSTALL.cmd, Python CLI можно запускать с явным --root на других ОС. Нативные инструкции иных AI не меняются автоматически: доступны отдельные project-local адаптеры, описанные ниже. Подтверждённая доступность инструментов не означает права.

```sh
python prompts/capability_engine.py --profile profile.json
python prompts/capability_engine.py --profile profile.json --adapter inline
python prompts/capability_engine.py --adapter file --store /absolute/path/to/CHAT-PROMPT
```

Пример profile.json: `{ "schema": 1, "context": "LITE", "locality": "UNKNOWN", "network": "UNKNOWN", "capabilities": {} }`. Данные о доступности собирает исполнитель; утилита только классифицирует и печатает JSON или текст для передачи. Не отправляет запросы, не регистрирует команды, не выполняет действий в AI-сессии. Для текстового/API-подключения она выводит PROMPT_LITE, к которому нужно добавить необходимый профильный текст и CURRENT. Не передавай конфиденциальный контекст без разрешения.


## Новый native слой v4.2.1 Candidate

См. prompts/NATIVE_AI_ADAPTERS.md и prompts/ORCHESTRATOR_CONTRACT.md. Общий установщик не включает native-файлы автоматически. `python prompts/adapter_engine.py native --project /absolute/project --platform opencode` — план; отдельные --apply, --verify, --rollback. Доступны claude-code и codex. Остальные AI подключаются через существующие переносимые форматы. `python prompts/adapter_engine.py task --request request.json` формирует неотправленный envelope. Каноническая версия Library остаётся v4.1. Реальная установка на ПК и запуск AI не проверены.


## Hardened candidate

См. `prompts/RELIABILITY_CONTRACT.md`, `prompts/reliability_engine.py` и TEST_RESULTS.txt. Установка и rollback требуют изолированной рабочей области. При неизвестном исходе сохраните lock/journal и проведите reconciliation. Не выдавайте проверку JSON/хешей за полномочия.

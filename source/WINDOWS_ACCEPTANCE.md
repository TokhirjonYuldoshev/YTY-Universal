# Windows acceptance

Local preview, 2026-12-03. Windows 11 build 26300, Python 3.14.10.

## Commands and results

| Check | Command or entry point | Result |
|---|---|---|
| Catalog | `python -B prompts/check_catalog.py` | exit 0, 93 files, 92 SHA-256, 61 numbered entries including the command reference, 66 commands, 10 modules |
| Original archive baseline | `python -B run_checks.py --junit windows-baseline-clean-junit.xml` in an isolated extraction | exit 1, 107 tests, 102 passed, 2 failed, 3 skipped |
| Installer | `INSTALL.cmd --root <fixture> --project <fixture-project> --apply` | exit 0, VERIFIED, Cyrillic and spaces |
| Idempotence | `python -B install.py --root <fixture> --project <fixture-project> --apply` | exit 0, NO_CHANGES, correct JSON Unicode, preserved owner CRLF text |
| Filesystem | `install.guard`, `install.atomic`, `install.read` in an isolated fixture | junction refused, 363-character path write/read verified |
| Hardlink | `install.read` on an isolated hardlink | refused, owner bytes preserved |
| Abrupt interruption | subprocess exits immediately after first real atomic write | exit 73. PREPARED journal and locks retained, owner file stayed byte-identical, retry blocked with exit 1 |
| Upgrade | original v4.2.1 install followed by preview install in the same fixture | both exit 0, AGENTS.md byte-identical, journal and backup hashes matched, repeat NO_CHANGES |
| Producer schema | `jsonschema.Draft202012Validator` with dependency isolated from project | exit 0, 3 accepted samples, 3 rejected samples |

The first attempted baseline overlapped a catalog edit and produced two transient hash errors. The clean extraction above is the original archive baseline.

## Compatibility

| Client | Available path | Local evidence |
|---|---|---|
| Codex CLI 0.172.0 | project-local Skills | FILES_VERIFIED and NATIVE_DISCOVERY_VERIFIED for 14 Skills via app-server skills/list |
| OpenCode 2.4.3 | project-local Skill, reviewer and commands | FILES_VERIFIED and NATIVE_DISCOVERY_VERIFIED for 13 commands, yty-universal and yty-reviewer through the authenticated local API |
| Claude Code | project-local Skills | FILES_VERIFIED. CLI not on PATH |
| Gemini CLI | 13 static project-local /yty:<alias> commands | FILES_VERIFIED and TOML parsed. CLI not on PATH |
| Cursor 3.32.10 | project-local .cursor/skills | FILES_VERIFIED for 14 Skills. Client discovery pending |
| GitHub Copilot | project-local .github/skills | FILES_VERIFIED for 14 Skills. Launcher reports the CLI is missing |
| Antigravity, ChatGPT, local and other AI | file-reference or inline adapter | local text generation covered by regression. Client-native discovery and live execution pending |

All six native file flows were exercised on isolated projects for plan, apply, verify, idempotence and rollback. No live model session was used.

## Open acceptance criteria

- Windows REL-07 CLOSED (2026-12-03): with Windows Developer Mode enabled (`AllowDevelopmentWithoutDevLicense=1`), `python -B run_checks.py --junit ../windows-rel07-verified-junit.xml` passed **136/136 tests, 0 failures, 0 errors, 0 skips, exit 0** (all three symlink tests `test_symlink_refused`, `test_symlink`, `test_file_symlink` passed on Windows as well as offline Linux Docker).
- Extend Windows acceptance for ACL variants, reconciliation of a PREPARED journal after an interrupted apply, and an actual previous canonical v4.1 upgrade using a trusted full v4.1 bundle.
- Native updates and recovery support unchanged and additive paths. Retiring owned paths in the supported platform namespace requires a pinned previous snapshot and explicit opt-in. Older journals without an owner marker, interrupted cleanup, changed paths and incompatible renderers require manual reconciliation. Live discovery for remaining clients and live pilots require the appropriate clients and authorization.
- Request/envelope/receipt schema validation is producer-side. Consumer interoperability and result delivery remain pending. The receipt schema describes the local prepared state.
- The release is a local preview. External independent evidence verification and canonical promotion remain pending.

Gemini command specification: https://google-gemini.github.io/gemini-cli/docs/cli/custom-commands.html


## Native update recovery

- Three targeted unittest cases passed on Windows, exit 0. The suite covered active owner refusal, preservation of third-party changes, successful CLI recovery, update retry and rollback after ordinary write failure.
- A child terminated with exit 73 after its first atomic replacement. Corrupting a backup caused recovery to exit 1 without changing project bytes. Restoring the original backup allowed recovery to return RECOVERED with exit 0, restore the original project byte-for-byte and remove the transaction lock.

## Native migration preview

- Pinned legacy snapshot upgrade and recovery passed. Wrong manifest pin and modified snapshot bytes were rejected before any project change.
- Producer request, envelope and prepared receipt passed JSON Schema validation. Fake delivery and execution authorization were rejected.
- A project directory ACL denying file and directory creation blocked installation with exit 1. Owner bytes were preserved and no installation state was committed. The fixture ACL was restored.
- Full Windows regression recorded 118 tests, 115 passed, 0 failures or errors and 3 symlink skips. Runner exit 1 reflects the skip gate.


## Additive native template migration

- Targeted additive path/migration/recovery checks: 3 tests, exit 0. A Codex fixture verified exclusive creation, ownership recording, idempotence, interruption recovery and uninstall.
- A Gemini CLI fixture simulated a competing write of the exact expected bytes after preflight. Exclusive creation refused the occupied path, kept the competing file byte-for-byte and left the receipt unchanged.
- Removed and renamed template paths require a distinct migration. Unrecognized process interference is outside the cooperative project lock.


## Retired native paths

- Two targeted Windows tests passed, exit 0. The Codex fixture verified explicit opt-in, preservation of an edited owned file, preservation of a matching unowned file, interruption immediately after removal, byte-for-byte recovery and an idempotent retry.
- Three independently pinned paths outside the supported Codex namespace were refused. The project AGENTS.md remained unchanged. Case-only renames require manual review.
- The Windows Developer Mode registry flag was absent. The active token did not list SeCreateSymbolicLinkPrivilege.


## Client discovery and expanded project layouts

OpenCode CLI 2.4.3 loaded all 13 commands, the yty-universal Skill and yty-reviewer in a synthetic Git project. Read-only authenticated GET requests used the local command, skill and agent endpoints. The temporary loopback server was stopped, and project adapter files passed rollback. No model was invoked.

- OpenCode API: https://opencode.ai/docs/api
- Cursor project Skills: https://forum.cursor.com/t/cursor-fails-to-locate-the-skills-module-feature-in-ssh-mode/151268/4
- Copilot project Skills: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills

Cursor 3.32.10 opened the isolated fixture and required sign-in for AI features. Discovery remained unverified. The isolated editor was stopped and the fixture Skill files and ownership receipt were rolled back. The installed Copilot launcher reported that the actual CLI was missing. Cursor and Copilot project-local Skill formats were verified by filesystem tests; client discovery remains open.

Six synthetic capability profiles covered FULL, STANDARD and LITE in local chat-only mode, offline or network unknown. All 18 file, inline and API-text fallback outputs passed. No provider was called.

The quota-exhausted profile emitted CHAT_ONLY and QUOTA_EXHAUSTED while preserving tool observations. Draft 2020-12 validated the synthetic request, envelope and prepared receipt. Execution remained NOT_RUN.


## Quota handoff and checkpoint

Two targeted Windows tests passed. The CLI prepared the next revision using a SHA-256-pinned checkpoint and preserved task, project, mode, scope and budget references. It refused an unknown prior outcome, a repeated revision, a changed scope, unverified quota or modified checkpoint bytes. Draft 2020-12 independently validated the synthetic requests, envelope and local receipt. A UTF-8 checkpoint produced deterministic output and execution remained NOT_RUN. Runtime still supplies trusted reconciliation, permissions and actual provider quota.

## Antigravity and executor preference

The case-only migration tests use native directory entries across all relative path components to verify exact spelling for both owned filenames (`skill.md` → `SKILL.md`) and owned directories (`yty-Audit` → `yty-audit`). Unowned files inside a case-changing directory block migration before any write. Interruption after creation recovers the exact prior spelling on disk, and repeated updates return `NO_CHANGES`. Prompt quality and 60-mode × 3-depth (LITE/STANDARD/FULL) portable routing consistency are verified in `test_catalog.py`.

Antigravity FILES_VERIFIED for 14 project Skills in .agent/skills. Codex coexistence and rollback tested. Native discovery and live execution remain open. Offline priority follows the project order and skips OpenCode Go unless existing included usage is explicitly supplied.

Antigravity skill layout: https://antigravity.google/docs/skills?authuser=108
OpenCode Go: https://opencode.ai/docs/console/go/

## Orchestrator boundary

Offline packet verification matched prepared data and rejected invalid catalog pins, tampered instruction hashes, false delivery and unknown prior outcomes. The actual Cloud Orchestrator package resolver verified the independently pinned original 4.2.1 archive and refused the previous preview via its package name allowlist. Runtime admission and live task execution remain open.

The actual Work Queue validator accepted a synthetic native queue row and rejected a producer envelope placed directly in the task list. Verification ran in memory. A consumer conversion and admission step is still required. Treat the original request, prior outcome and catalog pin as trusted runtime inputs obtained independently from the packet.

## Task-specific fileless export

- The 17 contract tests passed. Synthetic audit and handoff requests passed with LITE, STANDARD and FULL. Task text remained in the envelope instead of the catalog documents.
- All 60 executable modes exported the selected instructions in an offline profile. An altered catalog document was refused. These are output and integration checks. Model execution and downstream task quality remain open.
- Antigravity Desktop 2.37.0.0 is installed. No agy, antigravity, claude or gemini command was advertised on PATH during this check. Antigravity client discovery remains open.

# Changelog

## Working tree after RC_NEXT

- Closed a false-PASS path: result verification now requires the prepared task packet, takes runtime status from it, binds task/mode/skill/runtime fields, validates hex SHA-256 and exits 2 on refusal. Fallback starts with Go; internal-only channel is not suggested without explicit opt-in.
- Exposed the QA bridge as a first-class `adapter_engine.py qa` subcommand (`--probe`, `--alias`, `--prepare-task`, `--verify-result`) with fail-closed defaults.
- Added a read-only bridge to the standalone YTY QA & AQA ENGINE: pinned canonical SKILL v1.1.0 manifest (24 documents), 22 base plus 7 Evidence-First QA aliases, separated skill/runtime versions, a version-1 task contract and fail-closed result verification with `FALSE_PASS_BLOCKED` and `SKILL_ONLY` fallback. No QA methodology was copied and no second engine was created.
- Aligned the executor chain with YTY-Cloud-Orchestrator: OpenCode Go is first, OpenCode Free is internal-only with `externalEgressUnavailable`, and Groq is an inline candidate after Gemini Chat.
- Support case-only directory migration for owned native template paths with exact multi-component spelling verification, unowned-file preflight blocking, empty directory pruning, and interruption recovery.
- Added automated prompt structure and 60-mode × 3-depth (LITE/STANDARD/FULL) portable routing consistency verification in `test_catalog.py`.

- Migrate the case of an owned native template filename using the pinned previous snapshot, with exact spelling checks and recovery after interruption.

- Added local task-specific instruction export for clients without catalog access.

- Make portable inline and API-text instructions match LITE, STANDARD and FULL profile depth.

- Added an offline prepared-packet check against an independent catalog pin and the original request and checkpoint inputs.
- Updated the project executor priority to put ChatGPT, Gemini Chat and Gemini CLI after Claude Code.

- Added the Antigravity workspace Skill adapter and offline executor priority with an explicit included-usage gate for OpenCode Go.

- Added quota handoff preparation with pinned checkpoint bytes, revision and scope binding, and reconciliation checks.

- Added quota-exhaustion routing and checkpoint guidance while retaining compatibility for profiles without quota.

- Verified OpenCode local command, Skill and reviewer discovery. Added project-local Skill adapters for Cursor and GitHub Copilot.

- Support opt-in retirement of previously owned native template paths, including rename as creation plus retirement, with journal-backed recovery.

- Support additive native template path migration with exclusive creation, receipt ownership and hash-verified recovery.

- Added SHA-256-pinned previous template snapshots for native migration and recovery.
- Added optional producer-side preparation receipt output.

- Added explicit recovery for interrupted native updates with an OS owner lock and verification of journal, backup and template bytes.

- Added explicit native update with prior catalog verification, owned-file checks and a recovery journal.

- Preserve the spelling of an existing Windows agents.md and keep the first repeat install idempotent.

## 4.2.1 RC_NEXT local preview

- Restored the supplied Hardened Candidate and verified its SHA-256, ZIP CRC and internal manifests.
- Fixed Unicode JSON in redirected Windows CLI output and rejected ambiguous Windows drive-relative paths before normalization.
- Added a project-local Gemini CLI adapter with 13 static TOML commands using the existing ownership and rollback flow.
- Added offline PATH observations and the producer-side JSON Schema for request, envelope and prepared receipt.
- Preserved the original three core prompts and the catalog counts.

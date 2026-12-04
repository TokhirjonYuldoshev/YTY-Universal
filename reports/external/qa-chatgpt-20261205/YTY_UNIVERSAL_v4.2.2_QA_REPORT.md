# YTY UNIVERSAL 4.2.2 — QA INTEGRATED CANDIDATE (2026-12-05)

- QA & AQA ENGINE v1.1.0: all 24 files copied unchanged from Library. 29 exact QA/AQA aliases including 7 new Evidence-First aliases, all six gates included in prepared task envelopes. Base 60 prompts/66 commands/10 modules retained; native template bytes unchanged.
- Installer accepts precisely the nested QA document set, protects managed files and refuses unknown collisions; empty extension directory cleanup after rollback fixed. 117/117 tests passed in Linux including 10 new tests. Real upgrade from v4.2.1 in isolated fixture: PASS, AGENTS preserved, previous native adapter files verified and rolled back.
- 116 catalog checksums, 117 manifest entries. Canonical v4.1 and existing project files unchanged. No Windows acceptance, live AI or actual product QA run, or Orchestrator consumer test. New candidate only. QA CURRENT inside archive is the source snapshot; this report is the updated package receipt.

## Historical v4.2.1 report (not current results)

# YTY UNIVERSAL 4.2.1 — HARDENED CANDIDATE — 25.11.2026

Status: CANDIDATE_TESTED_LINUX / external acceptance pending. Project YTY-Universal; canonical v4.1 in Library remains unchanged. Based on the intact v4.2 candidate (SHA-256 f43bd7ec646bbebe60629a0fc999aebab639103dec206d1bf20660d9e1d0861f). Claude Code's documentary audit concerned YTYRON, not this project; only transferable reliability requirements were extracted. No YTYRON / Orchestrator / real Windows project was modified.

## Actual changes

- RELIABILITY_CONTRACT.md and reliability_engine.py: offline checks for action binding, recovery, budget, memory proposal, artifact hashes/JUnit/RTM, rehearsal invariants. No auth, execution, network, model calls, or runtime reservation.
- Existing 10 modules and core rules strengthened; 60 prompts, 66 shortcuts, 10 modules, three legacy prompts byte-identical. New catalog: 93 files (89 MD, 4 Python), 92 catalog checksums, 93 manifest entries.
- Installer and existing native adapters reject hardlinks, unsafe path syntax and inconsistent descriptors. Cooperative project lock is shared between installer and native adapters. Unknown write after exception reconciled; partial rollback retains locks. Does not establish OS-level adversarial isolation; concurrent ancestor rename, hostile same-user processes, Windows ACL/reparse behavior and authentication still require real protected runtime/Windows acceptance.
- Native templates for OpenCode, Claude Code and Codex unchanged byte-for-byte on upgrade. Envelope schema 1 preserved; standard version 4.2.1, new catalog hash. Read-only default unchanged. Cloud Orchestrator must explicitly accept pinned release; no dispatch or automatic permission. Runtime must authenticate owner presence, consume nonces atomically, manage leases, budget reservations, ledger and reconciliation. No second orchestrator.
- Old continuation archive could not be read as a complete ZIP in this session; this release is a newly packaged full source/installer/test/continuation bundle. Original intact v4.2 release retained.

## Verified in this session

- Actual baseline v4.2: 77/77 tests (Linux).
- Actual hardened: 107/107 tests, zero failed/errors/skipped; 30 new tests. `run_checks.py --junit <new-file>` emits actual test outcomes. Existing suite and new tests use isolated temporary projects. JUNIT.xml is generated from actual run; TEST_RESULTS.txt contains output and actual upgrade checks.
- Actual upgrades v4.1→4.2.1 and v4.2→4.2.1: PASS, preserve AGENTS.md, idempotent, verify/rollback 3 native adapter types; original native template/receipt bytes preserved across v4.2 upgrade. Test scope is local Linux files, not native AI UI activation.
- RTM.json maps ten REL requirements to local tests. EVIDENCE_MANIFEST.json pins relevant input/test/report bytes; EVIDENCE_RESULT.json confirms consistency only, not independent provenance or all production requirements. No external independent auditor.
- No external expenditure, no deployment, no Git push/merge, no network calls.

## NEXT — continuation

1. In isolated Windows sandbox (not real projects), verify exact archive hash and source. Run `python -B prompts/check_catalog.py` and `python -B run_checks.py --junit windows-junit.xml`. Check path handling, ACL, junction/reparse, hardlinks, process interruption and recovery. Do not loosen OS policy. Verify failed/interrupted installs never remove unknown locks; document exact evidence. Test old→new upgrades on copies.
2. Verify native discovery in already authorized OpenCode, Claude Code, Codex sessions; if provider limits prevent calls, NOT_RUN and continue independent local work. Do not spend extra money or read secrets. Add other native adapters only after checking actual official formats, preserving fallback file/text modes. No fake support.
3. Strengthen independent evidence trust and runtime integration contract. Review actual hostile same-user/TOCTOU boundary, cryptographic user-presence provider, lease/idempotency and budget gate in the runtime that owns these functions. No new runtime within Universal. Orchestrator is a separate project; prepare contract handoff only, do not change its repo or production.
4. Keep one canonical SKILL, preserve 01–03 and IDs, sync common rules, checksums and manifest, run targeted tests then necessary regression. Return full versioned candidate + changed files + JUnit + exact hashes + blockers. Canonical promotion only after acceptance. Continue within approved scope without waiting for unrelated AI quotas.

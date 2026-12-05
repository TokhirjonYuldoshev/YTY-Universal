#!/usr/bin/env python3
"""YTY UNIVERSAL -> YTY QA & AQA ENGINE integration bridge.

Rules only: no QA methodology copy, no second engine, no dispatch, no network.
The canonical SKILL v1.1.0 stays in the Library; this module pins its manifest
hash, routes QA aliases, detects an available runtime and builds/verifies a
bounded task contract with an explicit non-PASS fallback.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

SKILL_VERSION = "1.1.0"
SHA256_RE = re.compile(r"[0-9a-f]{64}")
SKILL_MANIFEST_SHA = "707a5c4b325347b420e8e5a8c8593d215fcb51e218099313dbf91287430b5e46"
SKILL_DOC_COUNT = 24
MANIFEST_NAME = "SHA256SUMS.txt"
DEFAULT_SKILL_DIR = Path(
    os.environ.get(
        "YTY_QA_SKILL_DIR",
        r"D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-QA-AQA-ENGINE\reference\universal-skill-v1.1.0",
    )
)
QA_BINARY = "yty-qa"
REQUIRED_GATES = (
    "QA_EVIDENCE_ENGINE.md",
    "QA_FALSE_POSITIVE_GATE.md",
    "QA_REQUIREMENTS_ORACLE.md",
    "QA_BUG_REPRODUCTION.md",
    "QA_SEVERITY_ENGINE.md",
    "QA_REPORT_VALIDATOR.md",
)
QA_ALIASES = {
    "QA FULL": "QA_AUTOPILOT.md",
    "QA FULL AUTOPILOT": "QA_AUTOPILOT.md",
    "QA AUTOPILOT": "QA_AUTOPILOT.md",
    "QA WEB": "QA_WEB.md",
    "QA MOBILE": "QA_MOBILE.md",
    "QA DESKTOP": "QA_DESKTOP.md",
    "QA API": "QA_API.md",
    "QA DATABASE": "QA_DATABASE.md",
    "QA SECURITY": "QA_SECURITY.md",
    "QA PERFORMANCE": "QA_PERFORMANCE.md",
    "QA UI UX": "QA_UI_UX.md",
    "QA AI": "QA_AI_AGENTS.md",
    "QA SMOKE": "QA_AUTOPILOT.md",
    "QA SANITY": "QA_AUTOPILOT.md",
    "QA REGRESSION": "QA_AUTOPILOT.md",
    "AQA BUILD": "AQA_AUTOMATION.md",
    "QA CI": "QA_CI_CD.md",
    "QA FIX": "QA_BUG_REPRODUCTION.md",
    "QA RELEASE": "QA_REPORT_TEMPLATES.md",
    "QA CONTINUE": "QA_CURRENT_HANDOFF.md",
    "QA REPORT": "QA_REPORT_TEMPLATES.md",
    "QA AUDIT": "QA_SECURITY.md",
}
EVIDENCE_FIRST_ALIASES = {
    "QA EVIDENCE": "QA_EVIDENCE_ENGINE.md",
    "QA STRICT": "QA_AUTOPILOT.md",
    "QA REPRODUCE": "QA_BUG_REPRODUCTION.md",
    "QA FALSE POSITIVE": "QA_FALSE_POSITIVE_GATE.md",
    "QA VERIFY REPORT": "QA_REPORT_VALIDATOR.md",
    "QA CODE REVIEW": "QA_REQUIREMENTS_ORACLE.md",
    "QA CONFIRMED ONLY": "QA_SEVERITY_ENGINE.md",
}
ALL_ALIASES = {**QA_ALIASES, **EVIDENCE_FIRST_ALIASES}
QA_ALIAS_INTENTS = {
    "QA FULL": "риск-ориентированная комплексная проверка",
    "QA FULL AUTOPILOT": "риск-ориентированная комплексная проверка",
    "QA AUTOPILOT": "риск-ориентированная комплексная проверка",
    "QA WEB": "проверка web-приложения",
    "QA MOBILE": "проверка мобильного приложения",
    "QA DESKTOP": "проверка desktop-приложения",
    "QA API": "проверка API",
    "QA DATABASE": "проверка базы данных",
    "QA SECURITY": "проверка безопасности, только явный scope",
    "QA PERFORMANCE": "проверка производительности с ограничениями",
    "QA UI UX": "проверка UI/UX и доступности",
    "QA AI": "проверка AI-агентов",
    "QA SMOKE": "критические минимальные сценарии",
    "QA SANITY": "целевая проверка изменений",
    "QA REGRESSION": "затронутые и обязательные сценарии",
    "AQA BUILD": "построение автоматизации",
    "QA CI": "проверка CI",
    "QA FIX": "воспроизвести, исправить при разрешении, retest, regression",
    "QA RELEASE": "оценка готовности, не публикация",
    "QA CONTINUE": "восстановить checkpoint конкретного проекта",
    "QA REPORT": "сводка доказанных результатов",
    "QA AUDIT": "проверка без изменения production-кода",
    "QA EVIDENCE": "проверка доказательств",
    "QA STRICT": "QA FULL с обязательными evidence/false-positive gates, read-only",
    "QA REPRODUCE": "минимальный разрешённый тест воспроизведения",
    "QA FALSE POSITIVE": "перепроверка спорных выводов",
    "QA VERIFY REPORT": "валидация отчёта",
    "QA CODE REVIEW": "статический аудит с точным SHA, oracle и evidence gates",
    "QA CONFIRMED ONLY": "только RUNTIME_CONFIRMED и STATIC_CONFIRMED раздельно",
}
KNOWN_VERDICTS = frozenset(
    {"PASS", "FAIL", "BLOCKED", "NO_ACCESS", "PARTIAL", "UNKNOWN"}
)


class QAIntegrationError(PermissionError):
    pass


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def probe_skill(skill_dir: Path | None = None):
    """Verify the immutable 24-document snapshot and its pinned manifest."""
    directory = Path(skill_dir or DEFAULT_SKILL_DIR)
    candidates = (directory / MANIFEST_NAME, directory.parent / MANIFEST_NAME)
    manifest = next((path for path in candidates if path.is_file()), candidates[0])
    if not directory.is_dir() or not manifest.is_file():
        return {
            "status": "NO_ACCESS",
            "skillVersion": SKILL_VERSION,
            "skillDir": str(directory),
            "documents": 0,
            "mismatches": [],
        }
    if any(
        p.is_symlink() or p.is_junction()
        for p in (directory, manifest, *manifest.parents)
    ):
        return {
            "status": "LINK_REJECTED",
            "skillVersion": SKILL_VERSION,
            "skillDir": str(directory),
            "documents": 0,
            "mismatches": [],
        }
    if _sha(manifest) != SKILL_MANIFEST_SHA:
        return {
            "status": "MANIFEST_SHA_MISMATCH",
            "skillVersion": SKILL_VERSION,
            "skillDir": str(directory),
            "documents": 0,
            "mismatches": [],
            "observedSha256": _sha(manifest),
        }
    rows = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, name = line[:64], line[66:]
        if "\\" in name:
            return {
                "status": "INVALID",
                "skillVersion": SKILL_VERSION,
                "skillDir": str(directory),
                "documents": 0,
                "mismatches": [name],
            }
        if "/" in name:
            prefix, _, basename = name.rpartition("/")
            if prefix != directory.name:
                return {
                    "status": "INVALID",
                    "skillVersion": SKILL_VERSION,
                    "skillDir": str(directory),
                    "documents": 0,
                    "mismatches": [name],
                }
            name = basename
        rows.append((name, digest))
    mismatches = [
        name
        for name, digest in rows
        if not (directory / name).is_file() or _sha(directory / name) != digest
    ]
    status = (
        "VERIFIED" if len(rows) == SKILL_DOC_COUNT and not mismatches else "INVALID"
    )
    return {
        "status": status,
        "skillVersion": SKILL_VERSION,
        "skillDir": str(directory),
        "documents": len(rows),
        "mismatches": mismatches,
        "manifestSha256": SKILL_MANIFEST_SHA,
    }


def probe_runtime(binary: str | list[str] | tuple[str, ...] = QA_BINARY):
    """Discover an installed QA runtime locally. Never sends network traffic."""
    command = (
        [*binary, "--version"]
        if isinstance(binary, (list, tuple))
        else [binary, "--version"]
    )
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {
            "status": "UNAVAILABLE",
            "runtimeVersion": None,
            "reason": type(exc).__name__,
        }
    if result.returncode != 0:
        return {
            "status": "UNAVAILABLE",
            "runtimeVersion": None,
            "reason": "BINARY_FAILED",
        }
    version = result.stdout.strip()[:120] or "UNKNOWN"
    return {"status": "AVAILABLE", "runtimeVersion": version, "reason": None}


def resolve_alias(command: str):
    """Map a QA alias to its canonical profile. Unknown aliases are refused."""
    key = " ".join(command.strip().upper().split())
    if key not in ALL_ALIASES:
        raise QAIntegrationError("QA_ALIAS_UNKNOWN")
    return {
        "alias": key,
        "intent": QA_ALIAS_INTENTS.get(key, "QA проверка в разрешённом scope"),
        "profile": ALL_ALIASES[key],
        "evidenceFirst": key in EVIDENCE_FIRST_ALIASES,
        "requiredGates": list(REQUIRED_GATES),
        "skillVersion": SKILL_VERSION,
        "executionAuthorized": False,
    }


def prepare_task(
    request: dict,
    *,
    skill_dir: Path | None = None,
    binary: str | list[str] | tuple[str, ...] = QA_BINARY,
):
    """Build a version-1 QA task contract. No dispatch, no permission grant."""
    if not isinstance(request, dict):
        raise QAIntegrationError("QA_REQUEST_REQUIRED")
    task_id = request.get("task_id")
    project_id = request.get("project_id")
    command = request.get("command")
    target = request.get("target")
    if not all(
        isinstance(value, str) and value.strip()
        for value in (task_id, project_id, command, target)
    ):
        raise QAIntegrationError("QA_REQUEST_FIELDS_INVALID")
    route = resolve_alias(command)
    skill = probe_skill(skill_dir)
    runtime = probe_runtime(binary)
    if skill["status"] != "VERIFIED":
        raise QAIntegrationError("QA_SKILL_NOT_VERIFIED")
    packet = {
        "schema_version": 1,
        "task_id": task_id,
        "project_id": project_id,
        "target": target,
        "scope": "read-only",
        "permission_receipt_ref": request.get("permission_receipt_ref"),
        "mode": route["alias"],
        "intent": route["intent"],
        "required_gates": list(REQUIRED_GATES),
        "skill_version": SKILL_VERSION,
        "runtime_version": runtime["runtimeVersion"],
        "runtime_status": runtime["status"],
        "artifacts": sorted(
            {route["profile"], "SKILL.md", "QA_QUICK_COMMANDS.md", *REQUIRED_GATES}
        ),
        "limits": {
            "network": "NONE",
            "project_writes": False,
            "max_attempts": 1,
            "retries": 0,
            "extra_spend_usd": 0,
        },
        "oracle_sources": request.get("oracle_sources", []),
        "execution_authorized": False,
        "delivery": "PREPARED_NOT_SENT",
        "skill_sha256": skill["manifestSha256"],
        "runtime_reason": runtime["reason"],
    }
    return packet


def verify_result(result, *, prepared=None, runtime_status=None):
    """Fail-closed result check bound to a prepared task.

    Runtime availability comes from the prepared packet, never from the result
    being verified. Without a binding no PASS is possible.
    """
    if not isinstance(result, dict) or result.get("schema_version") != 1:
        return {"status": "INVALID", "reason": "SCHEMA_REJECTED", "pass": False}
    if not isinstance(prepared, dict):
        return {"status": "INVALID", "reason": "PREPARED_REQUIRED", "pass": False}
    if prepared.get("execution_authorized") is not False:
        return {"status": "INVALID", "reason": "PREPARED_AUTH_INVALID", "pass": False}
    for field in ("task_id", "runtime_status", "skill_version", "skill_sha256"):
        if not prepared.get(field):
            return {"status": "INVALID", "reason": "PREPARED_INCOMPLETE", "pass": False}
    binding = (
        ("task_id", "task_id"),
        ("mode", "mode"),
        ("skill_version", "skill_version"),
        ("skill_sha256", "skill_sha256"),
        ("runtime_version", "runtime_version"),
    )
    for result_field, prepared_field in binding:
        observed = result.get(result_field)
        if observed is None:
            continue
        expected = prepared.get(prepared_field)
        if result_field == "runtime_version":
            matched = isinstance(expected, str) and str(observed) in expected
        else:
            matched = observed == expected
        if not matched:
            return {"status": "INVALID", "reason": "BINDING_MISMATCH", "pass": False}
    verdict = result.get("verdict")
    if verdict not in KNOWN_VERDICTS:
        return {"status": "INVALID", "reason": "VERDICT_UNKNOWN", "pass": False}
    observed_runtime = prepared["runtime_status"]
    if runtime_status is not None and runtime_status != observed_runtime:
        return {"status": "INVALID", "reason": "RUNTIME_STATUS_MISMATCH", "pass": False}
    if observed_runtime != "AVAILABLE" and verdict == "PASS":
        return {
            "status": "FALSE_PASS_BLOCKED",
            "reason": "RUNTIME_UNAVAILABLE",
            "pass": False,
        }
    artifacts = result.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        return {"status": "INVALID", "reason": "ARTIFACTS_MISSING", "pass": False}
    for item in artifacts:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("path"), str)
            or not isinstance(item.get("sha256"), str)
            or SHA256_RE.fullmatch(item["sha256"]) is None
        ):
            return {
                "status": "INVALID",
                "reason": "ARTIFACT_SHA_INVALID",
                "pass": False,
            }
    limitations = result.get("limitations")
    if not isinstance(limitations, list):
        return {"status": "INVALID", "reason": "LIMITATIONS_MISSING", "pass": False}
    return {"status": "VERIFIED", "reason": None, "pass": verdict == "PASS"}


def fallback(request: dict, *, skill_dir: Path | None = None):
    """Explicit SKILL-only mode when the runtime is not installed."""
    skill = probe_skill(skill_dir)
    if skill["status"] != "VERIFIED":
        return {
            "status": "NO_ACCESS",
            "pass": False,
            "limitations": ["QA_SKILL_NOT_VERIFIED", "NO_FALSE_PASS"],
        }
    route = resolve_alias(request.get("command", "QA FULL"))
    return {
        "status": "SKILL_ONLY",
        "pass": False,
        "skillVersion": SKILL_VERSION,
        "runtimeVersion": None,
        "profile": route["profile"],
        "intent": route["intent"],
        "requiredGates": list(REQUIRED_GATES),
        "limitations": [
            "RUNTIME_UNAVAILABLE",
            "NO_RUNTIME_EVIDENCE",
            "NO_FALSE_PASS",
            "AI_GUIDANCE_ONLY",
        ],
        "executionAuthorized": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--probe", action="store_true")
    mode.add_argument("--prepare-task", type=Path)
    mode.add_argument("--verify-result", type=Path)
    mode.add_argument("--alias")
    parser.add_argument("--skill-dir", type=Path)
    parser.add_argument("--binary", default=QA_BINARY)
    parser.add_argument(
        "--prepared", type=Path, help="Prepared task packet required to verify a result"
    )
    args = parser.parse_args(argv)
    try:
        if args.verify_result and args.prepared is None:
            raise QAIntegrationError("PREPARED_REQUIRED")
        if args.probe:
            out = {
                "status": "PROBED",
                "skill": probe_skill(args.skill_dir),
                "runtime": probe_runtime(args.binary),
                "aliases": len(ALL_ALIASES),
                "evidenceFirstAliases": len(EVIDENCE_FIRST_ALIASES),
            }
        elif args.alias:
            out = resolve_alias(args.alias)
        elif args.prepare_task:
            request = json.loads(args.prepare_task.read_text(encoding="utf-8"))
            out = prepare_task(request, skill_dir=args.skill_dir, binary=args.binary)
        else:
            result = json.loads(args.verify_result.read_text(encoding="utf-8"))
            prepared = json.loads(args.prepared.read_text(encoding="utf-8"))
            out = verify_result(result, prepared=prepared)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        if args.verify_result:
            return 0 if out.get("status") == "VERIFIED" else 2
        return 0
    except (QAIntegrationError, ValueError, OSError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}), file=sys.stderr)
        return 2 if str(exc) == "PREPARED_REQUIRED" else 1


if __name__ == "__main__":
    sys.exit(main())

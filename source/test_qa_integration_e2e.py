"""Offline end-to-end check of the QA bridge contract: prepare -> runtime -> verify.

The stub runtime never touches a network or a real target. It proves that a
prepared task can be executed by a local QA adapter and that a returned report
is accepted only with runtime evidence present.
"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import qa_integration as qi  # noqa: E402

SNAPSHOT = Path(
    r"D:\SSD-HDD\QA\YTY_Project\GitHub\YTY-QA-AQA-ENGINE\reference\universal-skill-v1.1.0"
)
STUB = """import hashlib
import json
import sys

args = sys.argv[1:]
if args == ["--version"]:
    print("yty-qa 1.1.0-stub")
elif args and args[0] == "run":
    content = b"stub QA evidence"
    print(json.dumps({
        "schema_version": 1,
        "task_id": "QA-E2E-001",
        "runtime_version": "1.1.0-stub",
        "verdict": "FAIL",
        "artifacts": [{"path": "evidence.bin",
                       "sha256": hashlib.sha256(content).hexdigest()}],
        "limitations": ["LOCAL_STUB", "NO_REAL_TARGET"],
    }))
else:
    raise SystemExit(2)
"""


class QABridgeEndToEndTests(unittest.TestCase):
    def test_prepare_run_verify_contract(self):
        if not SNAPSHOT.is_dir():
            self.skipTest("canonical QA SKILL snapshot unavailable")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            stub = root / "stub_qa.py"
            stub.write_text(STUB, encoding="utf-8")
            request = root / "request.json"
            request.write_text(
                json.dumps(
                    {
                        "task_id": "QA-E2E-001",
                        "project_id": "Demo",
                        "command": "QA EVIDENCE",
                        "target": "local stub target",
                        "permission_receipt_ref": "fixture-receipt",
                    }
                ),
                encoding="utf-8",
            )
            packet = qi.prepare_task(
                json.loads(request.read_text(encoding="utf-8")),
                skill_dir=SNAPSHOT,
                binary=[sys.executable, str(stub)],
            )
            self.assertEqual(packet["runtime_status"], "AVAILABLE")
            self.assertFalse(packet["execution_authorized"])
            raw = subprocess.check_output(
                [sys.executable, str(stub), "run", "--task", str(request)],
                text=True,
                encoding="utf-8",
            )
            report = json.loads(raw)
            self.assertEqual(report["task_id"], packet["task_id"])
            self.assertIn(report["runtime_version"], packet["runtime_version"])
            checked = qi.verify_result(report, prepared=packet)
            self.assertEqual(checked["status"], "VERIFIED")
            self.assertFalse(checked["pass"])
            self.assertNotIn("Authorization", raw)
            self.assertNotIn("secret", raw.casefold())

    def test_report_from_unavailable_runtime_is_rejected(self):
        report = {
            "schema_version": 1,
            "task_id": "QA-E2E-002",
            "verdict": "PASS",
            "artifacts": [{"path": "evidence.bin", "sha256": "a" * 64}],
            "limitations": [],
        }
        prepared = {
            "task_id": "QA-E2E-002",
            "mode": "QA EVIDENCE",
            "skill_version": "1.1.0",
            "skill_sha256": "a" * 64,
            "runtime_version": "1.1.0-stub",
            "runtime_status": "UNAVAILABLE",
            "execution_authorized": False,
        }
        checked = qi.verify_result(report, prepared=prepared)
        self.assertEqual(checked["status"], "FALSE_PASS_BLOCKED")
        self.assertFalse(checked["pass"])


if __name__ == "__main__":
    unittest.main()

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


class QAIntegrationTests(unittest.TestCase):
    def test_canonical_skill_snapshot_is_verified(self):
        if not SNAPSHOT.is_dir():
            self.skipTest("canonical QA SKILL snapshot unavailable")
        result = qi.probe_skill(SNAPSHOT)
        self.assertEqual(result["status"], "VERIFIED")
        self.assertEqual(result["documents"], qi.SKILL_DOC_COUNT)
        self.assertEqual(result["mismatches"], [])
        self.assertEqual(result["skillVersion"], "1.1.0")

    def test_manifest_sha_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            (directory / "SHA256SUMS.txt").write_text(
                "0" * 64 + "  fake.md\n", encoding="utf-8"
            )
            result = qi.probe_skill(directory)
        self.assertEqual(result["status"], "MANIFEST_SHA_MISMATCH")
        self.assertEqual(result["documents"], 0)

    def test_non_dict_result_and_backslash_manifest_are_rejected(self):
        checked = qi.verify_result(["not", "an", "object"], prepared=self._prepared())
        self.assertEqual(checked["status"], "INVALID")
        self.assertFalse(checked["pass"])

    def test_canonical_alias_intents_are_transmitted(self):
        if not SNAPSHOT.is_dir():
            self.skipTest("canonical QA SKILL snapshot unavailable")
        self.assertEqual(len(qi.QA_ALIAS_INTENTS), 29)
        route = qi.resolve_alias("QA FALSE POSITIVE")
        self.assertEqual(route["intent"], "перепроверка спорных выводов")
        strict = qi.resolve_alias("QA STRICT")
        self.assertIn("evidence", strict["intent"])
        fallback = qi.fallback({"command": "QA WEB"}, skill_dir=SNAPSHOT)
        self.assertEqual(fallback["intent"], "проверка web-приложения")

    def test_unverified_skill_blocks_prepare_and_runtime_argument_must_match(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(qi.QAIntegrationError) as error:
                qi.prepare_task(
                    {
                        "task_id": "QA-X",
                        "project_id": "Demo",
                        "command": "QA WEB",
                        "target": "fixture",
                    },
                    skill_dir=Path(folder),
                    binary="yty-qa-not-installed-test",
                )
            self.assertEqual(str(error.exception), "QA_SKILL_NOT_VERIFIED")
        result = {
            "schema_version": 1,
            "task_id": "QA-TEST",
            "verdict": "FAIL",
            "artifacts": [{"path": "r.json", "sha256": "a" * 64}],
            "limitations": [],
        }
        checked = qi.verify_result(
            result, prepared=self._prepared(), runtime_status="UNAVAILABLE"
        )
        self.assertEqual(checked["reason"], "RUNTIME_STATUS_MISMATCH")

    def test_missing_skill_is_no_access(self):
        with tempfile.TemporaryDirectory() as folder:
            result = qi.probe_skill(Path(folder))
        self.assertEqual(result["status"], "NO_ACCESS")
        self.assertEqual(result["documents"], 0)

    def test_alias_routing_and_evidence_first_set(self):
        self.assertEqual(len(qi.ALL_ALIASES), 29)
        self.assertEqual(len(qi.EVIDENCE_FIRST_ALIASES), 7)
        route = qi.resolve_alias("qa false positive")
        self.assertEqual(route["alias"], "QA FALSE POSITIVE")
        self.assertEqual(route["profile"], "QA_FALSE_POSITIVE_GATE.md")
        self.assertTrue(route["evidenceFirst"])
        self.assertFalse(route["executionAuthorized"])
        with self.assertRaises(qi.QAIntegrationError):
            qi.resolve_alias("QA UNKNOWN")

    def test_prepare_task_separates_skill_and_runtime_versions(self):
        if not SNAPSHOT.is_dir():
            self.skipTest("canonical QA SKILL snapshot unavailable")
        request = {
            "task_id": "QA-TEST-001",
            "project_id": "Demo",
            "command": "QA EVIDENCE",
            "target": "local fixture",
            "permission_receipt_ref": "fixture-receipt",
        }
        packet = qi.prepare_task(
            request, skill_dir=SNAPSHOT, binary="yty-qa-not-installed-test"
        )
        self.assertEqual(packet["schema_version"], 1)
        self.assertEqual(packet["skill_version"], "1.1.0")
        self.assertEqual(packet["runtime_status"], "UNAVAILABLE")
        self.assertFalse(packet["execution_authorized"])
        self.assertEqual(packet["delivery"], "PREPARED_NOT_SENT")
        self.assertEqual(packet["limits"]["retries"], 0)
        self.assertEqual(len(packet["required_gates"]), 6)

    def test_runtime_available_path_with_local_stub(self):
        if not SNAPSHOT.is_dir():
            self.skipTest("canonical QA SKILL snapshot unavailable")
        with tempfile.TemporaryDirectory() as folder:
            stub = Path(folder) / "stub.py"
            stub.write_text("print('yty-qa 1.1.0-stub')\n", encoding="utf-8")
            runtime = qi.probe_runtime([sys.executable, str(stub)])
            self.assertEqual(runtime["status"], "AVAILABLE")
            self.assertIn("1.1.0-stub", runtime["runtimeVersion"])
            self.assertNotEqual(qi.SKILL_VERSION, runtime["runtimeVersion"])
            request = {
                "task_id": "QA-TEST-002",
                "project_id": "Demo",
                "command": "QA STRICT",
                "target": "local fixture",
            }
            if SNAPSHOT.is_dir():
                packet = qi.prepare_task(
                    request, skill_dir=SNAPSHOT, binary=[sys.executable, str(stub)]
                )
                self.assertEqual(packet["runtime_status"], "AVAILABLE")
                self.assertIn("1.1.0-stub", packet["runtime_version"])
                self.assertFalse(packet["execution_authorized"])

    def test_pass_allowed_only_with_available_runtime(self):
        result = {
            "schema_version": 1,
            "task_id": "QA-TEST",
            "verdict": "PASS",
            "artifacts": [{"path": "report.json", "sha256": "c" * 64}],
            "limitations": ["local fixture"],
        }
        checked = qi.verify_result(result, prepared=self._prepared())
        self.assertEqual(checked["status"], "VERIFIED")
        self.assertTrue(checked["pass"])

    @staticmethod
    def _prepared(status="AVAILABLE", task_id="QA-TEST"):
        return {
            "task_id": task_id,
            "mode": "QA EVIDENCE",
            "skill_version": "1.1.0",
            "skill_sha256": "a" * 64,
            "runtime_version": "1.1.0-stub",
            "runtime_status": status,
            "execution_authorized": False,
        }

    def test_runtime_unavailable_can_never_produce_pass(self):
        result = {
            "schema_version": 1,
            "task_id": "QA-TEST",
            "verdict": "PASS",
            "artifacts": [{"path": "report.json", "sha256": "a" * 64}],
            "limitations": [],
        }
        checked = qi.verify_result(result, prepared=self._prepared("UNAVAILABLE"))
        self.assertEqual(checked["status"], "FALSE_PASS_BLOCKED")
        self.assertFalse(checked["pass"])

    def test_valid_fail_result_is_accepted_without_pass(self):
        result = {
            "schema_version": 1,
            "task_id": "QA-TEST",
            "verdict": "FAIL",
            "artifacts": [{"path": "report.json", "sha256": "b" * 64}],
            "limitations": ["local fixture"],
        }
        checked = qi.verify_result(result, prepared=self._prepared())
        self.assertEqual(checked["status"], "VERIFIED")
        self.assertFalse(checked["pass"])

    def test_result_must_bind_to_prepared_task(self):
        result = {
            "schema_version": 1,
            "task_id": "ANOTHER-TASK",
            "verdict": "FAIL",
            "artifacts": [{"path": "report.json", "sha256": "b" * 64}],
            "limitations": [],
        }
        checked = qi.verify_result(result, prepared=self._prepared())
        self.assertEqual(checked["status"], "INVALID")
        self.assertEqual(checked["reason"], "BINDING_MISMATCH")

    def test_missing_prepared_is_rejected(self):
        result = {
            "schema_version": 1,
            "verdict": "PASS",
            "artifacts": [],
            "limitations": [],
        }
        checked = qi.verify_result(result)
        self.assertEqual(checked["reason"], "PREPARED_REQUIRED")

    def test_fallback_is_skill_only_and_never_pass(self):
        if not SNAPSHOT.is_dir():
            self.skipTest("canonical QA SKILL snapshot unavailable")
        fallback = qi.fallback({"command": "QA FULL"}, skill_dir=SNAPSHOT)
        self.assertEqual(fallback["status"], "SKILL_ONLY")
        self.assertFalse(fallback["pass"])
        self.assertIn("NO_FALSE_PASS", fallback["limitations"])
        self.assertFalse(fallback["executionAuthorized"])

    def test_cli_probe_reports_versions_separately(self):
        out = subprocess.check_output(
            [
                sys.executable,
                "-B",
                str(BASE / "qa_integration.py"),
                "--probe",
                "--skill-dir",
                str(SNAPSHOT),
                "--binary",
                "yty-qa-not-installed-test",
            ],
            text=True,
            encoding="utf-8",
        )
        data = json.loads(out)
        self.assertEqual(data["status"], "PROBED")
        self.assertEqual(data["aliases"], 29)
        self.assertEqual(data["skill"]["skillVersion"], "1.1.0")
        self.assertNotEqual(
            data["skill"]["skillVersion"], str(data["runtime"]["runtimeVersion"])
        )


if __name__ == "__main__":
    unittest.main()

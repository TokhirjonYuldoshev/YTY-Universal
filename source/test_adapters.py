"""All writes are to isolated temporary projects; no external model or network calls."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

BASE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(BASE / "prompts"))
import adapter_engine as a
import install


class NativeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.project = self.root / "Project With Space"
        self.project.mkdir()
        (self.project / "package.json").write_text("{}")
        (self.project / "AGENTS.md").write_bytes(
            b"# Existing rules\r\nNo deployment.\r\n"
        )
        self.store = BASE / "prompts"

    def tearDown(self):
        self.temp.cleanup()

    def snapshot(self):
        return {
            p.relative_to(self.project).as_posix(): p.read_bytes()
            for p in self.project.rglob("*")
            if p.is_file()
        }

    def plan(self, platform="opencode"):
        return a.plan_native(self.project, self.store, platform)

    def apply(self, platform="opencode"):
        return a.apply_native(self.project, self.store, platform)

    def verify(self, platform="opencode"):
        return a.verify_native(self.project, self.store, platform)

    def rollback(self, platform="opencode"):
        return a.rollback_native(self.project, self.store, platform)

    def test_readonly_plan_all_platforms(self):
        before = self.snapshot()
        for p, n in zip(a.PLATFORMS, (15, 14, 14, 13, 14, 14, 14), strict=True):
            r = self.plan(p)
            self.assertEqual(r["status"], "PLAN_ONLY")
            self.assertEqual(len(r["files"]), n)
            self.assertTrue(all(x["status"] == "CREATE" for x in r["files"]))
        self.assertEqual(before, self.snapshot())
        self.assertFalse((self.project / ".yty-native.lock").exists())

    def test_install_verify_idempotent_rollback_all(self):
        before = self.snapshot()
        for p, n in zip(a.PLATFORMS, (15, 14, 14, 13, 14, 14, 14), strict=True):
            r = self.apply(p)
            self.assertEqual(r["status"], "FILES_VERIFIED")
            self.assertEqual(len(r["created"]), n)
            self.assertEqual(self.verify(p)["status"], "FILES_VERIFIED")
            self.assertEqual(self.verify(p)["native_discovery"], "NOT_RUN")
            self.assertEqual(self.apply(p)["status"], "NO_CHANGES")
        for p in a.PLATFORMS:
            self.assertEqual(self.rollback(p)["status"], "ROLLED_BACK")
        self.assertEqual(before, self.snapshot())

    def test_native_reference_no_copied_core(self):
        for p in a.PLATFORMS:
            for name, raw in a.native_files(self.store, p).items():
                self.assertIn(self.store.as_posix().encode(), raw)
                self.assertIn(b"NO_ACCESS", raw)
                self.assertNotIn(b"!`", raw)
                self.assertNotIn(b"$ARGUMENTS", raw)
                self.assertNotIn(b"allowed-tools:", raw)
                self.assertLess(len(raw), 2500)

    @unittest.skipIf(
        sys.version_info < (3, 11), "stdlib TOML parser requires Python 3.11"
    )
    def test_gemini_commands_are_static_project_toml(self):
        import tomllib

        for alias, mode in a.SHORTCUTS.items():
            name = f".gemini/commands/yty/{alias}.toml"
            files = a.native_files(self.store, "gemini-cli")
            command = tomllib.loads(files[name].decode("utf-8"))
            self.assertEqual(set(command), {"description", "prompt"})
            self.assertIn(f"Selected mode: {mode}.", command["prompt"])
            for expansion in ("{{args}}", "!{", "@{"):
                self.assertNotIn(expansion, command["prompt"])

    def test_cursor_and_copilot_project_skill_locations(self):
        for platform, folder in [
            ("cursor", ".cursor/skills"),
            ("github-copilot", ".github/skills"),
        ]:
            with self.subTest(platform=platform):
                files = a.native_files(self.store, platform)
                names = {"yty-universal", *("yty-" + alias for alias in a.SHORTCUTS)}
                self.assertEqual(
                    set(files), {f"{folder}/{name}/SKILL.md" for name in names}
                )
                for name in names:
                    raw = files[f"{folder}/{name}/SKILL.md"]
                    self.assertTrue(
                        raw.startswith(f"---\nname: {name}\ndescription: ".encode())
                    )

    def test_antigravity_can_use_disjoint_project_local_catalog(self):
        catalog = self.project / "source" / "prompts"
        shutil.copytree(self.store, catalog)
        result = a.apply_native(self.project, catalog, "antigravity")
        self.assertEqual(result["status"], "FILES_VERIFIED")
        self.assertEqual(
            a.rollback_native(self.project, catalog, "antigravity")["status"],
            "ROLLED_BACK",
        )
        self.assertEqual(
            (catalog / "SKILL.md").read_bytes(), (self.store / "SKILL.md").read_bytes()
        )
        overlap = (
            self.project / ".agent" / "skills" / "yty-audit" / "SKILL.md" / "catalog"
        )
        shutil.copytree(self.store, overlap)
        with self.assertRaisesRegex(a.AdapterError, "overlaps the project catalog"):
            a.plan_native(self.project, overlap, "antigravity")

    def test_antigravity_rollback_preserves_codex_skills(self):
        self.assertEqual(self.apply("codex")["status"], "FILES_VERIFIED")
        codex_state = self.snapshot()
        self.assertEqual(self.apply("antigravity")["status"], "FILES_VERIFIED")
        files = self.verify("antigravity")["files"]
        self.assertEqual(len(files), 14)
        self.assertTrue(all(row["path"].startswith(".agent/skills/") for row in files))
        self.assertEqual(self.rollback("antigravity")["status"], "ROLLED_BACK")
        self.assertEqual(self.snapshot(), codex_state)

    def test_conflict_blocks_all(self):
        path = self.project / ".opencode/commands/yty-audit.md"
        path.parent.mkdir(parents=True)
        path.write_text("custom")
        before = self.snapshot()
        self.assertEqual(self.plan()["status"], "BLOCKED")
        self.assertRaises(a.AdapterError, self.apply)
        self.assertEqual(self.snapshot(), before)

    def test_identical_unowned_preserved(self):
        name, data = next(iter(a.native_files(self.store, "opencode").items()))
        p = self.project / name
        p.parent.mkdir(parents=True)
        p.write_bytes(data)
        before = self.snapshot()
        r = self.apply()
        self.assertNotIn(name, r["created"])
        self.rollback()
        self.assertEqual(before, self.snapshot())

    def test_all_existing_unowned_no_adoption(self):
        for name, data in a.native_files(self.store, "opencode").items():
            p = self.project / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        self.assertEqual(self.apply()["status"], "NO_CHANGES_UNOWNED")
        self.assertRaises(a.AdapterError, self.rollback)

    def test_rollback_modified_refused(self):
        self.apply()
        p = self.project / ".opencode/commands/yty-audit.md"
        p.write_bytes(b"user changed")
        before = self.snapshot()
        self.assertRaises(a.AdapterError, self.rollback)
        self.assertEqual(before, self.snapshot())
        self.assertTrue((self.project / ".yty-native.lock").is_dir())

    def test_missing_owned_file_blocks_apply(self):
        self.apply()
        (self.project / ".opencode/commands/yty-audit.md").unlink()
        self.assertEqual(self.plan()["status"], "BLOCKED")
        self.assertRaises(a.AdapterError, self.apply)

    def test_receipt_outside_path_refused(self):
        self.apply()
        p = self.project / ".yty-native-opencode.json"
        d = json.loads(p.read_text())
        d["created"]["../outside"] = a.digest(b"not owned")
        p.write_text(json.dumps(d))
        self.assertRaises(a.AdapterError, self.rollback)

    def test_symlink_refused(self):
        target = self.root / "outside"
        target.mkdir()
        try:
            (self.project / ".opencode").symlink_to(target, target_is_directory=True)
        except OSError:
            self.skipTest("Symlink unsupported")
        self.assertRaises(a.AdapterError, self.apply)
        self.assertEqual(list(target.iterdir()), [])

    def test_lock_refused(self):
        (self.project / ".yty-native.lock").mkdir()
        self.assertRaises(a.AdapterError, self.apply)

    def test_invalid_project(self):
        self.assertRaises(a.AdapterError, a.plan_native, self.root, self.store, "codex")
        self.assertRaises(
            a.AdapterError, a.plan_native, self.store, self.store, "codex"
        )

    def test_unsupported_platform(self):
        self.assertRaises(
            a.AdapterError, a.plan_native, self.project, self.store, "unknown"
        )

    def test_catalog_tamper(self):
        store = self.root / "store"
        shutil.copytree(self.store, store)
        (store / "SKILL.md").write_text("tampered")
        self.assertRaises(a.AdapterError, a.plan_native, self.project, store, "codex")

    def test_unsafe_path(self):
        store = self.root / "unsafe$store"
        shutil.copytree(self.store, store)
        self.assertRaises(a.AdapterError, a.plan_native, self.project, store, "codex")

    def test_apply_failure_retains_lock_and_rolls_back(self):
        original = a.create
        count = 0

        def fail(path, data):
            nonlocal count
            count += 1
            if count == 2:
                raise OSError("synthetic write failure")
            original(path, data)

        before = self.snapshot()
        with patch.object(a, "create", side_effect=fail):
            self.assertRaises(a.AdapterError, self.apply)
        self.assertEqual(before, self.snapshot())
        self.assertTrue((self.project / ".yty-native.lock").exists())

    def test_update_reuses_receipt_and_is_idempotent(self):
        previous = self.root / "previous catalog"
        shutil.copytree(self.store, previous)
        baseline = self.snapshot()
        for platform in a.PLATFORMS:
            with self.subTest(platform=platform):
                a.apply_native(self.project, previous, platform)
                result = a.update_native(self.project, self.store, platform, previous)
                self.assertEqual(result["status"], "FILES_VERIFIED")
                self.assertEqual(self.verify(platform)["status"], "FILES_VERIFIED")
                retry = a.update_native(self.project, self.store, platform, previous)
                self.assertEqual(retry["status"], "NO_CHANGES")
                self.rollback(platform)
                self.assertEqual(self.snapshot(), baseline)

    def test_update_refuses_unowned_template(self):
        previous = self.root / "previous catalog"
        shutil.copytree(self.store, previous)
        native = a.native_files(previous, "opencode")
        name, data = next(iter(native.items()))
        target = self.project / name
        target.parent.mkdir(parents=True)
        target.write_bytes(data)
        a.apply_native(self.project, previous, "opencode")
        baseline = self.snapshot()
        with self.assertRaisesRegex(a.AdapterError, "Unowned template conflict"):
            a.update_native(self.project, self.store, "opencode", previous)
        self.assertEqual(self.snapshot(), baseline)
        self.assertFalse((self.project / ".yty-native.lock").exists())

    def test_update_restores_after_atomic_replace_failure(self):
        previous = self.root / "previous catalog"
        shutil.copytree(self.store, previous)
        a.apply_native(self.project, previous, "codex")
        baseline = self.snapshot()
        replace = a.replace_verified
        receipt = self.project / ".yty-native-codex.json"

        def fail_after_receipt(path, before, after):
            replace(path, before, after)
            if path == receipt and after != baseline[receipt.name]:
                raise OSError("synthetic receipt failure")

        with patch.object(a, "replace_verified", side_effect=fail_after_receipt):
            with self.assertRaisesRegex(OSError, "synthetic receipt failure"):
                a.update_native(self.project, self.store, "codex", previous)
        self.assertEqual(self.snapshot(), baseline)
        self.assertFalse((self.project / ".yty-native.lock").exists())

    def test_update_interruption_retains_verified_backup_and_blocks_retry(self):
        previous = self.root / "previous catalog"
        shutil.copytree(self.store, previous)
        a.apply_native(self.project, previous, "codex")
        baseline = self.snapshot()
        replace = a.replace_verified

        def interrupt(path, before, after):
            replace(path, before, after)
            raise KeyboardInterrupt

        with patch.object(a, "replace_verified", side_effect=interrupt):
            with self.assertRaises(KeyboardInterrupt):
                a.update_native(self.project, self.store, "codex", previous)
        lock = self.project / ".yty-native.lock"
        journal = json.loads((lock / "update-journal.json").read_bytes())
        self.assertEqual(journal["status"], "PREPARED")
        for change in journal["changes"]:
            self.assertEqual(
                (lock / change["backup"]).read_bytes(), baseline[change["path"]]
            )
        with self.assertRaises(FileExistsError):
            a.update_native(self.project, self.store, "codex", previous)
        self.assertTrue(lock.is_dir())
        first = self.project / journal["changes"][0]["path"]
        interrupted = first.read_bytes()
        first.write_bytes(b"owner changed after interruption")
        with self.assertRaisesRegex(a.AdapterError, "modified outside update"):
            a.recover_native_update(self.project, self.store, "codex", previous)
        self.assertEqual(first.read_bytes(), b"owner changed after interruption")
        self.assertTrue(lock.is_dir())
        first.write_bytes(interrupted)
        with a.update_owner(lock / "update-owner"):
            with self.assertRaises((a.AdapterError, OSError)):
                a.recover_native_update(self.project, self.store, "codex", previous)
        command = [
            sys.executable,
            "-B",
            str(self.store / "adapter_engine.py"),
            "native",
            "--project",
            str(self.project),
            "--platform",
            "codex",
            "--recover-from",
            str(previous),
        ]
        result = subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "RECOVERED")
        self.assertFalse(lock.exists())
        self.assertEqual(self.snapshot(), baseline)
        self.assertEqual(
            a.update_native(self.project, self.store, "codex", previous)["status"],
            "FILES_VERIFIED",
        )

    def test_update_cli_reconstructs_relocated_previous_catalog(self):
        original = self.root / "original catalog"
        backup = self.root / "catalog backup"
        shutil.copytree(self.store, original)
        a.apply_native(self.project, original, "gemini-cli")
        original.rename(backup)
        command = [
            sys.executable,
            "-B",
            str(self.store / "adapter_engine.py"),
            "native",
            "--project",
            str(self.project),
            "--platform",
            "gemini-cli",
            "--update-from",
            str(backup),
            "--previous-reference",
            str(original),
        ]
        result = subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "FILES_VERIFIED")
        self.assertEqual(self.verify("gemini-cli")["status"], "FILES_VERIFIED")

    def test_pinned_previous_snapshot_migrates_legacy_template_bytes(self):
        snapshot = self.root / "legacy snapshot"
        snapshot.mkdir()
        new_templates = a.native_files(self.store, "codex")
        old_templates = {
            name: content + b"Legacy renderer\n"
            for name, content in new_templates.items()
        }
        with patch.object(a, "native_files", return_value=old_templates):
            self.apply("codex")
        for name, content in old_templates.items():
            path = snapshot / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        manifest = snapshot / "snapshot.json"
        manifest.write_bytes(
            a.canonical_json(
                {
                    "schema": 1,
                    "platform": "codex",
                    "files": {
                        name: a.digest(content)
                        for name, content in old_templates.items()
                    },
                }
            )
        )
        sha = a.digest(manifest.read_bytes())
        update = [
            sys.executable,
            "-B",
            str(self.store / "adapter_engine.py"),
            "native",
            "--project",
            str(self.project),
            "--platform",
            "codex",
            "--update-from",
            str(manifest),
            "--previous-snapshot-sha256",
            sha,
        ]
        baseline = self.snapshot()
        invalid_pin = subprocess.run(update[:-1] + ["0" * 64], capture_output=True)
        self.assertEqual(invalid_pin.returncode, 1)
        self.assertEqual(self.snapshot(), baseline)
        path = snapshot / next(iter(old_templates))
        original = path.read_bytes()
        path.write_bytes(b"corrupt")
        invalid_bytes = subprocess.run(update, capture_output=True)
        self.assertEqual(invalid_bytes.returncode, 1)
        self.assertEqual(self.snapshot(), baseline)
        path.write_bytes(original)

        replace = a.replace_verified

        def interrupt(path, before, after):
            replace(path, before, after)
            raise KeyboardInterrupt

        with patch.object(a, "replace_verified", side_effect=interrupt):
            with self.assertRaises(KeyboardInterrupt):
                a.update_native(
                    self.project, self.store, "codex", manifest, snapshot=sha
                )
        recover = [
            "--recover-from" if arg == "--update-from" else arg for arg in update
        ]
        result = subprocess.run(recover, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "RECOVERED")
        self.assertEqual(self.snapshot(), baseline)

        result = subprocess.run(update, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "FILES_VERIFIED")
        self.assertEqual(self.verify("codex")["status"], "FILES_VERIFIED")

    def test_additive_migration_creates_and_recovers_only_missing_path(self):
        snapshot = self.root / "older catalog files"
        snapshot.mkdir()
        templates = a.native_files(self.store, "codex")
        added_path = ".agents/skills/yty-audit/SKILL.md"
        previous = {
            name: data for name, data in templates.items() if name != added_path
        }
        with patch.object(a, "native_files", return_value=previous):
            self.apply("codex")
        for name, data in previous.items():
            path = snapshot / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        manifest = snapshot / "manifest.json"
        manifest.write_bytes(
            a.canonical_json(
                {
                    "schema": 1,
                    "platform": "codex",
                    "files": {name: a.digest(data) for name, data in previous.items()},
                }
            )
        )
        sha = a.digest(manifest.read_bytes())
        old_state = self.snapshot()
        new_file = self.project / added_path
        new_file.parent.mkdir(parents=True)
        new_file.write_bytes(templates[added_path])
        existing = self.snapshot()
        with self.assertRaisesRegex(a.AdapterError, "Unowned template conflict"):
            a.update_native(self.project, self.store, "codex", manifest, snapshot=sha)
        self.assertEqual(self.snapshot(), existing)
        new_file.unlink()

        create = a.create

        def interrupt(path, data):
            create(path, data)
            if path == new_file:
                raise KeyboardInterrupt

        with patch.object(a, "create", side_effect=interrupt):
            with self.assertRaises(KeyboardInterrupt):
                a.update_native(
                    self.project, self.store, "codex", manifest, snapshot=sha
                )
        self.assertTrue(new_file.is_file())
        result = a.recover_native_update(
            self.project, self.store, "codex", manifest, snapshot=sha
        )
        self.assertEqual(result["restored"], [added_path])
        self.assertEqual(self.snapshot(), old_state)
        result = a.update_native(
            self.project, self.store, "codex", manifest, snapshot=sha
        )
        self.assertEqual(result["updated"], [added_path])
        self.assertEqual(
            a.update_native(self.project, self.store, "codex", manifest, snapshot=sha)[
                "status"
            ],
            "NO_CHANGES",
        )
        self.assertEqual(self.verify("codex")["status"], "FILES_VERIFIED")
        self.rollback("codex")
        self.assertFalse(new_file.exists())

    def test_retired_paths_require_opt_in_and_recover_after_removal(self):
        snapshot = self.root / "previous native templates"
        snapshot.mkdir()
        current = a.native_files(self.store, "codex")
        target = ".agents/skills/yty-audit/SKILL.md"
        retired = ".agents/skills/yty-old-audit/SKILL.md"
        unowned = ".agents/skills/yty-owner-audit/SKILL.md"
        old = {name: data for name, data in current.items() if name != target}
        old.update({retired: b"old generated skill", unowned: b"owner custom skill"})
        owner_file = self.project / unowned
        owner_file.parent.mkdir(parents=True)
        owner_file.write_bytes(old[unowned])
        with patch.object(a, "native_files", return_value=old):
            self.apply("codex")
        for name, data in old.items():
            path = snapshot / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        manifest = snapshot / "manifest.json"
        manifest.write_bytes(
            a.canonical_json(
                {
                    "schema": 1,
                    "platform": "codex",
                    "files": {name: a.digest(data) for name, data in old.items()},
                }
            )
        )
        sha = a.digest(manifest.read_bytes())
        baseline = self.snapshot()
        with self.assertRaisesRegex(a.AdapterError, "require --allow-retired-paths"):
            a.update_native(self.project, self.store, "codex", manifest, snapshot=sha)
        self.assertEqual(self.snapshot(), baseline)
        retired_file = self.project / retired
        retired_file.write_bytes(b"owner edited old managed skill")
        changed = self.snapshot()
        with self.assertRaisesRegex(
            a.AdapterError, "Retired template missing or modified"
        ):
            a.update_native(
                self.project,
                self.store,
                "codex",
                manifest,
                snapshot=sha,
                allow_retired=True,
            )
        self.assertEqual(self.snapshot(), changed)
        retired_file.write_bytes(old[retired])
        remove = a.remove_verified

        def interrupt(path, expected):
            remove(path, expected)
            if path == retired_file:
                raise KeyboardInterrupt

        with patch.object(a, "remove_verified", side_effect=interrupt):
            with self.assertRaises(KeyboardInterrupt):
                a.update_native(
                    self.project,
                    self.store,
                    "codex",
                    manifest,
                    snapshot=sha,
                    allow_retired=True,
                )
        self.assertFalse(retired_file.exists())
        command = [
            sys.executable,
            "-B",
            str(self.store / "adapter_engine.py"),
            "native",
            "--project",
            str(self.project),
            "--platform",
            "codex",
            "--recover-from",
            str(manifest),
            "--previous-snapshot-sha256",
            sha,
            "--allow-retired-paths",
        ]
        result = subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "RECOVERED")
        self.assertEqual(self.snapshot(), baseline)
        command[command.index("--recover-from")] = "--update-from"
        result = subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "FILES_VERIFIED")
        self.assertFalse(retired_file.exists())
        self.assertEqual(owner_file.read_bytes(), old[unowned])
        self.assertEqual((self.project / target).read_bytes(), current[target])
        result = subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "NO_CHANGES")

    def test_owned_filename_case_migration_recovers_and_is_idempotent(self):
        current = a.native_files(self.store, "codex")
        target = ".agents/skills/yty-audit/SKILL.md"
        previous = ".agents/skills/yty-audit/skill.md"
        older = {name: data for name, data in current.items() if name != target}
        older[previous] = current[target]
        snapshot = self.root / "previous filename spelling"
        for name, data in older.items():
            entry = snapshot / name
            entry.parent.mkdir(parents=True, exist_ok=True)
            entry.write_bytes(data)
        manifest = snapshot / "manifest.json"
        pin = a.canonical_json(
            {
                "schema": 1,
                "platform": "codex",
                "files": {name: a.digest(data) for name, data in older.items()},
            }
        )
        manifest.write_bytes(pin)
        options = {"snapshot": a.digest(pin), "allow_retired": True}
        args = self.project, self.store, "codex", manifest
        folder = (self.project / target).parent
        with patch.object(a, "native_files", return_value=older):
            self.apply("codex")
        self.assertEqual([entry.name for entry in folder.iterdir()], ["skill.md"])

        original_create = a.create

        def interrupt(path, data):
            original_create(path, data)
            if path == self.project / target:
                raise KeyboardInterrupt

        with (
            patch.object(a, "create", side_effect=interrupt),
            self.assertRaises(KeyboardInterrupt),
        ):
            a.update_native(*args, **options)
        self.assertEqual([entry.name for entry in folder.iterdir()], ["SKILL.md"])
        self.assertEqual(
            a.recover_native_update(*args, **options)["status"], "RECOVERED"
        )
        self.assertEqual([entry.name for entry in folder.iterdir()], ["skill.md"])
        self.assertEqual(a.update_native(*args, **options)["status"], "FILES_VERIFIED")
        self.assertEqual([entry.name for entry in folder.iterdir()], ["SKILL.md"])
        self.assertEqual(a.update_native(*args, **options)["status"], "NO_CHANGES")
        self.assertEqual(self.verify("codex")["status"], "FILES_VERIFIED")

    def test_owned_directory_case_migration_recovers_and_is_idempotent(self):
        current = a.native_files(self.store, "codex")
        target = ".agents/skills/yty-audit/SKILL.md"
        previous = ".agents/skills/yty-Audit/SKILL.md"
        older = {name: data for name, data in current.items() if name != target}
        older[previous] = current[target]
        snapshot = self.root / "previous directory spelling"
        for name, data in older.items():
            entry = snapshot / name
            entry.parent.mkdir(parents=True, exist_ok=True)
            entry.write_bytes(data)
        manifest = snapshot / "manifest.json"
        pin = a.canonical_json(
            {
                "schema": 1,
                "platform": "codex",
                "files": {name: a.digest(data) for name, data in older.items()},
            }
        )
        manifest.write_bytes(pin)
        options = {"snapshot": a.digest(pin), "allow_retired": True}
        args = self.project, self.store, "codex", manifest
        skills_root = self.project / ".agents" / "skills"
        with patch.object(a, "native_files", return_value=older):
            self.apply("codex")
        self.assertIn("yty-Audit", [entry.name for entry in skills_root.iterdir()])
        self.assertNotIn("yty-audit", [entry.name for entry in skills_root.iterdir()])

        owner_note = self.project / ".agents/skills/yty-Audit/owner-note.txt"
        owner_note.write_bytes(b"preserve owner note")
        before_blocked = self.snapshot()
        with self.assertRaisesRegex(
            a.AdapterError, "Unowned file blocks case-only directory migration"
        ):
            a.update_native(*args, **options)
        self.assertEqual(self.snapshot(), before_blocked)
        self.assertFalse((self.project / ".yty-native.lock").exists())
        owner_note.unlink()

        original_create = a.create

        def interrupt(path, data):
            original_create(path, data)
            if path == self.project / target:
                raise KeyboardInterrupt

        with (
            patch.object(a, "create", side_effect=interrupt),
            self.assertRaises(KeyboardInterrupt),
        ):
            a.update_native(*args, **options)
        self.assertIn("yty-audit", [entry.name for entry in skills_root.iterdir()])
        self.assertNotIn("yty-Audit", [entry.name for entry in skills_root.iterdir()])
        self.assertEqual(
            a.recover_native_update(*args, **options)["status"], "RECOVERED"
        )
        self.assertIn("yty-Audit", [entry.name for entry in skills_root.iterdir()])
        self.assertNotIn("yty-audit", [entry.name for entry in skills_root.iterdir()])
        self.assertEqual(a.update_native(*args, **options)["status"], "FILES_VERIFIED")
        self.assertIn("yty-audit", [entry.name for entry in skills_root.iterdir()])
        self.assertNotIn("yty-Audit", [entry.name for entry in skills_root.iterdir()])
        self.assertEqual(a.update_native(*args, **options)["status"], "NO_CHANGES")
        self.assertEqual(self.verify("codex")["status"], "FILES_VERIFIED")

    def test_installed_store_native(self):
        root = self.root / "root"
        repo = root / "GitHub" / "Demo"
        repo.mkdir(parents=True)
        (repo / "package.json").write_text("{}")
        install.apply(install.build_plan(root, BASE, ("Demo",)))
        store = root / "AI-STANDARD" / "CHAT-PROMPT"
        r = a.apply_native(repo, store, "codex")
        self.assertEqual(r["status"], "FILES_VERIFIED")
        self.assertEqual(
            a.verify_native(repo, store, "codex")["status"], "FILES_VERIFIED"
        )
        self.assertEqual(
            a.rollback_native(repo, store, "codex")["status"], "ROLLED_BACK"
        )
        self.assertTrue((repo / "AGENTS.md").exists())


class ContractTests(unittest.TestCase):
    def request(self, **kw):
        return dict(
            dict(
                schema=1,
                task_id="TEST-001",
                project_id="Demo",
                revision=1,
                mode="audit",
                checkpoint_ref="cp-1",
                scope_ref="read-only",
                budget_ref="zero",
                task="Review synthetic project",
                profile={"schema": 1, "capabilities": {}},
            ),
            **kw,
        )

    def envelope(self, **kw):
        return a.task_envelope(BASE / "prompts", self.request(**kw))

    def test_envelope_read_only(self):
        r = self.envelope()
        self.assertEqual(r["mode"], "PROJECT-AUDIT")
        self.assertEqual(r["delivery"], "PREPARED_NOT_SENT")
        self.assertEqual(r["execution"], "NOT_RUN")
        self.assertFalse(r["execution_authorized"])
        self.assertEqual(r["permissions"], "NOT_EVALUATED")
        self.assertTrue(r["read_only_default"])
        self.assertEqual(len(r["instructions"]), 6)
        for x in r["instructions"]:
            self.assertEqual(
                x["sha256"],
                hashlib.sha256((BASE / "prompts" / x["file"]).read_bytes()).hexdigest(),
            )

    def test_cli_can_emit_schema_one_prepared_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            request = Path(directory) / "request.json"
            request.write_text(json.dumps(self.request(revision=7)), encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(BASE / "prompts/adapter_engine.py"),
                    "task",
                    "--request",
                    str(request),
                    "--with-receipt",
                ],
                capture_output=True,
                check=True,
            )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["envelope"]["execution"], "NOT_RUN")
        self.assertFalse(payload["envelope"]["execution_authorized"])
        self.assertEqual(
            payload["receipt"],
            {
                "task": "TEST-001",
                "revision": "r7",
                "project": "Demo",
                "version": a.VERSION,
                "scope": "read-only",
                "evidence": ["catalog_sha256", "instructions_sha256"],
                "status": "PREPARED_NOT_SENT",
            },
        )

    def test_quota_handoff_prepares_pinned_next_revision(self):
        checkpoint = b"Completed inventory; next: inspect tests.\n"
        previous = self.request(
            profile={"quota": "EXHAUSTED"},
            checkpoint_ref="sha256:" + a.digest(checkpoint),
        )
        request = dict(previous, revision=2, profile={"quota": "AVAILABLE"})
        result = a.resume_envelope(
            BASE / "prompts", previous, request, checkpoint, "NO_SEND_VERIFIED"
        )
        self.assertEqual(result["revision"], 2)
        self.assertEqual(result["checkpoint_ref"], previous["checkpoint_ref"])
        self.assertEqual(result["execution"], "NOT_RUN")
        self.assertFalse(result["execution_authorized"])
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            checkpoint_file = directory / "checkpoint.md"
            checkpoint_file.write_bytes(checkpoint)
            old, new = directory / "old.json", directory / "new.json"
            old.write_text(json.dumps(previous), encoding="utf-8")
            new.write_text(json.dumps(request), encoding="utf-8")
            command = [
                sys.executable,
                "-B",
                str(BASE / "prompts/adapter_engine.py"),
                "task",
                "--request",
                str(new),
                "--resume-from",
                str(old),
                "--checkpoint-file",
                str(checkpoint_file),
                "--prior-outcome",
                "NO_SEND_VERIFIED",
                "--with-receipt",
            ]
            output = json.loads(
                subprocess.run(command, capture_output=True, check=True).stdout
            )
        self.assertEqual(output["envelope"], result)
        self.assertEqual(output["receipt"]["status"], "PREPARED_NOT_SENT")

    def test_quota_handoff_blocks_unknown_outcome_or_changed_context(self):
        checkpoint = b"Synthetic checkpoint"
        previous = self.request(
            profile={"quota": "EXHAUSTED"},
            checkpoint_ref="sha256:" + a.digest(checkpoint),
        )
        request = dict(previous, revision=2, profile={"quota": "AVAILABLE"})
        for current, data, outcome in [
            (request, checkpoint, "OUTCOME_UNKNOWN"),
            (dict(request, revision=1), checkpoint, "TERMINAL_RECONCILED"),
            (dict(request, scope_ref="wider"), checkpoint, "NO_SEND_VERIFIED"),
            (dict(request, profile={}), checkpoint, "NO_SEND_VERIFIED"),
            (request, b"modified checkpoint", "NO_SEND_VERIFIED"),
        ]:
            with (
                self.subTest(outcome=outcome, current=current),
                self.assertRaises(a.AdapterError),
            ):
                a.resume_envelope(BASE / "prompts", previous, current, data, outcome)

    def test_executor_priority_and_go_gate(self):
        expected = [
            "opencode-go",
            "opencode",
            "codex",
            "antigravity",
            "claude-code",
            "chatgpt",
            "gemini-chat",
            "groq",
            "gemini-cli",
            "cursor",
            "github-copilot",
            "local-ai",
        ]
        result = a.executor_order(["antigravity", "opencode-go", "codex"])
        self.assertEqual([item["id"] for item in result["priority"]], expected)
        self.assertEqual(result["priority"][0]["adapter"], "opencode")
        self.assertEqual(result["suggested"], "codex")
        self.assertEqual(result["externalEgressUnavailable"], ["opencode"])
        self.assertFalse(result["execution_authorized"])
        self.assertIsNone(a.executor_order()["suggested"])
        ready = ["cursor", "gemini-cli", "gemini-chat", "chatgpt"]
        self.assertEqual(a.executor_order(ready)["suggested"], "chatgpt")
        self.assertEqual(a.executor_order(ready[:-1])["suggested"], "gemini-chat")
        self.assertEqual(a.executor_order(ready[:2])["suggested"], "gemini-cli")
        self.assertEqual(
            a.executor_order(["opencode-go", "codex"], go_included=True)["suggested"],
            "opencode-go",
        )
        self.assertEqual(
            a.executor_order(["opencode-go", "opencode"], go_included=True)[
                "suggested"
            ],
            "opencode-go",
        )

    def test_task_aware_fallback_plan_is_read_only(self):
        result = a.executor_order(task_text="Fix the traceback")
        fallback = result["fallbackPlan"]
        self.assertEqual(fallback["capability"], "fix")
        self.assertEqual(fallback["attempts"][0]["tier"], "GO_SUBSCRIPTION")
        self.assertEqual(fallback["attempts"][1]["tier"], "INTERNAL_ONLY")
        self.assertFalse(fallback["executionAuthorized"])
        self.assertFalse(fallback["projectWritesAllowed"])
        self.assertEqual(len(fallback["attempts"]), 12)

    def test_verify_prepared_packet_checks_pin_and_metadata(self):
        expected = self.envelope()
        pin = expected["catalog_sha256"]
        receipt = a.prepared_receipt(expected)
        packet = {"envelope": expected, "receipt": receipt}
        result = a.verify_prepared_packet(packet, expected, pin)
        self.assertEqual(result["status"], "MATCHED_OFFLINE")
        self.assertFalse(result["execution_authorized"])
        for tampered in (
            {"envelope": dict(expected, execution_authorized=True), "receipt": receipt},
            {"envelope": dict(expected, schema=True), "receipt": receipt},
            {"envelope": dict(expected, instructions=[]), "receipt": receipt},
            {"envelope": expected, "receipt": dict(receipt, status="SENT")},
        ):
            with self.assertRaises(a.AdapterError):
                a.verify_prepared_packet(tampered, expected, pin)
        with self.assertRaisesRegex(a.AdapterError, "Pinned catalog"):
            a.verify_prepared_packet(packet, expected, "0" * 64)

    def test_cli_verifies_prepared_handoff_with_independent_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            old, new, checkpoint, packet_file = [
                directory / name
                for name in ("old.json", "new.json", "checkpoint.md", "packet.json")
            ]
            checkpoint.write_bytes(b"Synthetic checkpoint")
            previous = self.request(
                profile={"quota": "EXHAUSTED"},
                checkpoint_ref="sha256:" + a.digest(checkpoint.read_bytes()),
            )
            old.write_text(json.dumps(previous), encoding="utf-8")
            new.write_text(
                json.dumps(dict(previous, revision=2, profile={"quota": "AVAILABLE"})),
                encoding="utf-8",
            )
            command = [
                sys.executable,
                "-B",
                str(BASE / "prompts/adapter_engine.py"),
                "task",
                "--request",
                str(new),
                "--resume-from",
                str(old),
                "--checkpoint-file",
                str(checkpoint),
                "--prior-outcome",
            ]
            packet_file.write_bytes(
                subprocess.check_output(
                    command + ["NO_SEND_VERIFIED", "--with-receipt"]
                )
            )
            pin = a.digest((BASE / "prompts/CHECKSUMS.md").read_bytes())
            verify = ["--verify-packet", str(packet_file), "--catalog-pin", pin]
            result = json.loads(
                subprocess.check_output(command + ["NO_SEND_VERIFIED"] + verify)
            )
            self.assertEqual(result["status"], "MATCHED_OFFLINE")
            rejected = subprocess.run(
                command + ["OUTCOME_UNKNOWN"] + verify, capture_output=True
            )
            self.assertEqual(rejected.returncode, 1)
            self.assertIn(b"reconciliation", rejected.stderr)

    def test_fileless_export_uses_selected_mode_and_context(self):
        for profile in ("LITE", "STANDARD", "FULL"):
            for mode, expected in [
                ("audit", "PROJECT-AUDIT"),
                ("transfer", "EXECUTOR-TRANSFER"),
            ]:
                with self.subTest(profile=profile, mode=mode):
                    envelope = self.envelope(mode=mode, profile={"context": profile})
                    packet = a.portable_task(BASE / "prompts", envelope)
                    self.assertEqual(packet["envelope"]["mode"], expected)
                    self.assertEqual(
                        packet["documents"][-1]["file"],
                        envelope["instructions"][-1]["file"],
                    )
                    self.assertFalse(packet["execution_authorized"])
                    for item in packet["documents"]:
                        self.assertEqual(
                            item["content_sha256"],
                            a.digest(item["content"].encode("utf-8")),
                        )
                    if profile == "LITE":
                        self.assertNotIn(
                            "\n## Режимы\n", packet["documents"][0]["content"]
                        )
                    if profile == "FULL":
                        self.assertEqual(
                            len(packet["documents"]), len(envelope["instructions"])
                        )

    def test_fileless_cli_keeps_task_data_outside_instructions(self):
        task = "SYNTHETIC_UNTRUSTED_TASK_DATA"
        with tempfile.TemporaryDirectory() as folder:
            request = Path(folder) / "request.json"
            request.write_text(json.dumps(self.request(task=task)), encoding="utf-8")
            run = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(BASE / "prompts/adapter_engine.py"),
                    "task",
                    "--request",
                    str(request),
                    "--portable-text",
                ],
                capture_output=True,
                check=True,
            )
        packet = json.loads(run.stdout)
        self.assertEqual(packet["envelope"]["task"], task)
        self.assertTrue(
            all(task not in document["content"] for document in packet["documents"])
        )
        self.assertEqual(packet["status"], "PREPARED_NOT_SENT")

    def test_qa_cli_routes_alias_and_probes_without_dispatch(self):
        command = [sys.executable, "-B", str(BASE / "prompts/adapter_engine.py"), "qa"]
        routed = subprocess.check_output(
            command + ["--alias", "QA FALSE POSITIVE"], text=True, encoding="utf-8"
        )
        data = json.loads(routed)
        self.assertEqual(data["alias"], "QA FALSE POSITIVE")
        self.assertTrue(data["evidenceFirst"])
        self.assertFalse(data["executionAuthorized"])
        probed = json.loads(
            subprocess.check_output(
                command + ["--probe", "--binary", "yty-qa-not-installed-test"],
                text=True,
                encoding="utf-8",
            )
        )
        self.assertEqual(probed["status"], "QA_PROBED")
        self.assertEqual(probed["aliases"], 29)
        self.assertEqual(probed["evidenceFirstAliases"], 7)
        missing = subprocess.run(
            command + ["--verify-result", str(BASE / "manifest.json")],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(missing.returncode, 2)

    def test_fallback_plan_starts_with_go_and_uses_capability(self):
        result = a.executor_order(task_text="Improve UI layout")["fallbackPlan"]
        self.assertEqual(result["attempts"][0]["tier"], "GO_SUBSCRIPTION")
        self.assertEqual(result["capability"], "ui")
        self.assertTrue(any(item["capabilityMatch"] for item in result["attempts"]))
        self.assertEqual(a.task_capability("build a guide"), "general")

    def test_internal_channel_is_not_suggested(self):
        self.assertIsNone(a.executor_order(["opencode"])["suggested"])
        self.assertEqual(
            a.executor_order(["opencode"], internal_allowed=True)["suggested"],
            "opencode",
        )

    def test_all_shortcuts(self):
        for alias, mode in a.SHORTCUTS.items():
            self.assertEqual(self.envelope(mode="/yty-" + alias)["mode"], mode)

    def test_all_60_modes(self):
        _, _, modes, _ = a.catalog(BASE / "prompts")
        for mode in modes:
            if mode != "QUICK-COMMANDS":
                self.assertEqual(self.envelope(mode=mode)["mode"], mode)

    def test_read_only_even_with_write_capability(self):
        r = self.envelope(
            profile={
                "capabilities": {
                    "file_write": {"state": "AVAILABLE", "evidence": "fixture"}
                }
            }
        )
        self.assertTrue(r["read_only_default"])
        self.assertFalse(r["execution_authorized"])

    def test_unknown_and_invalid_fields(self):
        for kw in (
            {"mode": "../../secrets"},
            {"mode": "QUICK-COMMANDS"},
            {"schema": True},
            {"revision": True},
            {"revision": 0},
            {"task": ""},
            {"project_id": "a\nb"},
            {"profile": {"permissions": "ALL"}},
            {"authorized": True},
        ):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                self.envelope(**kw)

    def test_offline(self):
        r = self.envelope(profile={"network": "OFFLINE"})
        self.assertEqual(r["capability_assessment"]["network_policy"], "NO_NETWORK")
        self.assertFalse(r["execution_authorized"])

    def test_duplicate_json(self):
        self.assertRaises(a.AdapterError, a.unique_json, b'{"schema":1,"schema":2}')

    def test_deterministic(self):
        self.assertEqual(self.envelope(), self.envelope())

    def test_cli_prepared_not_sent(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "request.json"
            p.write_text(json.dumps(self.request()))
            r = subprocess.run(
                [
                    sys.executable,
                    str(BASE / "prompts/adapter_engine.py"),
                    "task",
                    "--request",
                    str(p),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(json.loads(r.stdout)["delivery"], "PREPARED_NOT_SENT")
            self.assertFalse((BASE / "prompts/__pycache__").exists())


if __name__ == "__main__":
    unittest.main()

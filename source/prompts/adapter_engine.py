#!/usr/bin/env python3
"""Offline project-local native instruction adapters and unsubmitted task envelopes."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from contextlib import ExitStack, contextmanager
from pathlib import Path

sys.dont_write_bytecode = True
import capability_engine
import reliability_engine

VERSION = "4.2.1"
MAX_BYTES = 4 * 1024 * 1024
SKILL_FOLDERS = {
    "claude-code": ".claude/skills",
    "codex": ".agents/skills",
    "antigravity": ".agent/skills",
    "cursor": ".cursor/skills",
    "github-copilot": ".github/skills",
}
PLATFORMS = (
    "opencode",
    "claude-code",
    "codex",
    "gemini-cli",
    "cursor",
    "github-copilot",
    "antigravity",
)
# OpenCode Free is an internal channel only: external POST is refused by the
# provider. OpenCode Go is the first externally usable executor.
INTERNAL_ONLY_EXECUTORS = ("opencode",)
EXECUTOR_ORDER = (
    ("opencode-go", "opencode"),
    ("opencode", "opencode"),
    ("codex", "codex"),
    ("antigravity", "antigravity"),
    ("claude-code", "claude-code"),
    ("chatgpt", "inline"),
    ("gemini-chat", "inline"),
    ("groq", "inline"),
    ("gemini-cli", "gemini-cli"),
    ("cursor", "cursor"),
    ("github-copilot", "github-copilot"),
    ("local-ai", "inline"),
)
SHORTCUTS = {
    "autopilot": "AUTOPILOT",
    "audit": "PROJECT-AUDIT",
    "fix": "AUTO-REPAIR",
    "improve": "INNOVATE",
    "innovation": "INNOVATE",
    "test": "END-TO-END-QA",
    "security": "SECURITY",
    "release": "RELEASE",
    "transfer": "EXECUTOR-TRANSFER",
    "resume": "AUTOPILOT",
    "multi-agent": "MULTI-AGENT",
    "update": "AUTO-UPGRADE",
    "status": "PRODUCT-READINESS",
}
READ_ONLY = {
    "PROJECT-AUDIT",
    "PRODUCT-READINESS",
    "CODE-REVIEW",
    "INDEPENDENT-VERIFICATION",
    "SECURITY",
    "DEEP-RESEARCH",
    "TECHNOLOGY-WATCH",
}
CORE = (
    "SKILL.md",
    "COMMON_RULES.md",
    "PROMPT_ROUTER.md",
    "CAPABILITY_ENGINE.md",
    "YTY_MASTER_AI_PROJECT_PROTOCOL.md",
)


class AdapterError(ValueError):
    pass


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def guard(path):
    if path.anchor and not path.is_absolute():
        raise AdapterError("Drive-relative or rooted path refused")
    # Reject ambiguous Windows path syntax on every platform. Root drive is exempt.
    if str(path).startswith(("\\\\?\\", "\\\\.\\")):
        raise AdapterError("Device path refused")
    for component in path.parts[1:] if path.anchor else path.parts:
        if (
            component in (".", "..")
            or any(ord(c) < 32 or c in ':<>|?*"' for c in component)
            or component.endswith((" ", "."))
            or re.fullmatch(
                r"(?i)(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?", component
            )
        ):
            raise AdapterError("Unsafe path component")

    for p in (*reversed(path.parents), path):
        if os.path.lexists(p):
            s = p.lstat()
            if stat.S_ISLNK(s.st_mode) or getattr(s, "st_file_attributes", 0) & 0x400:
                raise AdapterError(f"Link/reparse point refused: {p}")
    return path


def absolute(path):
    return guard(Path(os.path.abspath(guard(Path(path)))))


def read(path):
    guard(path)
    if (
        not path.is_file()
        or path.stat().st_size > MAX_BYTES
        or path.stat().st_nlink != 1
    ):
        raise AdapterError(f"Not a regular bounded file: {path}")
    initial = path.lstat()
    fd = os.open(
        path,
        os.O_RDONLY
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
        | getattr(os, "O_BINARY", 0),
    )
    with os.fdopen(fd, "rb") as handle:
        actual = os.fstat(handle.fileno())
        if (
            not stat.S_ISREG(actual.st_mode)
            or actual.st_nlink != 1
            or (initial.st_dev, initial.st_ino) != (actual.st_dev, actual.st_ino)
        ):
            raise AdapterError("Unsafe file identity")
        data = handle.read(MAX_BYTES + 1)
        final = os.fstat(handle.fileno())
        if len(data) > MAX_BYTES or (
            actual.st_size,
            actual.st_mtime_ns,
            actual.st_ctime_ns,
        ) != (final.st_size, final.st_mtime_ns, final.st_ctime_ns):
            raise AdapterError("File changed during read or exceeds size limit")
        return data


def prior(path):
    return read(path) if os.path.lexists(path) else None


def canonical_json(obj):
    return (
        json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")


def unique_json(raw):
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise AdapterError(f"Duplicate JSON key: {k}")
            result[k] = v
        return result

    return json.loads(
        raw,
        object_pairs_hook=pairs,
        parse_constant=lambda v: (_ for _ in ()).throw(
            AdapterError("Invalid JSON constant")
        ),
    )


def catalog(store):
    """Verify supplied trusted catalog integrity, not publisher authenticity."""
    store = absolute(store)
    raw = read(store / "CHECKSUMS.md")
    if raw.splitlines()[0] != b"# CHECKSUMS v4.2.1":
        raise AdapterError("Catalog version mismatch")
    rows = re.findall(
        r"^\| `([A-Za-z0-9_]+\.(?:md|py))` \| `([0-9a-f]{64})` \|$",
        raw.decode("utf-8"),
        re.M,
    )
    hashes = dict(rows)
    if (
        len(rows) != 92
        or len(hashes) != 92
        or len({x.casefold() for x in hashes}) != 92
    ):
        raise AdapterError("Unexpected catalog checksum set")
    actual = {p.name for p in store.iterdir() if p.suffix in (".md", ".py")}
    if actual != set(hashes) | {"CHECKSUMS.md"} or not set(CORE) <= set(hashes):
        raise AdapterError("Catalog file set mismatch")
    for name, sha in hashes.items():
        if digest(read(store / name)) != sha:
            raise AdapterError(f"Catalog drift: {name}")
    modes = dict(
        (mode, name)
        for name, mode in re.findall(
            r"^\| `(\d\d_[^`]+\.md)` \| `([^`]+)` \|",
            read(store / "PROMPT_INDEX.md").decode("utf-8"),
            re.M,
        )
    )
    if (
        len(modes) != 61
        or not set(modes.values()) <= set(hashes)
        or not set(SHORTCUTS.values()) <= set(modes)
    ):
        raise AdapterError("Catalog routing mismatch")
    return store, hashes, modes, digest(raw)


def safe_store_text(store):
    s = store.as_posix()
    # Native prompt templates must not contain shell syntax or variable expansion from a path.
    if len(s) > 1024 or any(ord(c) < 32 or c in "`$!" for c in s):
        raise AdapterError("Unsafe store path for native templates")
    return s


def native_files(store, platform, *, reference_store=None):
    if platform not in PLATFORMS:
        raise AdapterError("Unsupported native platform; use text/file adapter")
    store, _, modes, _ = catalog(store)
    loc = safe_store_text(
        store if reference_store is None else absolute(reference_store)
    )
    files = {}
    base = (
        f"YTY UNIVERSAL — shared instructions at `{loc}`.\n"
        "Read SKILL.md, COMMON_RULES.md, PROMPT_ROUTER.md, CAPABILITY_ENGINE.md and "
        "YTY_MASTER_AI_PROJECT_PROTOCOL.md from that trusted catalog. Read the current project CURRENT/HANDOFF and scope. "
        "If inaccessible report NO_ACCESS, do not bypass sandbox. "
        "No instruction grants permissions. Audit/status/review are read-only unless corrections were explicitly authorized. "
        "No push, merge, publish, deploy, server/VPN/secrets changes or extra costs without approval. "
        "Never invent a tool result, delivery, or background execution. Preserve checkpoint and report evidence.\n"
    )

    def body(mode):
        return (
            base
            + f"Selected mode: {mode}. Read `{modes[mode]}` from the shared catalog before acting. "
            + ("Resume from verified checkpoint. " if mode == "AUTOPILOT" else "")
        )

    def skill(name, description, text):
        return f"---\nname: {name}\ndescription: {description}\n---\n\n{text}\n".encode(
            "utf-8"
        )

    # No model override, no shell interpolation, no privilege grants, no auto dispatch.
    if platform == "opencode":
        files[".opencode/skills/yty-universal/SKILL.md"] = skill(
            "yty-universal",
            "Use shared YTY instructions for an approved project task.",
            base,
        )
        files[".opencode/agents/yty-reviewer.md"] = (
            '---\ndescription: Review YTY project evidence without changes\nmode: subagent\npermissions:\n  - action: edit\n    resource: "*"\n    effect: deny\n  - action: shell\n    resource: "*"\n    effect: deny\n---\n\n'
            + body("PROJECT-AUDIT")
            + "\nRead-only review. Do not invoke other write or execution tools.\n"
        ).encode("utf-8")
        for name, mode in SHORTCUTS.items():
            files[f".opencode/commands/yty-{name}.md"] = (
                f"---\ndescription: YTY {name} workflow\n---\n\n"
                + body(mode)
                + "\nUse this command without arguments; give task details in a separate message.\n"
            ).encode("utf-8")
    elif platform == "gemini-cli":
        if "{{args}}" in loc or "@{" in loc:
            raise AdapterError("Unsafe Gemini command expansion in store path")
        for name, mode in SHORTCUTS.items():
            description = json.dumps(f"YTY {name} workflow")
            prompt = json.dumps(body(mode), ensure_ascii=False)
            files[f".gemini/commands/yty/{name}.toml"] = (
                f"description = {description}\nprompt = {prompt}\n"
            ).encode("utf-8")
    else:
        folder = SKILL_FOLDERS[platform]
        for name, mode in SHORTCUTS.items():
            files[f"{folder}/yty-{name}/SKILL.md"] = skill(
                "yty-" + name,
                f"Use YTY {name} workflow for the current approved task.",
                body(mode),
            )
        files[f"{folder}/yty-universal/SKILL.md"] = skill(
            "yty-universal",
            "Use the shared YTY prompt router for other approved task modes.",
            base,
        )
    return files


def project_paths(project, store, platform, *, reference_store=None):
    project, store = absolute(project), absolute(store)
    if (
        not project.is_dir()
        or project == Path(project.anchor)
        or project == store
        or store in project.parents
    ):
        raise AdapterError("Expected existing project root outside the catalog")
    if not any(
        (project / n).exists()
        for n in (
            ".git",
            "AGENTS.md",
            "CLAUDE.md",
            "SKILL.md",
            "package.json",
            "pyproject.toml",
            "Cargo.toml",
            "pubspec.yaml",
            "go.mod",
        )
    ) and not any(project.glob("*.sln")):
        raise AdapterError(
            "No known project marker; confirm exact project before using native adapter"
        )
    for n in (
        ".git",
        "AGENTS.md",
        "CLAUDE.md",
        "SKILL.md",
        "package.json",
        "pyproject.toml",
        "Cargo.toml",
        "pubspec.yaml",
        "go.mod",
    ):
        guard(project / n)
    files = native_files(store, platform, reference_store=reference_store)
    receipt = guard(project / f".yty-native-{platform}.json")
    lock = guard(project / ".yty-native.lock")
    for path in (receipt, lock, *(project / name for name in files)):
        if path == store or path in store.parents or store in path.parents:
            raise AdapterError("Native output overlaps the project catalog")
    return project, files, receipt, lock


def receipt_data(receipt, platform, files):
    raw = prior(receipt)
    if raw is None:
        return None
    return parse_receipt(raw, platform, files)


def parse_receipt(raw, platform, files):
    d = unique_json(raw)
    if (
        not isinstance(d, dict)
        or set(d) != {"schema", "platform", "status", "created"}
        or type(d["schema"]) is not int
        or d["schema"] != 1
        or d["platform"] != platform
        or d["status"] != "VERIFIED"
        or not isinstance(d["created"], dict)
    ):
        raise AdapterError("Receipt invalid or interrupted; manual recovery required")
    if any(n not in files or h != digest(files[n]) for n, h in d["created"].items()):
        raise AdapterError("Receipt drift; manual review required")
    return d


def plan_native(project, store, platform):
    project, files, receipt, lock = project_paths(project, store, platform)
    if os.path.lexists(lock):
        raise AdapterError("Native adapter locked; inspect prior run")
    state = receipt_data(receipt, platform, files)
    rows = []
    for n, b in files.items():
        old = prior(project / n)
        status = "CREATE" if old is None else "PRESENT" if old == b else "CONFLICT"
        if state and n in state["created"] and status != "PRESENT":
            status = "CONFLICT"
        rows.append({"path": n, "sha256": digest(b), "status": status})
    return {
        "schema": 1,
        "version": VERSION,
        "platform": platform,
        "project": str(project),
        "files": rows,
        "status": "BLOCKED"
        if any(r["status"] == "CONFLICT" for r in rows)
        else "PLAN_ONLY",
        "native_discovery": "NOT_RUN",
        "permissions": "NOT_EVALUATED",
        "delivery": "PREPARED_NOT_SENT",
    }


def create(path, data):
    guard(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    guard(path)
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def write_receipt(path, data):
    # Exclusive initial write. A failed/interrupted receipt is not silently adopted.
    create(path, canonical_json(data))


def apply_native(project, store, platform):
    plan = plan_native(project, store, platform)
    if plan["status"] == "BLOCKED":
        raise AdapterError("Conflicting file; nothing changed")
    project, files, receipt, lock = project_paths(project, store, platform)
    state = receipt_data(receipt, platform, files)
    todo = [r["path"] for r in plan["files"] if r["status"] == "CREATE"]
    if state:
        if todo:
            raise AdapterError(
                "Existing receipt with missing files; rollback/review before reinstall"
            )
        return dict(plan, status="NO_CHANGES")
    if not todo:
        return dict(plan, status="NO_CHANGES_UNOWNED")
    lock.mkdir()
    created = []
    receipt_written = False
    success = False
    try:
        for n, b in files.items():
            old = prior(project / n)
            if old != (None if n in todo else b):
                raise AdapterError("Concurrent modification")
        if os.path.lexists(receipt):
            raise AdapterError("Receipt appeared during apply")
        # Keep lock on an abrupt termination; recover manually rather than guessing ownership.
        for n in todo:
            create(project / n, files[n])
            created.append(n)
            if read(project / n) != files[n]:
                raise AdapterError("Write verification failed")
        write_receipt(
            receipt,
            {
                "schema": 1,
                "platform": platform,
                "status": "VERIFIED",
                "created": {n: digest(files[n]) for n in created},
            },
        )
        receipt_written = True
        if receipt_data(receipt, platform, files) is None:
            raise AdapterError("Receipt verification failed")
        success = True
        return dict(plan, status="FILES_VERIFIED", created=created)
    except Exception as e:
        failures = []
        for n in reversed(created):
            try:
                p = guard(project / n)
                if prior(p) != files[n]:
                    raise AdapterError("Changed file preserved")
                p.unlink()
            except Exception as exc:
                failures.append(f"{n}: {exc}")
        if receipt_written and not failures:
            try:
                receipt.unlink()
            except OSError as exc:
                failures.append(str(exc))
        # A partial exclusive file/receipt write may exist; keep lock for inspection.
        raise AdapterError(
            f"Apply failed: {e}; rollback issues: {failures}; inspect retained lock"
        ) from e
    finally:
        if success:
            lock.rmdir()


def replace_verified(path, expected, data):
    """Replace one owned regular file after checking its current contents."""
    if read(path) != expected:
        raise AdapterError(f"Concurrent modification: {path.name}")
    fd, temporary = tempfile.mkstemp(prefix=".yty-update-", dir=path.parent)
    temp = Path(temporary)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp, stat.S_IMODE(path.stat().st_mode))
        if read(path) != expected:
            raise AdapterError(f"Concurrent modification: {path.name}")
        os.replace(temp, path)
        if read(path) != data:
            raise AdapterError(f"Update readback failed: {path.name}")
    finally:
        temp.unlink(missing_ok=True)


@contextmanager
def update_owner(path):
    """The OS releases this lock if the updater process terminates."""
    if read(path) != b"1":
        raise AdapterError("Invalid native update owner marker")
    with path.open("r+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise AdapterError("Native update or recovery is still active") from error
        yield


def update_records(transaction):
    return [
        {
            "path": name,
            "backup": f"{index:03}.bak" if before is not None else None,
            "before_sha256": digest(before) if before is not None else None,
            "after_sha256": digest(after) if after is not None else None,
        }
        for index, (name, before, after) in enumerate(transaction)
    ]


RETIRED_TEMPLATE_PATTERNS = {
    **{
        platform: re.escape(folder) + r"/yty-[a-z0-9]+(?:-[a-z0-9]+)*/SKILL\.md"
        for platform, folder in SKILL_FOLDERS.items()
    },
    "opencode": r"\.opencode/(?:skills/yty-[a-z0-9]+(?:-[a-z0-9]+)*/SKILL\.md|commands/yty-[a-z0-9]+(?:-[a-z0-9]+)*\.md|agents/yty-reviewer\.md)",
    "gemini-cli": r"\.gemini/commands/yty/[a-z0-9]+(?:-[a-z0-9]+)*\.toml",
}


def case_rename_pairs(files, previous):
    """Recognize file or directory case-only changes within managed paths."""
    current = {name.casefold(): name for name in files}
    pairs = {}
    for old in previous.keys() - files.keys():
        new = current.get(old.casefold())
        if new is not None:
            if len(Path(old).parts) != len(Path(new).parts):
                raise AdapterError("Case-only migration path depth mismatch")
            pairs[old] = new
    return pairs


def case_dir_prefixes(source_name, target_name):
    """Return relative directory prefixes of source_name whose casing differs from target_name, deepest first."""
    source_parts, target_parts = (
        Path(source_name).parts[:-1],
        Path(target_name).parts[:-1],
    )
    diff_depths = [
        i
        for i, (a, b) in enumerate(zip(source_parts, target_parts, strict=True))
        if a != b
    ]
    if not diff_depths:
        return []
    shallowest = diff_depths[0]
    return [
        Path(*source_parts[: depth + 1])
        for depth in range(len(source_parts) - 1, shallowest - 1, -1)
    ]


def migration_prior(project, name, alias_info=None):
    """Look up the exact on-disk spelling across all relative path components."""
    path = project / name
    if not alias_info:
        return prior(path)
    guard(path)
    allowed_by_depth, _ = alias_info
    current = project
    for depth, part in enumerate(Path(name).parts):
        guard(current)
        if not current.is_dir():
            return None
        matches = [
            entry
            for entry in current.iterdir()
            if entry.name.casefold() == part.casefold()
        ]
        if len(matches) > 1 or any(
            entry.name not in allowed_by_depth[depth] for entry in matches
        ):
            raise AdapterError(f"Unrecognized case alias: {part}")
        if not matches or matches[0].name != part:
            return None
        current = matches[0]
    return read(current)


def migration_aliases(pairs):
    result = {}
    for old, new in pairs.items():
        allowed = tuple(
            frozenset((a, b))
            for a, b in zip(Path(old).parts, Path(new).parts, strict=True)
        )
        result[old] = (allowed, new)
        result[new] = (allowed, old)
    return result


def check_case_destination(project, name, alias_info):
    _, counterpart = alias_info
    for candidate in (name, counterpart):
        if migration_prior(project, candidate, alias_info) is not None:
            raise AdapterError(
                f"Case-only template destination occupied: {Path(name).name}"
            )
    old_parts, new_parts = Path(counterpart).parts, Path(name).parts
    current = project
    for old_part, new_part in zip(old_parts[:-1], new_parts[:-1], strict=True):
        guard(current)
        if not current.is_dir():
            break
        matches = [
            entry
            for entry in current.iterdir()
            if entry.name.casefold() == new_part.casefold()
        ]
        if old_part != new_part and any(entry.name == old_part for entry in matches):
            raise AdapterError(f"Case-only directory destination occupied: {old_part}")
        if not matches:
            break
        current = matches[0]


def check_case_directories_clear(project, pairs):
    migrated = set(pairs.keys())
    checked = set()
    for old, new in pairs.items():
        prefixes = case_dir_prefixes(old, new)
        if not prefixes:
            continue
        top = prefixes[-1]
        if top in checked:
            continue
        checked.add(top)
        folder = guard(project / top)
        if not folder.is_dir():
            continue
        for root_dir, dirs, filenames in os.walk(folder):
            root_path = guard(Path(root_dir))
            for d in dirs:
                guard(root_path / d)
            for fname in filenames:
                fpath = guard(root_path / fname)
                rel = fpath.relative_to(project).as_posix()
                if rel not in migrated:
                    raise AdapterError(
                        f"Unowned file blocks case-only directory migration: {rel}"
                    )
            if not dirs and not filenames:
                rel_dir = root_path.relative_to(project)
                if not any(rel_dir in Path(m).parents for m in migrated):
                    raise AdapterError(
                        f"Unowned directory blocks case-only directory migration: {rel_dir.as_posix()}"
                    )


def prune_case_dirs(project, removed_name, counterpart_name):
    for rel_dir in case_dir_prefixes(removed_name, counterpart_name):
        folder = guard(project / rel_dir)
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()


def previous_templates(
    project,
    platform,
    files,
    previous_store,
    previous_reference,
    snapshot,
    allow_retired,
):
    if snapshot is None:
        _, previous, _, _ = project_paths(
            project, previous_store, platform, reference_store=previous_reference
        )
    else:
        if previous_reference is not None:
            raise AdapterError(
                "Previous snapshot cannot be combined with a catalog reference"
            )
        expected_hash = snapshot
        if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash):
            raise AdapterError("Expected a pinned SHA-256 for the previous snapshot")
        manifest_path = absolute(previous_store)
        raw = read(manifest_path)
        if digest(raw) != expected_hash.lower():
            raise AdapterError("Previous snapshot manifest SHA-256 mismatch")
        manifest = unique_json(raw)
        if (
            not isinstance(manifest, dict)
            or set(manifest) != {"schema", "platform", "files"}
            or type(manifest["schema"]) is not int
            or manifest["schema"] != 1
            or manifest["platform"] != platform
            or not isinstance(manifest["files"], dict)
        ):
            raise AdapterError("Invalid previous snapshot manifest")
        if not manifest["files"] or len(manifest["files"]) > 100:
            raise AdapterError("Unexpected previous snapshot size")
        previous_names = manifest["files"]
        retired = previous_names.keys() - files.keys()
        if retired and not allow_retired:
            raise AdapterError(
                "Template removals or renames require --allow-retired-paths"
            )
        if len({name.casefold() for name in previous_names}) != len(previous_names):
            raise AdapterError("Ambiguous previous snapshot paths")
        pairs = case_rename_pairs(files, previous_names)
        if any(
            not re.fullmatch(RETIRED_TEMPLATE_PATTERNS[platform], pairs.get(name, name))
            for name in retired
        ):
            raise AdapterError("Retired path outside native template namespace")
        root = manifest_path.parent
        if root == project or root in project.parents or project in root.parents:
            raise AdapterError("Previous snapshot must be outside the project")
        previous = {}
        for name in manifest["files"]:
            data = read(root / name)
            if digest(data) != manifest["files"][name]:
                raise AdapterError(f"Previous snapshot file SHA-256 mismatch: {name}")
            previous[name] = data
    if not previous.keys() <= files.keys() and snapshot is None:
        raise AdapterError(
            "Template removals or renames require a pinned previous snapshot"
        )
    return previous


def native_transaction(files, previous, state, receipt, original, pairs):
    owned = state["created"]
    if pairs.keys() - owned.keys():
        raise AdapterError(
            "Case-only migration requires ownership of the previous template"
        )
    transaction = [(name, previous[name], None) for name in sorted(pairs)]
    transaction.extend(
        (name, previous.get(name), data)
        for name, data in files.items()
        if name not in previous or (name in owned and data != previous[name])
    )
    transaction.extend(
        (name, previous[name], None)
        for name in sorted(owned.keys() - files.keys() - pairs.keys())
    )
    if transaction:
        final_state = dict(
            state,
            created={
                name: digest(data)
                for name, data in files.items()
                if name in owned or name not in previous
            },
        )
        transaction.append((receipt.name, original, canonical_json(final_state)))
    return transaction


def restore_update_file(project, name, before, after, alias_info=None):
    path = project / name
    observed = migration_prior(project, name, alias_info)
    if observed == before:
        if before is None and alias_info is not None:
            prune_case_dirs(project, name, alias_info[1])
        return
    if observed != after:
        raise AdapterError(f"Native file modified outside update: {path.name}")
    if before is None:
        remove_verified(path, after)
        if alias_info is not None:
            prune_case_dirs(project, name, alias_info[1])
    elif after is None:
        if alias_info:
            check_case_destination(project, name, alias_info)
        create(path, before)
        if read(path) != before:
            raise AdapterError(f"Native restore readback failed: {path.name}")
    else:
        replace_verified(path, after, before)


def remove_verified(path, expected):
    if read(path) != expected:
        raise AdapterError(f"Concurrent modification: {path.name}")
    path.unlink()
    if prior(path) is not None:
        raise AdapterError(f"Native removal readback failed: {path.name}")


def update_native(
    project,
    store,
    platform,
    previous_store,
    *,
    previous_reference=None,
    snapshot=None,
    allow_retired=False,
):
    """Update existing owned paths using a verified previous catalog."""
    project, files, receipt, lock = project_paths(project, store, platform)
    previous = previous_templates(
        project,
        platform,
        files,
        previous_store,
        previous_reference,
        snapshot,
        allow_retired,
    )
    pairs = case_rename_pairs(files, previous)
    aliases = migration_aliases(pairs)
    lock.mkdir()
    transaction = []
    files_to_clean = []
    attempted = []
    release_lock = True
    owner = lock / "update-owner"
    owner_created = False
    owner_guard = ExitStack()
    try:
        create(owner, b"1")
        owner_created = True
        owner_guard.enter_context(update_owner(owner))
        before_receipt = prior(receipt)
        if before_receipt is None:
            raise AdapterError("Missing ownership receipt; apply first")
        # Recognize a completed retry by matching the current receipt to the target.
        try:
            current = receipt_data(receipt, platform, files)
        except AdapterError:
            current = None
        added = files.keys() - previous.keys()
        if (
            current
            and added <= current["created"].keys()
            and all(
                migration_prior(project, name, aliases.get(name)) == data
                for name, data in files.items()
            )
        ):
            return {
                "status": "NO_CHANGES",
                "platform": platform,
                "native_discovery": "NOT_RUN",
            }

        old_state = receipt_data(receipt, platform, previous)
        if old_state is None or prior(receipt) != before_receipt:
            raise AdapterError("Ownership receipt changed during planning")
        owned = old_state["created"]
        for name, new in files.items():
            existing = migration_prior(project, name, aliases.get(name))
            if name in added:
                if existing is not None:
                    raise AdapterError(f"Unowned template conflict: {name}")
                continue
            if name not in owned:
                if existing != new:
                    raise AdapterError(f"Unowned template conflict: {name}")
                continue
            if existing != previous[name]:
                raise AdapterError(f"Owned template missing or modified: {name}")
        for name in owned.keys() - files.keys():
            if migration_prior(project, name, aliases.get(name)) != previous[name]:
                raise AdapterError(f"Retired template missing or modified: {name}")
        check_case_directories_clear(project, pairs)
        transaction = native_transaction(
            files, previous, old_state, receipt, before_receipt, pairs
        )
        if not transaction:
            return {
                "status": "NO_CHANGES",
                "platform": platform,
                "native_discovery": "NOT_RUN",
            }

        journal = update_records(transaction)
        for record, (_, before, _) in zip(journal, transaction, strict=True):
            if before is None:
                continue
            backup = lock / record["backup"]
            files_to_clean.append(backup)
            create(backup, before)
            if read(backup) != before:
                raise AdapterError("Native update backup verification failed")
        journal_path = lock / "update-journal.json"
        files_to_clean.append(journal_path)
        prepared = canonical_json(
            {"status": "PREPARED", "platform": platform, "changes": journal}
        )
        create(journal_path, prepared)
        if read(journal_path) != prepared:
            raise AdapterError("Native update journal verification failed")
        for name, before, after in transaction:
            path = project / name
            if (
                name in aliases
                and migration_prior(project, name, aliases[name]) != before
            ):
                raise AdapterError(f"Concurrent case-only template change: {name}")
            if name in aliases and before is None:
                check_case_destination(project, name, aliases[name])
            attempted.append((name, before, after))
            if before is None:
                try:
                    create(path, after)
                except FileExistsError:
                    attempted.pop()
                    raise AdapterError(f"New template occupied during update: {name}")
                if read(path) != after:
                    raise AdapterError(f"Native create readback failed: {name}")
            elif after is None:
                remove_verified(path, before)
                if name in aliases:
                    prune_case_dirs(project, name, aliases[name][1])
            else:
                replace_verified(path, before, after)
        if not all(
            migration_prior(project, name, aliases.get(name)) == data
            for name, data in files.items()
        ) or any(
            migration_prior(project, name, aliases.get(name)) is not None
            for name in owned.keys() - files.keys()
        ):
            raise AdapterError("Native update final verification failed")
        return {
            "status": "FILES_VERIFIED",
            "platform": platform,
            "updated": [name for name, _, _ in transaction[:-1]],
            "native_discovery": "NOT_RUN",
        }
    except BaseException as error:
        release_lock = False
        if not isinstance(error, Exception):
            raise
        try:
            for name, before, after in reversed(attempted):
                restore_update_file(project, name, before, after, aliases.get(name))
        except (AdapterError, OSError) as recovery_error:
            raise AdapterError(
                f"Update failed; inspect retained journal and lock: {recovery_error}"
            ) from error
        release_lock = True
        raise
    finally:
        try:
            if release_lock:
                for path in reversed(files_to_clean):
                    path.unlink(missing_ok=True)
        finally:
            owner_guard.close()
        if release_lock:
            if owner_created:
                owner.unlink()
            lock.rmdir()


def recover_native_update(
    project,
    store,
    platform,
    previous_store,
    *,
    previous_reference=None,
    snapshot=None,
    allow_retired=False,
):
    project, files, receipt, lock = project_paths(project, store, platform)
    previous = previous_templates(
        project,
        platform,
        files,
        previous_store,
        previous_reference,
        snapshot,
        allow_retired,
    )
    pairs = case_rename_pairs(files, previous)
    aliases = migration_aliases(pairs)
    owner = lock / "update-owner"
    journal_path = lock / "update-journal.json"
    with update_owner(owner):
        journal = unique_json(read(journal_path))
        rows = journal.get("changes") if isinstance(journal, dict) else None
        if (
            not isinstance(rows, list)
            or len(rows) < 2
            or len(rows) > len(files.keys() | previous.keys()) + 1
        ):
            raise AdapterError("Invalid native update journal")
        # Derive filenames from trusted catalogs and the original receipt backup.
        receipt_backup = lock / f"{len(rows) - 1:03}.bak"
        original = read(receipt_backup)
        state = parse_receipt(original, platform, previous)
        transaction = native_transaction(
            files, previous, state, receipt, original, pairs
        )
        records = update_records(transaction)
        if journal != {"status": "PREPARED", "platform": platform, "changes": records}:
            raise AdapterError("Journal differs from reconstructed native update")
        expected_entries = {
            owner.name,
            journal_path.name,
            *(r["backup"] for r in records if r["backup"] is not None),
        }
        if {path.name for path in lock.iterdir()} != expected_entries:
            raise AdapterError("Unexpected native recovery lock entries")
        to_restore = []
        for record, (name, before, after) in zip(records, transaction, strict=True):
            if before is not None and read(lock / record["backup"]) != before:
                raise AdapterError(f"Invalid native backup: {name}")
            observed = migration_prior(project, name, aliases.get(name))
            if observed == after:
                to_restore.append((name, before, after))
            elif observed != before:
                raise AdapterError(f"Native file modified outside update: {name}")
        for name, before, after in reversed(to_restore):
            restore_update_file(project, name, before, after, aliases.get(name))
        if any(
            migration_prior(project, name, aliases.get(name)) != before
            for name, before, _ in transaction
        ):
            raise AdapterError("Native recovery final verification failed")
        journal_path.unlink()
        for record in records:
            if record["backup"] is not None:
                (lock / record["backup"]).unlink()
    owner.unlink()
    lock.rmdir()
    return {
        "status": "RECOVERED",
        "platform": platform,
        "restored": [name for name, _, _ in to_restore],
        "native_discovery": "NOT_RUN",
    }


def verify_native(project, store, platform):
    p = plan_native(project, store, platform)
    return dict(
        p,
        status="FILES_VERIFIED"
        if all(r["status"] == "PRESENT" for r in p["files"])
        else "NOT_VERIFIED",
    )


def rollback_native(project, store, platform):
    project, files, receipt, lock = project_paths(project, store, platform)
    if os.path.lexists(lock):
        raise AdapterError("Locked; manual recovery required")
    state = receipt_data(receipt, platform, files)
    if not state:
        raise AdapterError("No owned adapter receipt; refuse removal")
    lock.mkdir()
    success = False
    try:
        for n in state["created"]:
            old = prior(project / n)
            if old is not None and old != files[n]:
                raise AdapterError("Modified file; refuse rollback")
        for n in state["created"]:
            p = guard(project / n)
            if prior(p) == files[n]:
                p.unlink()
            elif os.path.lexists(p):
                raise AdapterError("Concurrent modification")
        receipt.unlink()
        success = True
        return {
            "status": "ROLLED_BACK",
            "platform": platform,
            "removed_owned_files": list(state["created"]),
            "native_discovery": "NOT_RUN",
        }
    finally:
        if success:
            lock.rmdir()
        # Keep lock on errors to require reconciliation.


def task_envelope(store, request):
    _, hashes, modes, manifest_hash = catalog(store)
    required = {
        "schema",
        "task_id",
        "project_id",
        "revision",
        "mode",
        "checkpoint_ref",
        "scope_ref",
        "budget_ref",
        "task",
        "profile",
    }
    if (
        not isinstance(request, dict)
        or set(request) != required
        or type(request["schema"]) is not int
        or request["schema"] != 1
    ):
        raise AdapterError("Invalid task request schema")
    if type(request["revision"]) is not int or not 1 <= request["revision"] <= 1000000:
        raise AdapterError("Invalid revision")
    for key in ("task_id", "project_id", "checkpoint_ref", "scope_ref", "budget_ref"):
        v = request[key]
        if (
            not isinstance(v, str)
            or not v.strip()
            or len(v) > 256
            or any(ord(c) < 32 for c in v)
        ):
            raise AdapterError("Invalid " + key)
    mode = request["mode"]
    if not isinstance(mode, str):
        raise AdapterError("Invalid mode")
    mode = SHORTCUTS.get(
        mode.removeprefix("/").removeprefix("yty-").lower(), mode.upper()
    )
    if mode not in modes or mode == "QUICK-COMMANDS":
        raise AdapterError("Unknown executable task mode")
    if (
        not isinstance(request["task"], str)
        or not request["task"].strip()
        or len(request["task"]) > 20000
    ):
        raise AdapterError("Invalid task text")
    classified = capability_engine.classify(request["profile"])
    names = list(dict.fromkeys((*CORE, modes[mode])))
    return {
        "schema": 1,
        "standard_version": VERSION,
        "catalog_sha256": manifest_hash,
        "task_id": request["task_id"],
        "revision": request["revision"],
        "project_id": request["project_id"],
        "mode": mode,
        "checkpoint_ref": request["checkpoint_ref"],
        "scope_ref": request["scope_ref"],
        "budget_ref": request["budget_ref"],
        "task": request["task"],
        "capability_assessment": classified,
        "instructions": [{"file": n, "sha256": hashes[n]} for n in names],
        "read_only_default": mode in READ_ONLY,
        "execution_authorized": False,
        "permissions": "NOT_EVALUATED",
        "budget": "NOT_EVALUATED",
        "delivery": "PREPARED_NOT_SENT",
        "execution": "NOT_RUN",
    }


def portable_task(store, envelope):
    """Export verified instructions and separately labeled task data for fileless clients."""
    folder, hashes, modes, catalog_hash = catalog(store)
    if envelope["catalog_sha256"] != catalog_hash:
        raise AdapterError("Catalog changed during portable export")
    context = envelope["capability_assessment"]["modes"][0]
    selected = modes[envelope["mode"]]
    names = tuple(item["file"] for item in envelope["instructions"])
    if context != "FULL":
        names = tuple(dict.fromkeys(("PROMPT_LITE.md", selected)))
    documents = []
    for name in names:
        raw = read(folder / name)
        if digest(raw) != hashes[name]:
            raise AdapterError(f"Instruction changed during portable export: {name}")
        content = raw.decode("utf-8")
        if name == "PROMPT_LITE.md" and context == "LITE":
            content, boundary, _ = content.partition("\n## Режимы\n")
            if not boundary:
                raise AdapterError("Missing compact instruction boundary")
        documents.append(
            {
                "file": name,
                "content": content,
                "content_sha256": digest(content.encode("utf-8")),
            }
        )
    if sum(len(item["content"].encode("utf-8")) for item in documents) > 256 * 1024:
        raise AdapterError("Portable task instruction size limit exceeded")
    return {
        "status": "PREPARED_NOT_SENT",
        "execution_authorized": False,
        "execution": "NOT_RUN",
        "envelope": envelope,
        "documents": documents,
    }


def resume_envelope(store, previous_request, request, checkpoint, prior_outcome):
    """Prepare a fresh revision for runtime review after a quota pause."""
    previous = task_envelope(store, previous_request)
    current = task_envelope(store, request)
    if "QUOTA_EXHAUSTED" not in previous["capability_assessment"]["modes"]:
        raise AdapterError("Previous request did not record quota exhaustion")
    gate = reliability_engine.recovery_check(
        prior_outcome, read_only=current["read_only_default"]
    )
    if gate["status"] != "ELIGIBLE_FOR_RUNTIME_REVIEW":
        raise AdapterError("Previous execution requires reconciliation")
    if request["profile"].get("quota") != "AVAILABLE":
        raise AdapterError(
            "Resuming requires a fresh supplied AVAILABLE quota observation"
        )
    if current["revision"] != previous["revision"] + 1:
        raise AdapterError("Resuming requires the next task revision")
    for field in (
        "task_id",
        "project_id",
        "mode",
        "task",
        "scope_ref",
        "budget_ref",
        "checkpoint_ref",
    ):
        if current[field] != previous[field]:
            raise AdapterError(f"Resume changed bound field: {field}")
    if current["checkpoint_ref"] != "sha256:" + digest(checkpoint):
        raise AdapterError("Checkpoint SHA-256 mismatch")
    return current


def prepared_receipt(envelope):
    """Attach a local preparation receipt without claiming delivery or execution."""
    return {
        "task": envelope["task_id"],
        "revision": f"r{envelope['revision']}",
        "project": envelope["project_id"],
        "version": envelope["standard_version"],
        "scope": envelope["scope_ref"],
        "evidence": ["catalog_sha256", "instructions_sha256"],
        "status": "PREPARED_NOT_SENT",
    }


def verify_prepared_packet(packet, expected, catalog_pin):
    """Compare a supplied packet against independently fixed local inputs."""
    if not isinstance(catalog_pin, str) or not re.fullmatch(
        r"[a-fA-F0-9]{64}", catalog_pin
    ):
        raise AdapterError("Expected an independently pinned catalog SHA-256")
    if catalog_pin.lower() != expected["catalog_sha256"]:
        raise AdapterError("Pinned catalog SHA-256 mismatch")
    wanted = {"envelope": expected, "receipt": prepared_receipt(expected)}
    if canonical_json(packet) != canonical_json(wanted):
        raise AdapterError(
            "Prepared packet differs from the verified request and receipt"
        )
    return {
        "status": "MATCHED_OFFLINE",
        "task_id": expected["task_id"],
        "revision": expected["revision"],
        "catalog_sha256": expected["catalog_sha256"],
        "execution_authorized": False,
        "delivery": "PREPARED_NOT_SENT",
        "execution": "NOT_RUN",
    }


FALLBACK_KEYWORDS = {
    "fix": ("fix", "bug", "error", "traceback", "repair", "patch"),
    "validation": ("review", "audit", "verify", "test", "qa", "check"),
    "ui": ("ui", "frontend", "css", "layout", "accessib"),
    "architecture": ("architecture", "design", "migration", "schema"),
    "complex": ("complex", "refactor", "optimize", "deep", "research"),
}
FALLBACK_TIERS = {
    "opencode": "INTERNAL_ONLY",
    "opencode-go": "GO_SUBSCRIPTION",
    "codex": "OTHER_SUBSCRIPTION",
    "antigravity": "OTHER_SUBSCRIPTION",
    "claude-code": "OTHER_SUBSCRIPTION",
    "chatgpt": "OTHER_SUBSCRIPTION",
    "gemini-chat": "OTHER_SUBSCRIPTION",
    "groq": "OTHER_SUBSCRIPTION",
    "gemini-cli": "OTHER_SUBSCRIPTION",
    "cursor": "OTHER_SUBSCRIPTION",
    "github-copilot": "OTHER_SUBSCRIPTION",
    "local-ai": "LOCAL",
}
TIER_ORDER = {
    "GO_SUBSCRIPTION": 0,
    "INTERNAL_ONLY": 1,
    "OTHER_SUBSCRIPTION": 2,
    "LOCAL": 3,
}
EXECUTOR_CAPABILITIES = {
    "opencode-go": ("general", "fix", "validation", "complex"),
    "opencode": ("general", "fix"),
    "codex": ("general", "fix", "validation", "complex"),
    "antigravity": ("validation", "ui"),
    "claude-code": ("general", "fix", "complex"),
    "chatgpt": ("general",),
    "gemini-chat": ("general",),
    "groq": ("general", "fix"),
    "gemini-cli": ("general", "ui"),
    "cursor": ("general", "fix"),
    "github-copilot": ("general", "fix"),
    "local-ai": ("general",),
}


def task_capability(task_text):
    if not isinstance(task_text, str) or not task_text.strip():
        return "general"
    lowered = task_text.casefold()
    scored = [
        (
            sum(
                len(re.findall(r"\b" + re.escape(word) + r"\b", lowered))
                for word in words
            ),
            -index,
            cap,
        )
        for index, (cap, words) in enumerate(FALLBACK_KEYWORDS.items())
    ]
    best = max(scored)
    return best[2] if best[0] > 0 else "general"


def fallback_plan(task_text):
    """Task-aware fallback order. Decision only; no network and no dispatch."""
    capability = task_capability(task_text)
    ordered = sorted(
        EXECUTOR_ORDER,
        key=lambda pair: (
            TIER_ORDER[FALLBACK_TIERS[pair[0]]],
            0 if capability in EXECUTOR_CAPABILITIES.get(pair[0], ()) else 1,
            pair[0],
        ),
    )
    return {
        "capability": capability,
        "attempts": [
            {
                "index": index,
                "id": name,
                "tier": FALLBACK_TIERS[name],
                "adapter": adapter,
                "capabilityMatch": capability in EXECUTOR_CAPABILITIES.get(name, ()),
            }
            for index, (name, adapter) in enumerate(ordered, 1)
        ],
        "executionAuthorized": False,
        "projectWritesAllowed": False,
    }


def executor_order(
    ready=(), *, go_included=False, task_text=None, internal_allowed=False
):
    """Suggest the first eligible route using caller-supplied readiness."""
    rows = [{"id": name, "adapter": adapter} for name, adapter in EXECUTOR_ORDER]
    selected = next(
        (
            name
            for name, _ in EXECUTOR_ORDER
            if name in ready
            and (name != "opencode-go" or go_included)
            and (internal_allowed or name not in INTERNAL_ONLY_EXECUTORS)
        ),
        None,
    )
    return {
        "priority": rows,
        "suggested": selected,
        "readiness": "CALLER_SUPPLIED",
        "externalEgressUnavailable": list(INTERNAL_ONLY_EXECUTORS),
        "execution_authorized": False,
        "fallbackPlan": fallback_plan(task_text) if task_text is not None else None,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, default=Path(__file__).resolve().parent)
    sub = parser.add_subparsers(dest="command", required=True)
    n = sub.add_parser("native")
    n.add_argument("--project", required=True, type=Path)
    n.add_argument("--platform", required=True, choices=PLATFORMS)
    modes = n.add_mutually_exclusive_group()
    modes.add_argument("--apply", action="store_true")
    modes.add_argument("--verify", action="store_true")
    modes.add_argument("--rollback", action="store_true")
    modes.add_argument("--update-from", type=Path, metavar="PREVIOUS_CATALOG")
    modes.add_argument("--recover-from", type=Path, metavar="PREVIOUS_CATALOG")
    n.add_argument(
        "--previous-reference",
        type=Path,
        help="Original absolute path of a relocated previous catalog",
    )
    n.add_argument(
        "--previous-snapshot-sha256",
        help="Pin the previous snapshot manifest passed to --update-from or --recover-from",
    )
    n.add_argument(
        "--allow-retired-paths",
        action="store_true",
        help="Allow removal of verified owned paths from a pinned previous snapshot",
    )
    t = sub.add_parser("task")
    t.add_argument("--request", required=True, type=Path)
    output = t.add_mutually_exclusive_group()
    output.add_argument(
        "--with-receipt",
        action="store_true",
        help="Include a local preparation receipt",
    )
    output.add_argument(
        "--portable-text",
        action="store_true",
        help="Export verified task instructions for a fileless client",
    )
    output.add_argument(
        "--verify-packet", type=Path, help="Verify a prepared packet offline"
    )
    t.add_argument(
        "--catalog-pin", help="Independent SHA-256 of the trusted CHECKSUMS.md"
    )
    t.add_argument("--resume-from", type=Path, metavar="PREVIOUS_REQUEST")
    t.add_argument("--checkpoint-file", type=Path)
    t.add_argument("--prior-outcome", metavar="STATUS")
    e = sub.add_parser(
        "executors", help="Show project executor priority without dispatch"
    )
    e.add_argument(
        "--ready",
        action="append",
        default=[],
        choices=[name for name, _ in EXECUTOR_ORDER],
    )
    e.add_argument(
        "--go-included",
        action="store_true",
        help="Caller confirms included Go usage and no extra spend",
    )
    e.add_argument(
        "--task",
        help="Task text for a task-aware, read-only fallback plan",
    )
    q = sub.add_parser("qa", help="Read-only bridge to the standalone QA & AQA Engine")
    qa_mode = q.add_mutually_exclusive_group(required=True)
    qa_mode.add_argument("--probe", action="store_true")
    qa_mode.add_argument("--alias")
    qa_mode.add_argument("--prepare-task", type=Path)
    qa_mode.add_argument("--verify-result", type=Path)
    q.add_argument("--skill-dir", type=Path)
    q.add_argument("--binary", default="yty-qa")
    q.add_argument(
        "--prepared", type=Path, help="Prepared task packet required to verify a result"
    )
    a = parser.parse_args(argv)
    try:
        if a.command == "executors":
            result = executor_order(
                a.ready, go_included=a.go_included, task_text=a.task
            )
        elif a.command == "qa":
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
            import qa_integration

            if a.probe:
                result = {
                    "status": "QA_PROBED",
                    "skill": qa_integration.probe_skill(a.skill_dir),
                    "runtime": qa_integration.probe_runtime(a.binary),
                    "aliases": len(qa_integration.ALL_ALIASES),
                    "evidenceFirstAliases": len(qa_integration.EVIDENCE_FIRST_ALIASES),
                }
            elif a.alias is not None:
                result = qa_integration.resolve_alias(a.alias)
            elif a.prepare_task is not None:
                result = qa_integration.prepare_task(
                    unique_json(read(absolute(a.prepare_task))),
                    skill_dir=a.skill_dir,
                    binary=a.binary,
                )
            else:
                if a.prepared is None:
                    print(
                        json.dumps({"status": "BLOCKED", "error": "PREPARED_REQUIRED"}),
                        file=sys.stderr,
                    )
                    return 2
                result = qa_integration.verify_result(
                    unique_json(read(absolute(a.verify_result))),
                    prepared=unique_json(read(absolute(a.prepared))),
                )
                if result.get("status") != "VERIFIED":
                    return 2
        elif a.command == "task":
            request = unique_json(read(absolute(a.request)))
            if a.resume_from is not None:
                if a.checkpoint_file is None or a.prior_outcome is None:
                    raise AdapterError(
                        "Resume requires --checkpoint-file and --prior-outcome"
                    )
                previous = unique_json(read(absolute(a.resume_from)))
                checkpoint = read(absolute(a.checkpoint_file))
                result = resume_envelope(
                    a.store, previous, request, checkpoint, a.prior_outcome
                )
            elif a.checkpoint_file is not None or a.prior_outcome is not None:
                raise AdapterError("Resume options require --resume-from")
            else:
                result = task_envelope(a.store, request)
            if a.verify_packet is not None:
                packet = unique_json(read(absolute(a.verify_packet)))
                result = verify_prepared_packet(packet, result, a.catalog_pin)
            elif a.catalog_pin is not None:
                raise AdapterError("--catalog-pin requires --verify-packet")
            elif a.portable_text:
                result = portable_task(a.store, result)
            elif a.with_receipt:
                result = {"envelope": result, "receipt": prepared_receipt(result)}
        elif a.update_from is not None or a.recover_from is not None:
            if (
                a.previous_reference is not None
                and not a.previous_reference.is_absolute()
            ):
                raise AdapterError("Previous reference must be absolute")
            if a.allow_retired_paths and a.previous_snapshot_sha256 is None:
                raise AdapterError(
                    "--allow-retired-paths requires a pinned previous snapshot"
                )
            operation = (
                update_native if a.update_from is not None else recover_native_update
            )
            result = operation(
                a.project,
                a.store,
                a.platform,
                a.update_from or a.recover_from,
                previous_reference=a.previous_reference,
                snapshot=a.previous_snapshot_sha256,
                allow_retired=a.allow_retired_paths,
            )
        elif (
            a.previous_reference is not None
            or a.previous_snapshot_sha256 is not None
            or a.allow_retired_paths
        ):
            raise AdapterError(
                "Previous template options require --update-from or --recover-from"
            )
        else:
            f = (
                apply_native
                if a.apply
                else verify_native
                if a.verify
                else rollback_native
                if a.rollback
                else plan_native
            )
            result = f(a.project, a.store, a.platform)
        print(json.dumps(result, indent=2))
        return 2 if result.get("status") in ("BLOCKED", "NOT_VERIFIED") else 0
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print("BLOCKED: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

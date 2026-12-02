"""Automated mutation testing for generated Harbor task packages."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import dataclass
from pathlib import Path

from taskfactory.validator import _prepare_copy, _run_pytest


@dataclass
class MutationResult:
    task_id: str
    killed: bool
    details: str


def run_mutation_test(
    task_dir: Path,
    repo_path: Path,
    target_rel: str,
    find_str: str,
    replace_str: str,
    python_exe: str | None = None,
) -> MutationResult:
    py = python_exe or sys.executable
    meta = tomllib.loads((task_dir / "task.toml").read_text(encoding="utf-8"))["metadata"]
    task_id = meta["task_id"]
    base_commit = meta["base_commit"]
    test_file = next((task_dir / "tests").glob("test_*.py"))

    with tempfile.TemporaryDirectory(prefix=f"mut_{task_id}_") as tmp:
        work = Path(tmp) / "repo"
        _prepare_copy(repo_path, base_commit, work)
        shutil.copy2(test_file, work / "tests" / test_file.name)
        patch_file = task_dir / "solution" / "patch.diff"
        subprocess.run(["git", "-C", str(work), "apply", str(patch_file)], check=True, capture_output=True)

        target_file = work / target_rel
        content = target_file.read_text(encoding="utf-8")
        if find_str not in content:
            return MutationResult(task_id=task_id, killed=False, details=f"Mutation target snippet not found in {target_rel}")
        target_file.write_text(content.replace(find_str, replace_str, 1), encoding="utf-8")

        passed, out = _run_pytest(work, [f"tests/{test_file.name}"], py)
        killed = not passed
        return MutationResult(
            task_id=task_id,
            killed=killed,
            details="Mutation killed by feature tests" if killed else f"SURVIVED:\n{out}",
        )

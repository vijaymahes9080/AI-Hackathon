"""Local (Docker-free) validation for generated Harbor task packages."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ValidationResult:
    task_id: str
    nop_reward: float
    oracle_reward: float
    nop_feature_failed: bool
    nop_regression_passed: bool
    oracle_feature_passed: bool
    oracle_regression_passed: bool
    details: str


def _run_pytest(workdir: Path, targets: list[str], python_exe: str) -> tuple[bool, str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(workdir / "src")
    cmd = [python_exe, "-m", "pytest", "-q", *targets]
    res = subprocess.run(cmd, cwd=str(workdir), env=env, capture_output=True, text=True)
    return res.returncode == 0, res.stdout + "\n" + res.stderr


def _prepare_copy(repo_path: Path, base_commit: str, dest: Path) -> None:
    shutil.copytree(repo_path, dest, ignore=shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache"))
    subprocess.run(["git", "-C", str(dest), "checkout", "--force", base_commit], check=True, capture_output=True)


def validate_task_locally(task_dir: Path, repo_path: Path, python_exe: str | None = None) -> ValidationResult:
    py = python_exe or sys.executable
    meta = tomllib.loads((task_dir / "task.toml").read_text(encoding="utf-8"))["metadata"]
    task_id = meta["task_id"]
    base_commit = meta["base_commit"]

    pass_to_pass = json.loads((task_dir / "tests" / "pass_to_pass.json").read_text(encoding="utf-8"))
    test_files = [p for p in (task_dir / "tests").glob("test_*.py")]
    if not test_files:
        raise FileNotFoundError(f"No test_*.py found in {task_dir / 'tests'}")
    test_file = test_files[0]
    reg_targets = pass_to_pass[:20] if len(pass_to_pass) > 20 else pass_to_pass

    with tempfile.TemporaryDirectory(prefix=f"val_{task_id}_") as tmp:
        work = Path(tmp) / "repo"
        _prepare_copy(repo_path, base_commit, work)
        shutil.copy2(test_file, work / "tests" / test_file.name)
        feature_target = [f"tests/{test_file.name}"]

        nop_feat_ok, _ = _run_pytest(work, feature_target, py)
        nop_reg_ok, _ = _run_pytest(work, reg_targets, py) if reg_targets else (True, "")
        nop_feature_failed = not nop_feat_ok
        nop_reward = 0.0 if (nop_feature_failed and nop_reg_ok) else -1.0

        patch_file = task_dir / "solution" / "patch.diff"
        subprocess.run(["git", "-C", str(work), "apply", str(patch_file)], check=True, capture_output=True)
        ora_feat_ok, ora_feat_out = _run_pytest(work, feature_target, py)
        ora_reg_ok, ora_reg_out = _run_pytest(work, reg_targets, py) if reg_targets else (True, "")
        oracle_reward = 1.0 if (ora_feat_ok and ora_reg_ok) else 0.0

    details = (
        f"nop_feat_failed={nop_feature_failed}, nop_reg_ok={nop_reg_ok}, "
        f"ora_feat_ok={ora_feat_ok}, ora_reg_ok={ora_reg_ok}"
    )
    if oracle_reward != 1.0:
        details += f"\n--- ORACLE FEATURE OUTPUT ---\n{ora_feat_out}\n--- ORACLE REG OUTPUT ---\n{ora_reg_out}"

    return ValidationResult(
        task_id=task_id,
        nop_reward=nop_reward,
        oracle_reward=oracle_reward,
        nop_feature_failed=nop_feature_failed,
        nop_regression_passed=nop_reg_ok,
        oracle_feature_passed=ora_feat_ok,
        oracle_regression_passed=ora_reg_ok,
        details=details,
    )

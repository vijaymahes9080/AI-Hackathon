"""Repository analyzer: git commit verification, AST indexing, and pytest inventory."""

from __future__ import annotations

import ast
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class RepoProfile:
    repo_path: Path
    repo_url: str
    base_commit: str
    modules: dict[str, list[str]]
    regression_tests: list[str]


def get_base_commit(repo_path: Path) -> str:
    res = subprocess.run(
        ["git", "-C", str(repo_path), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )
    commit = res.stdout.strip()
    if len(commit) != 40:
        raise ValueError(f"Expected 40-char commit hash, got: {commit}")
    return commit


def scan_python_ast(src_dir: Path) -> dict[str, list[str]]:
    modules: dict[str, list[str]] = {}
    for py_file in sorted(src_dir.glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        symbols = [
            node.name
            for node in tree.body
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and not node.name.startswith("_")
        ]
        modules[py_file.name] = symbols
    return modules


def collect_pytest_nodeids(repo_path: Path, python_exe: str | None = None) -> list[str]:
    py = python_exe or sys.executable
    res = subprocess.run(
        [py, "-m", "pytest", "--collect-only", "-q"],
        cwd=str(repo_path),
        capture_output=True,
        text=True,
    )
    nodeids = [
        line.strip()
        for line in res.stdout.splitlines()
        if "::" in line and not line.startswith("=")
    ]
    return nodeids


def analyze_repository(repo_path: Path, repo_url: str, python_exe: str | None = None) -> RepoProfile:
    commit = get_base_commit(repo_path)
    src_dir = repo_path / "src" / "click"
    modules = scan_python_ast(src_dir) if src_dir.exists() else {}
    regression_tests = collect_pytest_nodeids(repo_path, python_exe=python_exe)
    return RepoProfile(
        repo_path=repo_path,
        repo_url=repo_url,
        base_commit=commit,
        modules=modules,
        regression_tests=regression_tests,
    )

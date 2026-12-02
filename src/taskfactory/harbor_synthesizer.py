"""Harbor v0.25.x Task Package Synthesizer."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import tomli_w


@dataclass
class TaskSpec:
    task_id: str
    title: str
    axis: str
    instruction_md: str
    patch_diff: str
    test_file_rel: str
    test_code: str
    fail_to_pass: list[str]
    pass_to_pass: list[str]
    mutation_target_file: str
    mutation_find: str
    mutation_replace: str


def write_harbor_package(
    out_root: Path,
    spec: TaskSpec,
    repo_url: str,
    base_commit: str,
    provider: str,
    model: str,
) -> Path:
    task_dir = out_root / spec.task_id
    sol_dir = task_dir / "solution"
    tests_dir = task_dir / "tests"
    env_dir = task_dir / "environment"
    for d in (sol_dir, tests_dir, env_dir):
        d.mkdir(parents=True, exist_ok=True)

    (task_dir / "instruction.md").write_text(spec.instruction_md.strip() + "\n", encoding="utf-8")
    (sol_dir / "patch.diff").write_text(spec.patch_diff, encoding="utf-8", newline="\n")
    (sol_dir / "solve.sh").write_text(
        "#!/usr/bin/env bash\nset -euo pipefail\ngit apply /solution/patch.diff\n",
        encoding="utf-8",
        newline="\n",
    )

    test_filename = Path(spec.test_file_rel).name
    (tests_dir / test_filename).write_text(spec.test_code.strip() + "\n", encoding="utf-8", newline="\n")
    (tests_dir / "fail_to_pass.json").write_text(json.dumps(spec.fail_to_pass, indent=2) + "\n", encoding="utf-8")
    (tests_dir / "pass_to_pass.json").write_text(json.dumps(spec.pass_to_pass, indent=2) + "\n", encoding="utf-8")
    (tests_dir / "test.sh").write_text(
        f"#!/usr/bin/env bash\nset -euo pipefail\n"
        f"cp /tests/{test_filename} /app/{spec.test_file_rel}\n"
        f"pytest -q\n",
        encoding="utf-8",
        newline="\n",
    )

    dockerfile = (
        "FROM python:3.12-slim\n"
        "RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*\n"
        "WORKDIR /app\n"
        f"RUN git clone {repo_url} /app && git checkout {base_commit}\n"
        "RUN pip install --no-cache-dir -e . pytest\n"
    )
    (env_dir / "Dockerfile").write_text(dockerfile, encoding="utf-8", newline="\n")

    meta = {
        "version": "1.0",
        "metadata": {
            "task_id": spec.task_id,
            "title": spec.title,
            "axis": spec.axis,
            "repository": repo_url,
            "base_commit": base_commit,
            "language": "python",
            "test_runner": "pytest",
            "license": "BSD-3-Clause",
            "harbor_version": "0.25.x",
            "generator_provider": provider,
            "generator_model": model,
        },
        "verifier": {"timeout_sec": 300.0},
        "agent": {"timeout_sec": 600.0},
    }
    (task_dir / "task.toml").write_text(tomli_w.dumps(meta), encoding="utf-8")
    return task_dir

"""Unit tests for the Automated Harbor v0.25.x Coding Task Factory."""

from pathlib import Path
from taskfactory.harbor_synthesizer import TaskSpec, write_harbor_package
from taskfactory.llm_router import LLMRouter
from taskfactory.repo_analyzer import scan_python_ast


def test_llm_router_offline_mode():
    router = LLMRouter(provider="offline")
    resp = router.complete("sys", "user")
    assert resp.provider == "offline"
    assert resp.text == ""


def test_scan_python_ast(tmp_path: Path):
    mod = tmp_path / "sample.py"
    mod.write_text("class Foo:\n    pass\ndef bar():\n    pass\ndef _private():\n    pass\n", encoding="utf-8")
    result = scan_python_ast(tmp_path)
    assert result["sample.py"] == ["Foo", "bar"]


def test_write_harbor_package_structure(tmp_path: Path):
    spec = TaskSpec(
        task_id="task_01_demo",
        title="Demo Feature",
        axis="parameter_resolution",
        instruction_md="# Demo\nImplement demo feature.",
        patch_diff="diff --git a/x.py b/x.py\n",
        test_file_rel="tests/test_demo.py",
        test_code="def test_ok():\n    assert True\n",
        fail_to_pass=["tests/test_demo.py::test_ok"],
        pass_to_pass=["tests/test_existing.py::test_base"],
        mutation_target_file="src/click/core.py",
        mutation_find="a",
        mutation_replace="b",
    )
    task_dir = write_harbor_package(
        out_root=tmp_path,
        spec=spec,
        repo_url="https://github.com/pallets/click",
        base_commit="0" * 40,
        provider="offline",
        model="deterministic-ast-synthesizer-v1",
    )
    assert (task_dir / "instruction.md").exists()
    assert (task_dir / "task.toml").exists()
    assert (task_dir / "environment" / "Dockerfile").exists()
    assert (task_dir / "solution" / "patch.diff").exists()
    assert (task_dir / "solution" / "solve.sh").exists()
    assert (task_dir / "tests" / "fail_to_pass.json").exists()
    assert (task_dir / "tests" / "pass_to_pass.json").exists()
    assert (task_dir / "tests" / "test.sh").exists()

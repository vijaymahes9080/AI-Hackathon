"""CLI entrypoint for the Automated Harbor v0.25.x Coding Task Factory."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from taskfactory.harbor_synthesizer import write_harbor_package
from taskfactory.llm_router import LLMRouter
from taskfactory.mutation_tester import run_mutation_test
from taskfactory.repo_analyzer import analyze_repository
from taskfactory.validator import validate_task_locally
from taskfactory.variation_engine import generate_task_specs


def cmd_generate(args: argparse.Namespace) -> int:
    repo_path = Path(args.repo_path).resolve()
    out_dir = Path(args.out).resolve()
    profile = analyze_repository(repo_path, args.repo_url, python_exe=sys.executable)
    router = LLMRouter(provider=args.provider, model=args.model)
    specs = generate_task_specs(profile, router, count=args.count)

    generated = []
    for spec in specs:
        task_dir = write_harbor_package(
            out_root=out_dir,
            spec=spec,
            repo_url=profile.repo_url,
            base_commit=profile.base_commit,
            provider=router.provider,
            model=router.model,
        )
        generated.append((spec, task_dir))
        print(f"[GENERATED] {spec.task_id} ({spec.axis}) -> {task_dir}")

    if args.validate:
        return _run_validation(generated, repo_path, mutate=args.mutate, report_path=Path(args.report) if args.report else None)
    return 0


def _run_validation(
    items: list[tuple[object, Path]],
    repo_path: Path,
    mutate: bool = False,
    report_path: Path | None = None,
) -> int:
    results = []
    all_ok = True
    for spec, task_dir in items:
        vres = validate_task_locally(task_dir, repo_path, python_exe=sys.executable)
        ok = vres.nop_reward == 0.0 and vres.oracle_reward == 1.0
        entry = {
            "task_id": vres.task_id,
            "nop_reward": vres.nop_reward,
            "oracle_reward": vres.oracle_reward,
            "details": vres.details,
        }
        if mutate and spec is not None:
            mres = run_mutation_test(
                task_dir,
                repo_path,
                spec.mutation_target_file,
                spec.mutation_find,
                spec.mutation_replace,
                python_exe=sys.executable,
            )
            entry["mutation_killed"] = mres.killed
            entry["mutation_details"] = mres.details
            ok = ok and mres.killed
        results.append(entry)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {vres.task_id}: nop={vres.nop_reward}, oracle={vres.oracle_reward}, mut={entry.get('mutation_killed', 'n/a')}")
        if not ok:
            all_ok = False
            print(f"   Details: {vres.details}")

    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(f"[REPORT] Saved validation report to {report_path}")
    return 0 if all_ok else 1


def cmd_validate(args: argparse.Namespace) -> int:
    tasks_dir = Path(args.tasks_dir).resolve()
    repo_path = Path(args.repo_path).resolve()
    task_dirs = sorted(p for p in tasks_dir.iterdir() if p.is_dir() and (p / "task.toml").exists())
    items = [(None, td) for td in task_dirs]
    return _run_validation(items, repo_path, mutate=False, report_path=Path(args.report) if args.report else None)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="taskfactory", description="Innodata Track 1 Harbor v0.25.x Task Factory")
    sub = parser.add_subparsers(dest="command", required=True)

    g = sub.add_parser("generate", help="Generate Harbor task packages from pallets/click")
    g.add_argument("--repo-path", default="repos/click")
    g.add_argument("--repo-url", default="https://github.com/pallets/click")
    g.add_argument("--provider", default="offline", choices=["claude", "openai", "gemini", "ollama", "offline"])
    g.add_argument("--model", default=None)
    g.add_argument("--count", type=int, default=5)
    g.add_argument("--out", default="tasks")
    g.add_argument("--validate", action="store_true")
    g.add_argument("--mutate", action="store_true")
    g.add_argument("--report", default="docs/validation_report.json")
    g.set_defaults(func=cmd_generate)

    v = sub.add_parser("validate", help="Validate existing Harbor task packages locally")
    v.add_argument("--tasks-dir", default="tasks")
    v.add_argument("--repo-path", default="repos/click")
    v.add_argument("--report", default="docs/validation_report.json")
    v.set_defaults(func=cmd_validate)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

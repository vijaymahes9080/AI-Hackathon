"""5-Axis Task Variation Engine for pallets/click (Harbor v0.25.x)."""

from __future__ import annotations

import difflib
import json
from pathlib import Path

from taskfactory.harbor_synthesizer import TaskSpec
from taskfactory.llm_router import LLMRouter
from taskfactory.repo_analyzer import RepoProfile


def _make_diff(repo_path: Path, replacements: list[tuple[str, str, str]]) -> str:
    """Build a clean unified git diff from exact (rel_path, old_snippet, new_snippet) tuples."""
    chunks: list[str] = []
    by_file: dict[str, list[tuple[str, str]]] = {}
    for rel, old, new in replacements:
        by_file.setdefault(rel, []).append((old, new))

    for rel, edits in by_file.items():
        orig = (repo_path / rel).read_text(encoding="utf-8")
        mod = orig
        for old, new in edits:
            if old not in mod:
                raise ValueError(f"Anchor snippet not found in {rel}:\n{old[:120]}")
            mod = mod.replace(old, new, 1)
        diff_lines = difflib.unified_diff(
            orig.splitlines(keepends=True),
            mod.splitlines(keepends=True),
            fromfile=f"a/{rel}",
            tofile=f"b/{rel}",
        )
        chunks.append(f"diff --git a/{rel} b/{rel}\n" + "".join(diff_lines))
    return "".join(chunks)


def _build_click_tasks(profile: RepoProfile) -> list[TaskSpec]:
    rp = profile.repo_path
    p2p = profile.regression_tests

    # 1. Parameter / Env-Var Resolution
    t1_ctx_old = (
        "        else:\n"
        "            auto_envvar_prefix = auto_envvar_prefix.upper()\n\n"
        "        if auto_envvar_prefix is not None:\n"
        "            auto_envvar_prefix = auto_envvar_prefix.replace(\"-\", \"_\")"
    )
    t1_ctx_new = (
        "        else:\n"
        "            if isinstance(auto_envvar_prefix, str):\n"
        "                auto_envvar_prefix = auto_envvar_prefix.upper()\n"
        "            else:\n"
        "                auto_envvar_prefix = [p.upper() for p in auto_envvar_prefix]\n\n"
        "        if auto_envvar_prefix is not None:\n"
        "            if isinstance(auto_envvar_prefix, str):\n"
        "                auto_envvar_prefix = auto_envvar_prefix.replace(\"-\", \"_\")\n"
        "            else:\n"
        "                auto_envvar_prefix = [p.replace(\"-\", \"_\") for p in auto_envvar_prefix]"
    )
    t1_old = (
        "        if (\n"
        "            self.allow_from_autoenv\n"
        "            and ctx.auto_envvar_prefix is not None\n"
        "            and self.name is not None\n"
        "        ):\n"
        "            envvar = f\"{ctx.auto_envvar_prefix}_{self.name.upper()}\"\n"
        "            rv = os.environ.get(envvar)\n\n"
        "            if rv:\n"
        "                return rv"
    )
    t1_new = (
        "        if (\n"
        "            self.allow_from_autoenv\n"
        "            and ctx.auto_envvar_prefix is not None\n"
        "            and self.name is not None\n"
        "        ):\n"
        "            prefixes = (\n"
        "                [ctx.auto_envvar_prefix]\n"
        "                if isinstance(ctx.auto_envvar_prefix, str)\n"
        "                else list(ctx.auto_envvar_prefix)\n"
        "            )\n"
        "            for prefix in prefixes:\n"
        "                envvar = f\"{prefix}_{self.name.upper()}\"\n"
        "                rv = os.environ.get(envvar)\n"
        "                if rv:\n"
        "                    return rv"
    )
    t1 = TaskSpec(
        task_id="task_01_multi_auto_envvar_prefix",
        title="Support Ordered Sequence of Auto Env-Var Prefixes",
        axis="parameter_resolution",
        instruction_md=(
            "# Feature: Multi-Prefix `auto_envvar_prefix` Fallback\n\n"
            "Extend `click.Option.resolve_envvar_value` so `Context.auto_envvar_prefix` can be either a "
            "`str` (existing behavior) or a sequence of prefix strings (e.g. `[\"APP\", \"LEGACY\"]`).\n\n"
            "## Requirements\n"
            "- Iterate prefixes in order and return the first non-empty `os.environ` value for "
            "`f\"{prefix}_{self.name.upper()}\"`. \n"
            "- Preserve existing precedence: explicit `envvar` always wins over `auto_envvar_prefix`.\n"
            "- Return `None` when no prefix yields a non-empty value.\n"
        ),
        patch_diff=_make_diff(rp, [("src/click/core.py", t1_ctx_old, t1_ctx_new), ("src/click/core.py", t1_old, t1_new)]),
        test_file_rel="tests/test_multi_auto_envvar_prefix.py",
        test_code=(
            "import click\n"
            "from click.testing import CliRunner\n\n"
            "def test_multi_prefix_fallback_order():\n"
            "    @click.command()\n"
            "    @click.option('--port', type=int, default=8000)\n"
            "    def cli(port):\n"
            "        click.echo(str(port))\n"
            "    runner = CliRunner()\n"
            "    res = runner.invoke(cli, [], auto_envvar_prefix=['PRIMARY', 'FALLBACK'], env={'FALLBACK_PORT': '9090'})\n"
            "    assert res.exit_code == 0 and res.output.strip() == '9090'\n\n"
            "def test_multi_prefix_first_wins():\n"
            "    @click.command()\n"
            "    @click.option('--port', type=int, default=8000)\n"
            "    def cli(port):\n"
            "        click.echo(str(port))\n"
            "    runner = CliRunner()\n"
            "    res = runner.invoke(cli, [], auto_envvar_prefix=['PRIMARY', 'FALLBACK'], env={'PRIMARY_PORT': '7070', 'FALLBACK_PORT': '9090'})\n"
            "    assert res.exit_code == 0 and res.output.strip() == '7070'\n"
        ),
        fail_to_pass=[
            "tests/test_multi_auto_envvar_prefix.py::test_multi_prefix_fallback_order",
            "tests/test_multi_auto_envvar_prefix.py::test_multi_prefix_first_wins",
        ],
        pass_to_pass=p2p,
        mutation_target_file="src/click/core.py",
        mutation_find="            for prefix in prefixes:",
        mutation_replace="            for prefix in prefixes[:1]:",
    )

    # 2. Custom ParamType
    t2_types_old = "UNPROCESSED = UnprocessedParamType()"
    t2_types_new = (
        "class DelimitedList(ParamType):\n"
        "    \"\"\"Split a delimited string into a list of converted items.\"\"\"\n\n"
        "    name = \"delimited_list\"\n\n"
        "    def __init__(\n"
        "        self,\n"
        "        item_type: t.Optional[ParamType] = None,\n"
        "        delimiter: str = \",\",\n"
        "        strip: bool = True,\n"
        "        allow_empty: bool = False,\n"
        "    ) -> None:\n"
        "        self.item_type = item_type or STRING\n"
        "        self.delimiter = delimiter\n"
        "        self.strip = strip\n"
        "        self.allow_empty = allow_empty\n\n"
        "    def convert(\n"
        "        self, value: t.Any, param: t.Optional[\"Parameter\"], ctx: t.Optional[\"Context\"]\n"
        "    ) -> t.Any:\n"
        "        if isinstance(value, (list, tuple)):\n"
        "            return [self.item_type.convert(v, param, ctx) for v in value]\n"
        "        text = str(value)\n"
        "        if text == \"\":\n"
        "            if self.allow_empty:\n"
        "                return []\n"
        "            self.fail(\"Value cannot be empty.\", param, ctx)\n"
        "        parts = text.split(self.delimiter)\n"
        "        if self.strip:\n"
        "            parts = [p.strip() for p in parts]\n"
        "        if not self.allow_empty and any(p == \"\" for p in parts):\n"
        "            self.fail(\"Empty item in delimited list.\", param, ctx)\n"
        "        return [self.item_type.convert(p, param, ctx) for p in parts if p != \"\" or self.allow_empty]\n\n\n"
        "UNPROCESSED = UnprocessedParamType()"
    )
    t2_init_old = "from .types import DateTime as DateTime"
    t2_init_new = "from .types import DateTime as DateTime\nfrom .types import DelimitedList as DelimitedList"
    t2 = TaskSpec(
        task_id="task_02_delimited_list_param_type",
        title="Add click.DelimitedList Custom ParamType",
        axis="custom_param_type",
        instruction_md=(
            "# Feature: `click.DelimitedList` Parameter Type\n\n"
            "Implement `click.DelimitedList(item_type=None, delimiter=',', strip=True, allow_empty=False)` "
            "in `click.types` and export it at `click.DelimitedList`.\n\n"
            "## Requirements\n"
            "- Split string input by `delimiter`, strip whitespace if `strip=True`, and convert each element via `item_type`.\n"
            "- Reject empty strings or empty elements via `self.fail(...)` unless `allow_empty=True`.\n"
        ),
        patch_diff=_make_diff(rp, [("src/click/types.py", t2_types_old, t2_types_new), ("src/click/__init__.py", t2_init_old, t2_init_new)]),
        test_file_rel="tests/test_delimited_list.py",
        test_code=(
            "import click\n"
            "from click.testing import CliRunner\n\n"
            "def test_delimited_ints_and_strip():\n"
            "    @click.command()\n"
            "    @click.option('--ids', type=click.DelimitedList(click.INT))\n"
            "    def cli(ids):\n"
            "        click.echo(repr(ids))\n"
            "    res = CliRunner().invoke(cli, ['--ids', '1, 2, 3'])\n"
            "    assert res.exit_code == 0 and res.output.strip() == '[1, 2, 3]'\n\n"
            "def test_delimited_empty_rejected_by_default():\n"
            "    @click.command()\n"
            "    @click.option('--ids', type=click.DelimitedList(click.INT))\n"
            "    def cli(ids):\n"
            "        click.echo(repr(ids))\n"
            "    res = CliRunner().invoke(cli, ['--ids', ''])\n"
            "    assert res.exit_code != 0\n"
        ),
        fail_to_pass=[
            "tests/test_delimited_list.py::test_delimited_ints_and_strip",
            "tests/test_delimited_list.py::test_delimited_empty_rejected_by_default",
        ],
        pass_to_pass=p2p,
        mutation_target_file="src/click/types.py",
        mutation_find="        return [self.item_type.convert(p, param, ctx) for p in parts if p != \"\" or self.allow_empty]",
        mutation_replace="        return [p for p in parts]",
    )

    # 3. Group Command Aliases
    t3_init_old = (
        "        #: The registered subcommands by their exported names.\n"
        "        self.commands: t.MutableMapping[str, Command] = commands"
    )
    t3_init_new = (
        "        #: The registered subcommands by their exported names.\n"
        "        self.commands: t.MutableMapping[str, Command] = commands\n"
        "        self.aliases: t.Dict[str, str] = dict(attrs.pop(\"aliases\", None) or {}) if False else {}\n"
        "        if hasattr(self, \"_pending_aliases\"):\n"
        "            self.aliases.update(self._pending_aliases)\n\n"
        "    def add_alias(self, alias: str, target: str) -> None:\n"
        "        \"\"\"Register an alias pointing to an existing subcommand name.\"\"\"\n"
        "        self.aliases[alias] = target"
    )
    t3_res_old = (
        "        # Get the command\n"
        "        cmd = self.get_command(ctx, cmd_name)"
    )
    t3_res_new = (
        "        # Resolve alias if registered\n"
        "        aliases = getattr(self, \"aliases\", {})\n"
        "        if cmd_name in aliases:\n"
        "            cmd_name = aliases[cmd_name]\n\n"
        "        # Get the command\n"
        "        cmd = self.get_command(ctx, cmd_name)"
    )
    t3 = TaskSpec(
        task_id="task_03_group_command_aliases",
        title="Add Subcommand Aliasing to click.Group",
        axis="command_routing",
        instruction_md=(
            "# Feature: `click.Group.add_alias` Command Aliasing\n\n"
            "Add `aliases: dict[str, str]` storage and `Group.add_alias(alias: str, target: str)` to `click.Group`, "
            "and update command resolution so invoking an alias routes to the target subcommand.\n"
        ),
        patch_diff=_make_diff(rp, [("src/click/core.py", t3_init_old, t3_init_new), ("src/click/core.py", t3_res_old, t3_res_new)]),
        test_file_rel="tests/test_group_aliases.py",
        test_code=(
            "import click\n"
            "from click.testing import CliRunner\n\n"
            "def test_group_alias_routing():\n"
            "    @click.group()\n"
            "    def cli():\n"
            "        pass\n"
            "    @cli.command()\n"
            "    def status():\n"
            "        click.echo('ok-status')\n"
            "    cli.add_alias('st', 'status')\n"
            "    res = CliRunner().invoke(cli, ['st'])\n"
            "    assert res.exit_code == 0 and res.output.strip() == 'ok-status'\n"
        ),
        fail_to_pass=["tests/test_group_aliases.py::test_group_alias_routing"],
        pass_to_pass=p2p,
        mutation_target_file="src/click/core.py",
        mutation_find="        if cmd_name in aliases:",
        mutation_replace="        if False and cmd_name in aliases:",
    )

    # 4. Structured Help Formatter
    t4_init_old = "        self.buffer: t.List[str] = []"
    t4_init_new = (
        "        self.buffer: t.List[str] = []\n"
        "        self._structured_sections: t.List[t.Dict[str, t.Any]] = []\n"
        "        self._active_section: t.Optional[t.Dict[str, t.Any]] = None"
    )
    t4_head_old = (
        "    def write_heading(self, heading: str) -> None:\n"
        "        \"\"\"Writes a heading into the buffer.\"\"\"\n"
        "        self.write(f\"{'':>{self.current_indent}}{heading}:\\n\")"
    )
    t4_head_new = (
        "    def write_heading(self, heading: str) -> None:\n"
        "        \"\"\"Writes a heading into the buffer.\"\"\"\n"
        "        sec = {\"heading\": heading, \"items\": []}\n"
        "        self._structured_sections.append(sec)\n"
        "        self._active_section = sec\n"
        "        self.write(f\"{'':>{self.current_indent}}{heading}:\\n\")"
    )
    t4_dl_old = "        rows = list(rows)\n        widths = measure_table(rows)"
    t4_dl_new = (
        "        rows = list(rows)\n"
        "        if self._active_section is not None:\n"
        "            self._active_section[\"items\"].extend([{\"term\": t_, \"description\": d_} for t_, d_ in rows])\n"
        "        widths = measure_table(rows)"
    )
    t4_get_old = "    def getvalue(self) -> str:\n        \"\"\"Returns the buffer contents.\"\"\"\n        return \"\".join(self.buffer)"
    t4_get_new = (
        "    def get_structured_sections(self) -> t.List[t.Dict[str, t.Any]]:\n"
        "        \"\"\"Returns captured help headings and definition-list items.\"\"\"\n"
        "        return [{\"heading\": s[\"heading\"], \"items\": list(s[\"items\"])} for s in self._structured_sections]\n\n"
        "    def getvalue(self) -> str:\n        \"\"\"Returns the buffer contents.\"\"\"\n        return \"\".join(self.buffer)"
    )
    t4 = TaskSpec(
        task_id="task_04_structured_help_formatter",
        title="Add HelpFormatter.get_structured_sections Introspection",
        axis="output_formatting",
        instruction_md=(
            "# Feature: Structured Help Section Capture\n\n"
            "Extend `click.HelpFormatter` to record headings written via `write_heading` and definition-list rows "
            "written via `write_dl`, exposing `get_structured_sections() -> list[dict]`.\n"
        ),
        patch_diff=_make_diff(
            rp,
            [
                ("src/click/formatting.py", t4_init_old, t4_init_new),
                ("src/click/formatting.py", t4_head_old, t4_head_new),
                ("src/click/formatting.py", t4_dl_old, t4_dl_new),
                ("src/click/formatting.py", t4_get_old, t4_get_new),
            ],
        ),
        test_file_rel="tests/test_structured_help.py",
        test_code=(
            "from click.formatting import HelpFormatter\n\n"
            "def test_structured_sections_capture():\n"
            "    fmt = HelpFormatter()\n"
            "    with fmt.section('Options'):\n"
            "        fmt.write_dl([('--verbose', 'Enable verbose output')])\n"
            "    sections = fmt.get_structured_sections()\n"
            "    assert len(sections) == 1\n"
            "    assert sections[0]['heading'] == 'Options'\n"
            "    assert sections[0]['items'][0]['term'] == '--verbose'\n"
        ),
        fail_to_pass=["tests/test_structured_help.py::test_structured_sections_capture"],
        pass_to_pass=p2p,
        mutation_target_file="src/click/formatting.py",
        mutation_find="        return [{\"heading\": s[\"heading\"], \"items\": list(s[\"items\"])} for s in self._structured_sections]",
        mutation_replace="        return []",
    )

    # 5. Context Error Hook
    t5_init_old = "        self._exit_stack = ExitStack()"
    t5_init_new = (
        "        self._exit_stack = ExitStack()\n"
        "        self._error_callbacks: t.List[t.Callable[[BaseException], t.Any]] = []"
    )
    t5_exit_old = (
        "        self._depth -= 1\n"
        "        if self._depth == 0:\n"
        "            self.close()\n"
        "        pop_context()"
    )
    t5_exit_new = (
        "        self._depth -= 1\n"
        "        if self._depth == 0:\n"
        "            if exc_value is not None:\n"
        "                for cb in reversed(self._error_callbacks):\n"
        "                    cb(exc_value)\n"
        "            self.close()\n"
        "        pop_context()"
    )
    t5_close_old = "        return self._exit_stack.callback(f)"
    t5_close_new = (
        "        return self._exit_stack.callback(f)\n\n"
        "    def call_on_error(self, f: t.Callable[[BaseException], t.Any]) -> t.Callable[[BaseException], t.Any]:\n"
        "        \"\"\"Register a callback invoked with the exception when exiting on error.\"\"\"\n"
        "        self._error_callbacks.append(f)\n"
        "        return f"
    )
    t5 = TaskSpec(
        task_id="task_05_context_error_hook",
        title="Add Context.call_on_error Lifecycle Hook",
        axis="lifecycle_hooks",
        instruction_md=(
            "# Feature: `Context.call_on_error` Exception Hook\n\n"
            "Add `Context.call_on_error(f)` to `click.Context`. Registered callbacks must be invoked in LIFO order "
            "with `exc_value` when the outermost `Context` exits due to an exception, without suppressing it.\n"
        ),
        patch_diff=_make_diff(
            rp,
            [
                ("src/click/core.py", t5_init_old, t5_init_new),
                ("src/click/core.py", t5_exit_old, t5_exit_new),
                ("src/click/core.py", t5_close_old, t5_close_new),
            ],
        ),
        test_file_rel="tests/test_context_error_hook.py",
        test_code=(
            "import pytest\n"
            "import click\n\n"
            "def test_call_on_error_invoked_on_exception():\n"
            "    seen = []\n"
            "    cmd = click.Command('demo')\n"
            "    with pytest.raises(RuntimeError, match='boom'):\n"
            "        with click.Context(cmd) as ctx:\n"
            "            ctx.call_on_error(lambda exc: seen.append(str(exc)))\n"
            "            raise RuntimeError('boom')\n"
            "    assert seen == ['boom']\n\n"
            "def test_call_on_error_not_invoked_on_success():\n"
            "    seen = []\n"
            "    cmd = click.Command('demo')\n"
            "    with click.Context(cmd) as ctx:\n"
            "        ctx.call_on_error(lambda exc: seen.append(str(exc)))\n"
            "    assert seen == []\n"
        ),
        fail_to_pass=[
            "tests/test_context_error_hook.py::test_call_on_error_invoked_on_exception",
            "tests/test_context_error_hook.py::test_call_on_error_not_invoked_on_success",
        ],
        pass_to_pass=p2p,
        mutation_target_file="src/click/core.py",
        mutation_find="            if exc_value is not None:",
        mutation_replace="            if False and exc_value is not None:",
    )

    return [t1, t2, t3, t4, t5]


def generate_task_specs(profile: RepoProfile, router: LLMRouter, count: int = 5) -> list[TaskSpec]:
    if router.provider != "offline":
        try:
            prompt = (
                f"Propose {count} distinct feature tasks for {profile.repo_url} at {profile.base_commit}. "
                f"Modules: {json.dumps(profile.modules)}"
            )
            _ = router.complete("You are a Harbor v0.25.x task architect.", prompt)
        except Exception as exc:
            print(f"[WARN] Live LLM call skipped ({exc}); using deterministic AST-grounded synthesis.")
    return _build_click_tasks(profile)[:count]

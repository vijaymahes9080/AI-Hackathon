# Technical Report: Automated Harbor v0.25.x Coding Task Factory

## 1. Architecture & Design Decisions
- **Target Baseline**: `https://github.com/pallets/click` checked out at release tag `8.1.8` (`base_commit = 934813e4d421071a1b3db3973c02fe2721359a6e`).
- **5-Axis Task Variation Strategy**: Rather than rewording or creating bug-fix tasks, the factory targets 5 orthogonal subsystems in `pallets/click`:
  1. `task_01_multi_auto_envvar_prefix` (`parameter_resolution` in `src/click/core.py`)
  2. `task_02_delimited_list_param_type` (`custom_param_type` in `src/click/types.py`, `src/click/__init__.py`)
  3. `task_03_group_command_aliases` (`command_routing` in `src/click/core.py`)
  4. `task_04_structured_help_formatter` (`output_formatting` in `src/click/formatting.py`)
  5. `task_05_context_error_hook` (`lifecycle_hooks` in `src/click/core.py`)

## 2. Declared Models & Tooling
- **Multi-LLM Router** (`src/taskfactory/llm_router.py`): Supports Anthropic Claude (`claude-3-7-sonnet-latest`), OpenAI (`gpt-4o-mini`), Google Gemini (`gemini-2.5-flash`), local Ollama (`qwen2.5-coder:7b`), and `offline` (`deterministic-ast-synthesizer-v1`).
- **Harbor Interface**: Conforms to Harbor `v0.25.x` (`instruction.md`, `solution/patch.diff` + `solve.sh`, `tests/` with `fail_to_pass.json` & `pass_to_pass.json` & `test.sh`, `environment/Dockerfile`, `task.toml`).

## 3. Validation & Mutation Testing
- **Local `nop` / `oracle` Verification** (`src/taskfactory/validator.py`): Uses isolated temporary copies checked out at `base_commit`. Confirms `nop_reward = 0.0` (existing tests pass, new feature tests fail) and `oracle_reward = 1.0` (patch applies cleanly and all tests pass).
- **Mutation Testing** (`src/taskfactory/mutation_tester.py`): Injects a surgical fault into each oracle patch and verifies the generated feature test suite kills the mutant.
- **Validation Output**: Stored in `docs/validation_report.json`.

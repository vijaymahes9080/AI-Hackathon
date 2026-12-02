# Automated Harbor v0.25.x Coding Task Factory (`Team Solve Marker`)

**Innodata AI Hackathon — Track 1: Coding Task Factory**

An automated, repeatable Python 3.12+ pipeline that ingests `pallets/click` at a verified baseline commit (`8.1.8`), indexes its AST and `pytest` suite, and synthesizes **5 substantively distinct, Harbor v0.25.x–compliant feature-development task packages** (`instruction.md`, `solution/`, `tests/`, `environment/Dockerfile`, `task.toml`).

## Team
- **Team Name**: Solve Marker
- **Team Leader**: Vijay pradhap S
- **Members**: Maheswari M, Rajeshwari M

## Quickstart

```powershell
# 1. Create virtual environment & install dependencies
python -m venv .venv
.\.venv\Scripts\pip install -e .

# 2. Clone pallets/click at verified baseline tag 8.1.8
git clone --branch 8.1.8 --depth 1 https://github.com/pallets/click repos/click

# 3. Configure API keys (optional; supports offline mode with zero API cost)
copy .env.example .env

# 4. Generate 5 Harbor task packages + run local nop/oracle & mutation validation
.\.venv\Scripts\taskfactory generate --repo-path repos/click --provider offline --count 5 --validate --mutate

# 5. Run unit tests
.\.venv\Scripts\pytest tests/test_taskfactory.py -v
```

## Multi-LLM Provider Support
Pass `--provider claude | openai | gemini | ollama | offline` to `taskfactory generate`.

## Harbor Docker Validation (Optional / Judge Environment)
When Docker is running:
```powershell
.\scripts\run_harbor_validation.ps1
```

# Master-Level Round 1 PPTX Generation & Evaluation Prompt

Use this prompt to generate or audit the Round 1 presentation while strictly preserving the official hackathon template and meeting a **20+ years senior academic & technical evaluator** standard.

---

## Master Prompt

```text
Enhance and professionally refine the PowerPoint presentation (`Innodata_Round1_Official_Filled.pptx`) built from `round1_template.pptx` to meet the evaluation standards of a senior academic and technical evaluator with 20+ years of experience.

STRICT TEMPLATE CONSTRAINTS:
- Preserve 100% of `round1_template.pptx` (backgrounds, theme, colour scheme, slide dimensions, and visual identity).
- Remove only the empty trailing Slide 11.
- Do NOT invent fabricated metrics, fake API dollar costs, or unverified test counts.
- Maintain <= 60 words per slide, zero shape overflows, consistent footers, slide numbers (1-10), alt text (`descr`), core metadata, and presenter speaker notes on every slide.

TEAM & PROJECT CONTEXT:
- Team Name: Solve Marker
- Team Leader: Vijay pradhap S (Leader)
- Team Members: Maheswari M, Rajeshwari M
- Track: Track 1 — Coding Task Factory
- Target Repository: https://github.com/pallets/click (Python / pytest, extensible to colinhacks/zod and open-source-parsers/jsoncpp)
- Framework: Harbor v0.25.x (`nop` = 0.0, `oracle` = 1.0)
- LLM Support: Provider-agnostic router (Anthropic Claude, OpenAI, Google Gemini, local Ollama + deterministic offline mode)

SLIDE-BY-SLIDE STRUCTURE:
1. Title & Team Info: Team Solve Marker, members, and Track 1 Problem Statement.
2. Executive Overview: Core methodology, Harbor package anatomy, and integrity invariants.
3. Opportunity & USP: Differentiation vs. static benchmarks, AST-grounded synthesis, and mutation-based test adequacy.
4. Key Capabilities: 6 structured technical modules (Baseline Pinning, AST Profiling, 5-Axis Variation, Harbor Synthesis, Dual-Gate Validation, Mutation QA).
5. Process Flow: 7-stage deterministic pipeline from `git clone` to mutation verification.
6. CLI & Validation Interface: Reproducible CLI invocation and 5-task validation matrix.
7. System Architecture: 4-layer separation of concerns (Ingestion, Multi-LLM Router, Harbor Synthesizer, Verification Engine).
8. Technology Stack: Python 3.12+, AST, Git, Harbor v0.25.x, Docker-ready specs, pytest, Multi-LLM adapters.
9. Resource & Cost Model: Relative API cost/latency profile (no fabricated dollar claims), $0 local Ollama/offline mode, and AST token pruning.
10. Deliverables & Evaluation Alignment: Runnable source code, 5 Harbor packages, validation logs, technical report, and walkthrough demo.
```

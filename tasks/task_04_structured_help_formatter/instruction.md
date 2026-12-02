# Feature: Structured Help Section Capture

Extend `click.HelpFormatter` to record headings written via `write_heading` and definition-list rows written via `write_dl`, exposing `get_structured_sections() -> list[dict]`.

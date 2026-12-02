# Feature: `click.DelimitedList` Parameter Type

Implement `click.DelimitedList(item_type=None, delimiter=',', strip=True, allow_empty=False)` in `click.types` and export it at `click.DelimitedList`.

## Requirements
- Split string input by `delimiter`, strip whitespace if `strip=True`, and convert each element via `item_type`.
- Reject empty strings or empty elements via `self.fail(...)` unless `allow_empty=True`.

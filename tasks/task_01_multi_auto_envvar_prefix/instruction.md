# Feature: Multi-Prefix `auto_envvar_prefix` Fallback

Extend `click.Option.resolve_envvar_value` so `Context.auto_envvar_prefix` can be either a `str` (existing behavior) or a sequence of prefix strings (e.g. `["APP", "LEGACY"]`).

## Requirements
- Iterate prefixes in order and return the first non-empty `os.environ` value for `f"{prefix}_{self.name.upper()}"`. 
- Preserve existing precedence: explicit `envvar` always wins over `auto_envvar_prefix`.
- Return `None` when no prefix yields a non-empty value.

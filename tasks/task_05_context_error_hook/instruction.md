# Feature: `Context.call_on_error` Exception Hook

Add `Context.call_on_error(f)` to `click.Context`. Registered callbacks must be invoked in LIFO order with `exc_value` when the outermost `Context` exits due to an exception, without suppressing it.

import pytest
import click

def test_call_on_error_invoked_on_exception():
    seen = []
    cmd = click.Command('demo')
    with pytest.raises(RuntimeError, match='boom'):
        with click.Context(cmd) as ctx:
            ctx.call_on_error(lambda exc: seen.append(str(exc)))
            raise RuntimeError('boom')
    assert seen == ['boom']

def test_call_on_error_not_invoked_on_success():
    seen = []
    cmd = click.Command('demo')
    with click.Context(cmd) as ctx:
        ctx.call_on_error(lambda exc: seen.append(str(exc)))
    assert seen == []

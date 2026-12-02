import click
from click.testing import CliRunner

def test_multi_prefix_fallback_order():
    @click.command()
    @click.option('--port', type=int, default=8000)
    def cli(port):
        click.echo(str(port))
    runner = CliRunner()
    res = runner.invoke(cli, [], auto_envvar_prefix=['PRIMARY', 'FALLBACK'], env={'FALLBACK_PORT': '9090'})
    assert res.exit_code == 0 and res.output.strip() == '9090'

def test_multi_prefix_first_wins():
    @click.command()
    @click.option('--port', type=int, default=8000)
    def cli(port):
        click.echo(str(port))
    runner = CliRunner()
    res = runner.invoke(cli, [], auto_envvar_prefix=['PRIMARY', 'FALLBACK'], env={'PRIMARY_PORT': '7070', 'FALLBACK_PORT': '9090'})
    assert res.exit_code == 0 and res.output.strip() == '7070'

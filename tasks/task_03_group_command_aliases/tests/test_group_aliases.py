import click
from click.testing import CliRunner

def test_group_alias_routing():
    @click.group()
    def cli():
        pass
    @cli.command()
    def status():
        click.echo('ok-status')
    cli.add_alias('st', 'status')
    res = CliRunner().invoke(cli, ['st'])
    assert res.exit_code == 0 and res.output.strip() == 'ok-status'

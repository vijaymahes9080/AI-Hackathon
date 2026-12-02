import click
from click.testing import CliRunner

def test_delimited_ints_and_strip():
    @click.command()
    @click.option('--ids', type=click.DelimitedList(click.INT))
    def cli(ids):
        click.echo(repr(ids))
    res = CliRunner().invoke(cli, ['--ids', '1, 2, 3'])
    assert res.exit_code == 0 and res.output.strip() == '[1, 2, 3]'

def test_delimited_empty_rejected_by_default():
    @click.command()
    @click.option('--ids', type=click.DelimitedList(click.INT))
    def cli(ids):
        click.echo(repr(ids))
    res = CliRunner().invoke(cli, ['--ids', ''])
    assert res.exit_code != 0

# Feature: `click.Group.add_alias` Command Aliasing

Add `aliases: dict[str, str]` storage and `Group.add_alias(alias: str, target: str)` to `click.Group`, and update command resolution so invoking an alias routes to the target subcommand.

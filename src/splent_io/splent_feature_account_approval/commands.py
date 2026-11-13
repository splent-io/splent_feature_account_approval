"""
CLI commands contributed by splent_feature_account_approval.

These commands are auto-discovered by the framework and exposed in the
SPLENT CLI under the ``feature:account_approval`` group.

Usage::

    splent feature:account_approval hello
"""

import click


@click.command("hello")
def hello():
    """An example command. Replace it with your own."""
    click.echo("  Hello from splent_feature_account_approval!")


cli_commands = [hello]

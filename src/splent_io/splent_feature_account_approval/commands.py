"""CLI commands of splent_feature_account_approval (feature:account_approval)."""

import click
from flask.cli import with_appcontext


@click.command("pending")
@with_appcontext
def pending():
    """List the account requests waiting for an administrator."""
    from splent_io.splent_feature_account_approval.services import (
        AccountApprovalService,
    )

    service = AccountApprovalService()
    rows = service.pending()
    if not rows:
        click.echo("  No pending requests.")
    for r in rows:
        click.echo(f"  #{r.id}  {r.user.email:<35} {r.profile_label:<26} {r.full_name}")


cli_commands = [pending]

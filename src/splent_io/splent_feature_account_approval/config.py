"""
account_approval feature configuration.

ACCOUNT_APPROVAL_DOMAINS
    Comma-separated e-mail domains that may ask for an account, for example
    ``us.es,alum.us.es``. A subdomain counts (``lsi.us.es`` matches
    ``us.es``). Empty lets any address ask.
"""

import os


def inject_config(app):
    app.config.update(
        {
            "ACCOUNT_APPROVAL_DOMAINS": os.getenv("ACCOUNT_APPROVAL_DOMAINS", ""),
        }
    )

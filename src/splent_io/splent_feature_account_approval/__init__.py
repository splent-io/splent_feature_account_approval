"""account_approval: a sign-up files a request, an administrator decides.

Accounts made by the sign-up form start switched off. The request (name,
who they are, what for) waits on the Administration screen, and approving
it switches the account on and sends ``account-approved`` (see signals.py),
which other features use to give the person what they need.
"""

from flask import g, session
from flask_babel import gettext as _
from flask_babel import lazy_gettext as _l
from markupsafe import Markup
from splent_framework.blueprints.base_blueprint import create_blueprint
from splent_framework.hooks.template_hooks import register_template_hook
from splent_framework.nav.menu_registry import register_menu_item
from splent_framework.services.service_locator import register_service

from splent_io.splent_feature_account_approval.services import (
    AccountApprovalService,
    allowed_domains,
)

account_approval_bp = create_blueprint(__name__)


def init_feature(app):
    register_service(app, "AccountApprovalService", AccountApprovalService)
    # A sign-up here asks for an account rather than opening one: signup
    # then says «Request access» wherever it said «Sign up».
    app.config.setdefault("SIGNUP_BY_REQUEST", True)
    _ask_at_signup()
    _register_menu()
    register_template_hook("signup.form_fields", _signup_notice)
    app.after_request(_signup_messages)


def inject_context_vars(app):
    return {}


def _ask_at_signup():
    from splent_io.splent_feature_signup.forms import register_signup_field

    from splent_io.splent_feature_account_approval.forms import signup_fields

    for name, field, order in signup_fields():
        register_signup_field(name, field, order=order)


def _pending_count():
    return AccountApprovalService().count_pending()


def _register_menu():
    register_menu_item(
        "account_requests",
        _l("Access requests"),
        endpoint="account_approval.admin_requests",
        icon="user-check",
        section="admin",
        order=15,
        badge=_pending_count,
        match="account_approval.admin_",
    )


def _signup_notice():
    domains = allowed_domains()
    if not domains:
        return ""
    from splent_io.splent_feature_account_approval.i18n import or_list

    which = or_list("@" + d for d in domains)
    # Markup's % escapes the sentence, domains included.
    return Markup('<p class="text-muted small mb-3">%s</p>') % _(
        "Only %(domains)s addresses.", domains=which
    )


def _signup_messages(response):
    """Say what really happened after a sign-up.

    An account that does not open at once is told by signup that a
    confirmation link went to its address. Here it waits for an
    administrator instead, so that message is swapped for the right one on
    the way to the login page.
    """
    if not g.get("_account_approval_filed"):
        return response
    from splent_io.splent_feature_account_approval.signals import REQUEST_FILED

    flashes = [f for f in session.get("_flashes", []) if f[0] != "info"]
    flashes.append(("success", _(REQUEST_FILED)))
    session["_flashes"] = flashes
    return response

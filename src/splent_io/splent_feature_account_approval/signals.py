"""
Signals of the account_approval feature.

A sign-up no longer opens an account by itself: it files a request and the
account stays switched off until an administrator approves it.

``account-approved``
    Sent while a pending request becomes approved, with ``user`` and
    ``session``, from the same database flush that switches the account on
    (auth's ``user-enabled``). A receiver writes through ``session`` and
    never commits; work outside the database (provisioning a folder over
    SSH, a mail) is enqueued as a task, which waits for the commit::

        @connect_signal("account-approved", "splent_feature_lab_storage")
        def give_storage(sender, user, session, **kwargs):
            ...
"""

from flask import flash, g
from flask_babel import gettext
from splent_framework.db import db
from splent_framework.signals.signal_utils import connect_signal, define_signal

from splent_io.splent_feature_account_approval.i18n import N_, or_list
from splent_io.splent_feature_account_approval.models import (
    APPROVED,
    PENDING,
    PROFILES,
    AccountRequest,
)
from splent_io.splent_feature_account_approval.services import (
    allowed_domains,
    email_allowed,
)
from splent_io.splent_feature_auth.models import utcnow

account_approved = define_signal("account-approved", "splent_feature_account_approval")

#: What the visitor reads when their address is not one of the allowed.
DOMAIN_REFUSED = N_("Only %(domains)s addresses are accepted.")
#: What the visitor reads once the request is filed.
REQUEST_FILED = N_(
    "Request sent. You will be able to log in once an administrator approves it."
)


def _text(value, limit) -> str:
    return str(value or "").strip()[:limit]


@connect_signal("signup-submitting", "splent_feature_account_approval")
def check_domain(sender, form=None, **kwargs):
    """Refuse a sign-up from an address outside ACCOUNT_APPROVAL_DOMAINS."""
    email = (form or {}).get("email", "")
    if email_allowed(email):
        return True
    domains = or_list("@" + d for d in allowed_domains())
    flash(gettext(DOMAIN_REFUSED, domains=domains), "danger")
    return False


@connect_signal("user-registered", "splent_feature_account_approval")
def file_request(sender, user, **kwargs):
    """Keep the sign-up as a request and switch the account off until an
    administrator approves it.

    Only a sign-up carries the fields this feature adds to the form, so an
    account opened some other way (by an administrator) is left alone.
    """
    if "profile" not in kwargs:
        return
    if AccountRequest.query.filter_by(user_id=user.id).first() is None:
        profile = kwargs.get("profile")
        db.session.add(
            AccountRequest(
                user_id=user.id,
                full_name=_text(kwargs.get("full_name"), 120),
                profile=profile if profile in PROFILES else "otro",
                reason=_text(kwargs.get("reason"), 2000),
            )
        )
    if not user.is_disabled:
        user.disable()
    db.session.commit()
    g._account_approval_filed = True


@connect_signal("user-enabled", "splent_feature_account_approval")
def on_user_enabled(sender, user, session, **kwargs):
    """Switching the account on approves its request, wherever it is done
    (this feature's screen, the accounts screen, the terminal)."""
    with session.no_autoflush:
        req = session.query(AccountRequest).filter_by(user_id=user.id).first()
        if req is None or req.status == APPROVED:
            return
        req.status = APPROVED
        req.decided_at = utcnow()
        account_approved.send(sender, user=user, session=session)


@connect_signal("user-deleting", "splent_feature_account_approval")
def on_user_deleting(sender, user, session, **kwargs):
    with session.no_autoflush:
        for req in session.query(AccountRequest).filter_by(user_id=user.id).all():
            session.delete(req)
        for req in session.query(AccountRequest).filter_by(decided_by_id=user.id):
            req.decided_by_id = None


__all__ = ["account_approved", "PENDING"]

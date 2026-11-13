"""Who may ask for an account, and what an administrator decides."""

from flask import current_app
from splent_framework.db import db
from splent_framework.services.BaseService import BaseService

from splent_io.splent_feature_account_approval.models import (
    APPROVED,
    PENDING,
    REJECTED,
)
from splent_io.splent_feature_account_approval.repositories import (
    AccountRequestRepository,
)
from splent_io.splent_feature_auth.models import utcnow


def allowed_domains(app=None) -> list[str]:
    app = app or current_app
    raw = app.config.get("ACCOUNT_APPROVAL_DOMAINS", "") or ""
    return [d.strip().lower().lstrip("@") for d in raw.split(",") if d.strip()]


def email_allowed(email: str, app=None) -> bool:
    """True when the address's domain, or one it is a subdomain of, is
    listed. Every address passes when the list is empty."""
    domains = allowed_domains(app)
    if not domains:
        return True
    domain = (email or "").strip().lower().rpartition("@")[2]
    if not domain:
        return False
    return any(domain == d or domain.endswith("." + d) for d in domains)


class AccountApprovalService(BaseService):
    def __init__(self):
        super().__init__(AccountRequestRepository())

    def pending(self):
        return self.repository.pending()

    def count_pending(self) -> int:
        return self.repository.count_pending()

    def decided(self, limit=50):
        return self.repository.decided(limit)

    def for_user(self, user_id):
        return self.repository.by_user(user_id)

    def approve(self, request_id, admin):
        """Open the account. Enabling it is what approves the request (see
        signals.on_user_enabled), so enabling it from the accounts screen
        approves it too."""
        req = self.repository.get_by_id(request_id)
        if req is None or req.status != PENDING:
            return None
        req.decided_by_id = admin.id
        req.user.enable()
        db.session.commit()
        return req

    def reject(self, request_id, admin):
        req = self.repository.get_by_id(request_id)
        if req is None or req.status != PENDING:
            return None
        req.status = REJECTED
        req.decided_at = utcnow()
        req.decided_by_id = admin.id
        db.session.commit()
        return req

    def reopen(self, request_id):
        """Put a rejected request back in the queue."""
        req = self.repository.get_by_id(request_id)
        if req is None or req.status != REJECTED:
            return None
        req.status = PENDING
        req.decided_at = None
        req.decided_by_id = None
        db.session.commit()
        return req


__all__ = [
    "APPROVED",
    "AccountApprovalService",
    "allowed_domains",
    "email_allowed",
]

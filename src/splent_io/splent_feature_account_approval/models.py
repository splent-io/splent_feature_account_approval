"""An account request: who asked for an account, why, and what an
administrator decided. Times are UTC without the zone, like auth's."""

from flask_babel import gettext
from splent_framework.db import db

from splent_io.splent_feature_account_approval.i18n import N_
from splent_io.splent_feature_auth.models import utcnow

#: Profile code (stored) and its label (English, translated when shown).
PROFILES = {
    "lab": N_("Lab staff"),
    "doctorado": N_("PhD"),
    "tfg": N_("Bachelor's / Master's thesis"),
    "alumno": N_("Student (course)"),
    "otro": N_("Other"),
}

PENDING = "pending"
APPROVED = "approved"
REJECTED = "rejected"
STATUS_LABELS = {
    PENDING: N_("Pending"),
    APPROVED: N_("Approved"),
    REJECTED: N_("Rejected"),
}


class AccountRequest(db.Model):
    __tablename__ = "account_request"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    full_name = db.Column(db.String(120), nullable=False, default="")
    profile = db.Column(db.String(20), nullable=False, default="otro")
    reason = db.Column(db.Text, nullable=False, default="")
    status = db.Column(db.String(12), nullable=False, default=PENDING, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    decided_at = db.Column(db.DateTime)
    decided_by_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"))

    user = db.relationship("User", foreign_keys=[user_id])
    decided_by = db.relationship("User", foreign_keys=[decided_by_id])

    @property
    def profile_label(self) -> str:
        label = PROFILES.get(self.profile)
        return gettext(label) if label else self.profile

    @property
    def status_label(self) -> str:
        label = STATUS_LABELS.get(self.status)
        return gettext(label) if label else self.status

    def __repr__(self):
        return f"AccountRequest<{self.id} user={self.user_id} {self.status}>"

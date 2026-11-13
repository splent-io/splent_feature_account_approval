"""The administrators' screen: pending requests, approve or reject them."""

from flask import abort, flash, redirect, render_template, url_for
from flask_babel import gettext as _
from flask_login import current_user
from splent_framework.decorators.decorators import role_required
from splent_framework.roles import ADMIN_ROLES
from splent_framework.services.service_locator import service_proxy

from splent_io.splent_feature_account_approval import account_approval_bp
from splent_io.splent_feature_account_approval.forms import DecisionForm

approvals = service_proxy("AccountApprovalService")


@account_approval_bp.route("/admin/account-requests", methods=["GET"])
@role_required(*ADMIN_ROLES)
def admin_requests():
    return render_template(
        "account_approval/admin_requests.html",
        pending=approvals.pending(),
        decided=approvals.decided(),
        form=DecisionForm(),
    )


def _decide(action, request_id):
    form = DecisionForm()
    if not form.validate_on_submit():
        abort(400)
    req = action(request_id)
    return req


@account_approval_bp.route(
    "/admin/account-requests/<int:request_id>/approve", methods=["POST"]
)
@role_required(*ADMIN_ROLES)
def admin_approve(request_id):
    req = _decide(lambda rid: approvals.approve(rid, current_user), request_id)
    if req is None:
        flash(_("That request is no longer pending."), "warning")
    else:
        flash(
            _(
                "Account of %(email)s approved: they can log in now.",
                email=req.user.email,
            ),
            "success",
        )
    return redirect(url_for("account_approval.admin_requests"))


@account_approval_bp.route(
    "/admin/account-requests/<int:request_id>/reject", methods=["POST"]
)
@role_required(*ADMIN_ROLES)
def admin_reject(request_id):
    req = _decide(lambda rid: approvals.reject(rid, current_user), request_id)
    if req is None:
        flash(_("That request is no longer pending."), "warning")
    else:
        flash(_("Request of %(email)s rejected.", email=req.user.email), "info")
    return redirect(url_for("account_approval.admin_requests"))


@account_approval_bp.route(
    "/admin/account-requests/<int:request_id>/reopen", methods=["POST"]
)
@role_required(*ADMIN_ROLES)
def admin_reopen(request_id):
    req = _decide(approvals.reopen, request_id)
    if req is None:
        flash(_("Only a rejected request can be reopened."), "warning")
    else:
        flash(_("Request of %(email)s pending again.", email=req.user.email), "info")
    return redirect(url_for("account_approval.admin_requests"))

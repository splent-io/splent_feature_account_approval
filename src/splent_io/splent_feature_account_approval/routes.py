from flask import render_template
from splent_io.splent_feature_account_approval import account_approval_bp


@account_approval_bp.route("/account_approval", methods=["GET"])
def index():
    return render_template("account_approval/index.html")

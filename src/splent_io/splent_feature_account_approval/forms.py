from flask_wtf import FlaskForm
from wtforms import SubmitField


class SplentFeatureAccountApprovalForm(FlaskForm):
    submit = SubmitField("Save splent_feature_account_approval")

from flask_babel import lazy_gettext as _l
from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length

from splent_io.splent_feature_account_approval.models import PROFILES

FULL_NAME_ORDER = 10
PROFILE_ORDER = 300
REASON_ORDER = 310


def signup_fields():
    """The fields this feature adds to the sign-up form, with their order."""
    return [
        (
            "full_name",
            StringField(
                _l("Full name"),
                validators=[DataRequired(), Length(max=120)],
            ),
            FULL_NAME_ORDER,
        ),
        (
            "profile",
            SelectField(
                _l("Profile"),
                choices=[(code, _l(label)) for code, label in PROFILES.items()],
                validators=[DataRequired()],
            ),
            PROFILE_ORDER,
        ),
        (
            "reason",
            TextAreaField(
                _l("What for"),
                validators=[DataRequired(), Length(max=2000)],
            ),
            REASON_ORDER,
        ),
    ]


class DecisionForm(FlaskForm):
    """Only carries the CSRF token of the approve and reject buttons."""

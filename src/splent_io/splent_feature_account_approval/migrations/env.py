"""Alembic migration environment for splent_feature_account_approval."""

from splent_io.splent_feature_account_approval import models  # noqa
from splent_framework.migrations.feature_env import run_feature_migrations

FEATURE_NAME = "splent_feature_account_approval"
FEATURE_TABLES = {"account_request"}

run_feature_migrations(FEATURE_NAME, FEATURE_TABLES)

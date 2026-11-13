from splent_io.splent_feature_account_approval.models import AccountApproval
from splent_framework.repositories.BaseRepository import BaseRepository


class AccountApprovalRepository(BaseRepository):
    def __init__(self):
        super().__init__(AccountApproval)

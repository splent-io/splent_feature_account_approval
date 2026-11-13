from splent_io.splent_feature_account_approval.repositories import AccountApprovalRepository
from splent_framework.services.BaseService import BaseService


class AccountApprovalService(BaseService):
    def __init__(self):
        super().__init__(AccountApprovalRepository())

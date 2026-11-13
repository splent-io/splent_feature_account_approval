from splent_framework.repositories.BaseRepository import BaseRepository

from splent_io.splent_feature_account_approval.models import (
    PENDING,
    AccountRequest,
)


class AccountRequestRepository(BaseRepository):
    def __init__(self):
        super().__init__(AccountRequest)

    def by_user(self, user_id):
        return self.model.query.filter_by(user_id=user_id).first()

    def pending(self):
        return (
            self.model.query.filter_by(status=PENDING)
            .order_by(self.model.created_at)
            .all()
        )

    def count_pending(self) -> int:
        return self.model.query.filter_by(status=PENDING).count()

    def decided(self, limit=50):
        return (
            self.model.query.filter(self.model.status != PENDING)
            .order_by(self.model.decided_at.desc())
            .limit(limit)
            .all()
        )

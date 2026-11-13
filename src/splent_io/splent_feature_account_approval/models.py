from splent_framework.db import db


class AccountApproval(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    def __repr__(self):
        return f"AccountApproval<{self.id}>"

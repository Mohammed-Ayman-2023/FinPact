"""Settlement (FR-20, Phase 5). Owner: Haneen Abd El-Karim Mohamed.

Only read in Phase 4: confirmed settlements are part of the FR-12 balance formula and
lock editing of a shared expense (FR-09). Recording and confirming them is Phase 5.
"""
from extensions import db


class Settlement(db.Model):
    __tablename__ = "settlements"

    settlementId = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    settlementDate = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    status = db.Column(db.Enum("Pending", "Confirmed", "Rejected", name="settlement_status"),
                       nullable=False, default="Pending")
    sharedExpenseId = db.Column(db.Integer, db.ForeignKey("shared_expenses.sharedExpenseId"), nullable=False)
    payerId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False)
    receiverId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False)

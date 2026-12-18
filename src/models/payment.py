"""Payment toward a shared expense (FR-12). Owner: Haneen Abd El-Karim Mohamed."""
from extensions import db


class PaymentRecord(db.Model):
    __tablename__ = "payment_records"

    paymentId = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    paymentDate = db.Column(db.Date, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    sharedExpenseId = db.Column(db.Integer, db.ForeignKey("shared_expenses.sharedExpenseId"), nullable=False)
    payerId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False)

    payer = db.relationship("User")

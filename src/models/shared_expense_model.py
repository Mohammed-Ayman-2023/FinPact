"""Shared expense and its participants (FR-09, FR-10, FR-11, FR-12). Owner: Haneen Abd El-Karim Mohamed.

Every change that touches more than one row runs in ONE transaction (NFR-04):
it is committed at the end, or rolled back completely.
"""
from decimal import Decimal

from sqlalchemy.orm import selectinload

from extensions import db
from models.payment_model import PaymentRecord
from models.settlement_model import Settlement
from models.split_model import CENT, to_money
from models.shared_activity_model import log as log_activity
from patterns.split_strategy import SplitError, get_split_strategy

MIN_PARTICIPANTS = 2
MAX_PARTICIPANTS = 20


class SharedExpenseError(ValueError):
    """A business rule was broken; the message is shown to the user."""


class SharedExpense(db.Model):
    __tablename__ = "shared_expenses"

    sharedExpenseId = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    totalAmount = db.Column(db.Numeric(12, 2), nullable=False)
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    creatorId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False)

    creator = db.relationship("User")
    participants = db.relationship("SharedExpenseParticipant", back_populates="sharedExpense",
                                   cascade="all, delete-orphan", order_by="SharedExpenseParticipant.participantId")
    payments = db.relationship(PaymentRecord, order_by=PaymentRecord.paymentDate)
    settlements = db.relationship(Settlement)

    # ----------------------------------------------------------------- queries
    @property
    def participant_ids(self):
        return [p.userId for p in self.participants]

    def is_member(self, user_id):
        return user_id == self.creatorId or user_id in self.participant_ids

    def share_of(self, user_id):
        return next((p.shareAmount for p in self.participants if p.userId == user_id), Decimal("0"))

    @property
    def paid_total(self):
        return sum((p.amount for p in self.payments), Decimal("0"))

    @property
    def remaining_to_pay(self):
        return to_money(self.totalAmount) - self.paid_total

    def has_confirmed_settlement(self):
        return any(s.status == "Confirmed" for s in self.settlements)

    def can_edit(self, user_id):
        """FR-09: only the creator, and only until the first settlement is confirmed."""
        return user_id == self.creatorId and not self.has_confirmed_settlement()

    @classmethod
    def for_user(cls, user_id):
        """All shared expenses the user takes part in, newest first."""
        return db.session.scalars(
            db.select(cls)
            .join(SharedExpenseParticipant)
            .where(SharedExpenseParticipant.userId == user_id)
            # Load participants, payments and settlements in a few queries instead of
            # several per bill, so the Dashboard stays fast with many bills (NFR-01).
            .options(selectinload(cls.participants).selectinload(SharedExpenseParticipant.user),
                     selectinload(cls.payments), selectinload(cls.settlements))
            .order_by(cls.date.desc(), cls.sharedExpenseId.desc())
        ).all()

    # ----------------------------------------------------------------- rules
    @staticmethod
    def _check_participants(user_ids):
        if len(set(user_ids)) != len(user_ids):
            raise SharedExpenseError("The same person cannot be added twice.")
        if not MIN_PARTICIPANTS <= len(user_ids) <= MAX_PARTICIPANTS:
            raise SharedExpenseError(
                f"A shared expense needs {MIN_PARTICIPANTS} to {MAX_PARTICIPANTS} participants, the creator included.")

    @staticmethod
    def _build_shares(total, user_ids, creator_id, split_mode, custom_shares):
        """Delegate to the Strategy chosen by split_mode (Bonus 1D: patterns/split_strategy.py)."""
        try:
            return get_split_strategy(split_mode).split(total, user_ids, creator_id, custom_shares)
        except SplitError as e:
            raise SharedExpenseError(str(e))

    # ----------------------------------------------------------------- FR-09
    @classmethod
    def create_with_participants(cls, creator_id, title, total, date, description,
                                 participant_ids, split_mode="equal", custom_shares=None, payer_id=None):
        """Create the bill, its participants and shares, and the optional payment in one transaction."""
        user_ids = [creator_id] + [uid for uid in participant_ids if uid != creator_id]
        if len(user_ids) != len(set(user_ids)) or len(participant_ids) != len(set(participant_ids)):
            raise SharedExpenseError("The same person cannot be added twice.")
        cls._check_participants(user_ids)
        total = to_money(total)
        shares = cls._build_shares(total, user_ids, creator_id, split_mode, custom_shares)
        if payer_id and payer_id not in user_ids:
            raise SharedExpenseError("The person who paid must be a participant.")

        try:
            expense = cls(title=title.strip(), totalAmount=total, date=date,
                          description=(description or "").strip() or None, creatorId=creator_id)
            db.session.add(expense)
            db.session.flush()  # gives expense.sharedExpenseId without committing
            for uid in user_ids:
                expense.participants.append(SharedExpenseParticipant(userId=uid, shareAmount=shares[uid]))
            if payer_id:
                db.session.add(PaymentRecord(amount=total, paymentDate=date, description="Paid in full",
                                             sharedExpenseId=expense.sharedExpenseId, payerId=payer_id))
            log_activity(expense, creator_id, "created", f"{expense.title} · {total:,.2f} EGP · {len(user_ids)} people")
            db.session.commit()
            return expense
        except Exception:
            db.session.rollback()
            raise

    def update_details(self, editor_id, title, total, date, description, split_mode="equal", custom_shares=None):
        """FR-09 edit: creator only; shares are recalculated for the new total."""
        if not self.can_edit(editor_id):
            raise PermissionError("Only the creator can edit this shared expense.")
        total = to_money(total)
        if total < self.paid_total:
            raise SharedExpenseError(f"The total cannot be less than what was already paid ({self.paid_total:,.2f} EGP).")
        shares = self._build_shares(total, self.participant_ids, self.creatorId, split_mode, custom_shares)
        try:
            self.title = title.strip()
            self.totalAmount = total
            self.date = date
            self.description = (description or "").strip() or None
            for p in self.participants:
                p.shareAmount = shares[p.userId]
            log_activity(self, editor_id, "edited", f"{self.title} · {total:,.2f} EGP · {split_mode} split")
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

    # ----------------------------------------------------------------- FR-10
    def _resplit_equally(self, user_ids):
        shares = self._build_shares(self.totalAmount, user_ids, self.creatorId, "equal", None)
        for p in self.participants:
            p.shareAmount = shares[p.userId]

    def add_participant(self, editor_id, user):
        if not self.can_edit(editor_id):
            raise PermissionError("Only the creator can change participants.")
        if user.userId in self.participant_ids:
            raise SharedExpenseError(f"{user.name} is already a participant.")
        new_ids = self.participant_ids + [user.userId]
        self._check_participants(new_ids)
        try:
            self.participants.append(SharedExpenseParticipant(userId=user.userId, shareAmount=CENT))
            db.session.flush()
            self._resplit_equally(new_ids)
            log_activity(self, editor_id, "participant_added", user.name)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

    def remove_participant(self, editor_id, user_id):
        if not self.can_edit(editor_id):
            raise PermissionError("Only the creator can change participants.")
        if user_id == self.creatorId:
            raise SharedExpenseError("The creator cannot be removed.")
        if user_id not in self.participant_ids:
            raise SharedExpenseError("This person is not a participant.")
        if any(p.payerId == user_id for p in self.payments):
            raise SharedExpenseError("This person has recorded payments and cannot be removed.")
        new_ids = [uid for uid in self.participant_ids if uid != user_id]
        self._check_participants(new_ids)  # re-checks the minimum of 2
        try:
            participant = next(p for p in self.participants if p.userId == user_id)
            removed_name = participant.user.name if participant.user else f"user #{user_id}"
            self.participants.remove(participant)
            db.session.flush()
            self._resplit_equally(new_ids)
            log_activity(self, editor_id, "participant_removed", removed_name)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

    # ----------------------------------------------------------------- FR-12
    def add_payment(self, recorder_id, payer_id, amount, payment_date, description=None):
        """Record money paid toward the bill. The payer must be a participant; payments never exceed the total."""
        if not self.is_member(recorder_id):
            raise PermissionError("Only participants can record payments.")
        if payer_id not in self.participant_ids:
            raise SharedExpenseError("The payer must be a participant of this shared expense.")
        amount = to_money(amount)
        if amount > self.remaining_to_pay:
            raise SharedExpenseError(
                f"Payments cannot exceed the total. Only {self.remaining_to_pay:,.2f} EGP is left to pay.")
        try:
            payment = PaymentRecord(amount=amount, paymentDate=payment_date,
                                    description=(description or "").strip() or None,
                                    sharedExpenseId=self.sharedExpenseId, payerId=payer_id)
            db.session.add(payment)
            payer = next((p.user for p in self.participants if p.userId == payer_id), None)
            log_activity(self, recorder_id, "payment_recorded",
                         f"{payer.name if payer else 'A participant'} paid {amount:,.2f} EGP")
            db.session.commit()
            db.session.refresh(self)
            return payment
        except Exception:
            db.session.rollback()
            raise


class SharedExpenseParticipant(db.Model):
    __tablename__ = "shared_expense_participants"
    __table_args__ = (db.UniqueConstraint("sharedExpenseId", "userId", name="uq_participant"),)

    participantId = db.Column(db.Integer, primary_key=True)
    shareAmount = db.Column(db.Numeric(12, 2), nullable=False)
    sharedExpenseId = db.Column(db.Integer, db.ForeignKey("shared_expenses.sharedExpenseId", ondelete="CASCADE"),
                                nullable=False)
    userId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False, index=True)

    sharedExpense = db.relationship("SharedExpense", back_populates="participants")
    user = db.relationship("User")

from datetime import datetime
from extensions import db

def to_cents(amount):
    return int(round(float(amount) * 100))
class SharedGroup(db.Model):
    __tablename__ = "shared_groups"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    created_by = db.Column(db.String(80), nullable=False, default="Guest")
    created_at = db.Column(db.DateTime, default=datetime.now)
    # Member names stored as "Ali,Sara,Omar"
    members = db.Column(db.Text, nullable=False, default="")
    expenses = db.relationship(
        "SharedExpense",
        backref="group",
        cascade="all, delete-orphan",
        order_by="SharedExpense.date.desc()",
    )
    @staticmethod
    def parse_members(text):
        """Turn 'Ali, Sara, ali, Omar' into ['Ali', 'Sara', 'Omar'] (no duplicates)."""
        names = []
        seen = set()
        for part in (text or "").split(","):
            name = part.strip()
            if name and name.lower() not in seen:
                seen.add(name.lower())
                names.append(name)
        return names
    @property
    def member_list(self):
        return self.parse_members(self.members)
    @property
    def total_spent(self):
        return round(sum(expense.amount for expense in self.expenses), 2)
    def calculate_balances(self):
        """
        Return who owes whom, as a list of dicts:
            {"debtor": "Omar", "creditor": "Ali", "amount": 30.0}
        If Sara owes Ali 30 and Ali owes Sara 20, the result is
        just "Sara owes Ali 10".
        """
        owes = {}  # (debtor, creditor) -> cents
        for expense in self.expenses:
            for split in expense.splits:
                if split.is_paid or split.member_name == expense.paid_by:
                    continue
                key = (split.member_name, expense.paid_by)
                owes[key] = owes.get(key, 0) + to_cents(split.share_amount)
        balances = []
        for (debtor, creditor), cents in owes.items():
            opposite = owes.get((creditor, debtor), 0)
            net = cents - opposite
            if net > 0:  # only keep the winning direction
                balances.append(
                    {"debtor": debtor, "creditor": creditor, "amount": net / 100}
                )
        balances.sort(key=lambda item: item["amount"], reverse=True)
        return balances

    def settle_between(self, person_a, person_b):
        count = 0
        for expense in self.expenses:
            for split in expense.splits:
                if split.is_paid:
                    continue
                a_owes_b = split.member_name == person_a and expense.paid_by == person_b
                b_owes_a = split.member_name == person_b and expense.paid_by == person_a
                if a_owes_b or b_owes_a:
                    split.is_paid = True
                    count += 1
        return count
class SharedExpense(db.Model):
    __tablename__ = "shared_expenses"

    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey("shared_groups.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    paid_by = db.Column(db.String(80), nullable=False)
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, default="")

    splits = db.relationship(
        "ExpenseSplit",
        backref="expense",
        cascade="all, delete-orphan",
    )

    def split_equally(self, members=None):
        """
        Divide the amount equally between members.
        If it does not divide evenly, the first people get one extra cent,
        so the shares always add up to the exact amount.
        The person who paid is marked as already paid.
        """
        if members is None:
            members = self.group.member_list
        members = list(members)
        if not members:
            raise ValueError("Cannot split an expense between zero members.")

        total_cents = to_cents(self.amount)
        base, extra = divmod(total_cents, len(members))

        self.splits.clear()
        for index, name in enumerate(members):
            cents = base + (1 if index < extra else 0)
            self.splits.append(
                ExpenseSplit(
                    member_name=name,
                    share_amount=cents / 100,
                    is_paid=(name == self.paid_by),
                )
            )
        return list(self.splits)
class ExpenseSplit(db.Model):
    __tablename__ = "expense_splits"
    id = db.Column(db.Integer, primary_key=True)
    expense_id = db.Column(db.Integer, db.ForeignKey("shared_expenses.id"), nullable=False)
    member_name = db.Column(db.String(80), nullable=False)
    share_amount = db.Column(db.Float, nullable=False)
    is_paid = db.Column(db.Boolean, nullable=False, default=False)

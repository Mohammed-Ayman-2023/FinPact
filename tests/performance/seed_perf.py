"""NFR-01 data scale: ~100 users, 1,000 personal expenses for the test user, 100 shared expenses.

Run from src/ after `flask --app app init-db`:
    PYTHONPATH=. python ../tests/performance/seed_perf.py
Owner: Mohammed Ayman.
"""
import random
from datetime import date, timedelta
from decimal import Decimal

from app import create_app
from extensions import db
from models.personal_expense_model import PersonalExpense
from models.shared_expense_model import SharedExpense
from models.user_model import User

random.seed(203)
app = create_app("development")
with app.app_context():
    main_user = User.find_by_email("mohammed@finpact.com")
    users = [main_user]
    for i in range(97):
        user = User(name=f"Perf User {i}", email=f"perf{i}@finpact.com", passwordHash=main_user.passwordHash)
        db.session.add(user)
        users.append(user)
    db.session.commit()

    start = date.today() - timedelta(days=360)
    for i in range(1000):
        db.session.add(PersonalExpense(
            userId=main_user.userId,
            amount=Decimal(random.randint(500, 50000)) / 100,
            date=start + timedelta(days=random.randint(0, 359)),
            categoryId=random.randint(1, 7),
            description=f"perf expense {i}",
        ))
    db.session.commit()

    for i in range(100):
        others = random.sample([u.userId for u in users[1:]], 2)
        SharedExpense.create_with_participants(main_user.userId, f"Perf bill {i}", Decimal("300.00"),
                                               start + timedelta(days=i), None, others,
                                               payer_id=main_user.userId)

    count = lambda col: db.session.scalar(db.select(db.func.count(col)))  # noqa: E731
    print("users:", count(User.userId), "expenses:", count(PersonalExpense.expenseId),
          "shared:", count(SharedExpense.sharedExpenseId))

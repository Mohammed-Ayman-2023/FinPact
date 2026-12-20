"""Users and account settings (FR-01, FR-02, FR-21). Owner: Mohammed Ayman."""
from datetime import datetime

from extensions import db
from models.user_model import User
from repositories.base import SqlAlchemyRepository


class UserRepository(SqlAlchemyRepository):
    model = User

    def find_by_email(self, email):
        """Exact, case-insensitive match (emails are stored in lowercase)."""
        return self.scalar(db.select(User).where(User.email == User.normalize_email(email)))

    def create(self, name, email, password):
        user = User(name=name.strip(), email=User.normalize_email(email))
        user.set_password(password)
        return self.save(user)

    # ---------------------------------------------------------------- FR-21
    def update_name(self, user, name):
        try:
            user.name = name.strip()
            self.commit()
            return user
        except Exception:
            self.rollback()
            raise

    def change_password(self, user, new_password, now=None):
        """Store the new hash and the change time in one commit; older sessions become invalid."""
        try:
            user.set_password(new_password)
            user.passwordChangedAt = now or datetime.now()
            self.commit()
            return user
        except Exception:
            self.rollback()
            raise

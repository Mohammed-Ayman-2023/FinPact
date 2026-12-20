"""Users (FR-01, FR-02). Owner: Mohammed Ayman."""
from extensions import db
from models.user import User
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


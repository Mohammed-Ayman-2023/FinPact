"""User account (FR-01, FR-02). Owner: Mohammed Ayman."""
from flask_login import UserMixin

from extensions import db, login_manager
from patterns.password_hasher import get_password_hasher


class User(db.Model, UserMixin):
    __tablename__ = "users"

    userId = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    passwordHash = db.Column(db.String(255), nullable=False)
    # FR-21: set when the password changes; sessions started before it are ended (see controllers/auth/fr21_account_settings_controller.py).
    passwordChangedAt = db.Column(db.DateTime, nullable=True)

    # Flask-Login uses get_id() to store the user in the session.
    def get_id(self):
        return str(self.userId)

    def set_password(self, password):
        """Store only a salted bcrypt hash, never the password (NFR-02)."""
        self.passwordHash = get_password_hasher().hash(password)

    def check_password(self, password):
        return get_password_hasher().verify(self.passwordHash, password)

    @property
    def session_stamp(self):
        """FR-21: value kept in the session at login; it changes whenever the password changes."""
        return self.passwordChangedAt.isoformat(timespec="microseconds") if self.passwordChangedAt else ""

    @staticmethod
    def normalize_email(email):
        return (email or "").strip().lower()

    @classmethod
    def find_by_email(cls, email):
        """Exact, case-insensitive match (emails are stored in lowercase)."""
        return db.session.scalar(db.select(cls).where(cls.email == cls.normalize_email(email)))

    @classmethod
    def register(cls, name, email, password):
        user = cls(name=name.strip(), email=cls.normalize_email(email))
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    def __repr__(self):
        return f"<User {self.userId} {self.email}>"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

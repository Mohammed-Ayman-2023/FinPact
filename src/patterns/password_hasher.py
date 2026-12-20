"""ADAPTER pattern for password hashing (Bonus 1D, FR-01, FR-21, NFR-02). Owner: Mohammed Ayman.

The User model only needs two operations: hash(password) -> str and verify(hash, password) -> bool.
Flask-Bcrypt's own API is different (generate_password_hash returns bytes, check_password_hash takes
the arguments in its own order, and it needs a Flask app). BcryptPasswordHasher adapts that
third-party API to our PasswordHasher interface, so:
- the model never imports flask_bcrypt;
- tests or a future switch (e.g. Argon2) only need another adapter, set with set_password_hasher().
"""
from abc import ABC, abstractmethod

from extensions import bcrypt


class PasswordHasher(ABC):
    """Target interface the application depends on."""

    @abstractmethod
    def hash(self, password: str) -> str:
        raise NotImplementedError

    @abstractmethod
    def verify(self, password_hash: str, password: str) -> bool:
        raise NotImplementedError


class BcryptPasswordHasher(PasswordHasher):
    """Adapter: wraps the third-party Flask-Bcrypt object (the adaptee)."""

    def __init__(self, adaptee=bcrypt):
        self._bcrypt = adaptee

    def hash(self, password):
        return self._bcrypt.generate_password_hash(password).decode("utf-8")

    def verify(self, password_hash, password):
        if not password_hash:
            return False
        try:
            return self._bcrypt.check_password_hash(password_hash, password)
        except ValueError:  # malformed stored hash: treat as a wrong password, never crash
            return False


_hasher = BcryptPasswordHasher()


def get_password_hasher():
    return _hasher


def set_password_hasher(hasher):
    """Swap the implementation (used by tests and future migrations). Returns the previous one."""
    global _hasher
    previous, _hasher = _hasher, hasher
    return previous

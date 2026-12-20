"""Common repository operations (Bonus 1C). Owner: Mohammed Ayman."""
from extensions import db


class SqlAlchemyRepository:
    """Base class: one repository per model. Subclasses set `model` and add query methods."""

    model = None

    def __init__(self, session=None, model=None):
        # The session can be passed in (e.g. a test session); by default Flask-SQLAlchemy's.
        self._session = session
        if model is not None:
            self.model = model

    @property
    def session(self):
        return self._session if self._session is not None else db.session

    # ---------------------------------------------------------------- reads
    def get(self, entity_id):
        return self.session.get(self.model, entity_id)

    def scalars(self, statement):
        return self.session.scalars(statement).all()

    def scalar(self, statement):
        return self.session.scalar(statement)

    def paginate(self, statement, page, per_page):
        return db.paginate(statement, page=page, per_page=per_page, error_out=False)

    # ---------------------------------------------------------------- writes (one transaction)
    def add(self, entity):
        self.session.add(entity)
        return entity

    def delete(self, entity):
        self.session.delete(entity)

    def flush(self):
        self.session.flush()

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()

    def save(self, entity):
        """Add and commit; roll back and re-raise on any error."""
        try:
            self.add(entity)
            self.commit()
            return entity
        except Exception:
            self.rollback()
            raise

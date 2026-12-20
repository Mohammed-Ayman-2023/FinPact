"""FR-25 Shared-expense activity log (CONTROLLER, bonus). Owner: Haneen Abd El-Karim Mohamed.

Model: models/shared_activity_model.py (SharedActivity), repositories/activity_repository.py
View:  templates/shared/_fr25_activity_log_view.html (in the FR-13 detail page)
Entries are written by the models in the same transaction as each change; this controller only reads them.
"""
from repositories import ActivityRepository


def activity_for(bill):
    """The activity of one shared expense, newest first."""
    return ActivityRepository().for_bill(bill.sharedExpenseId)

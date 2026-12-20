"""FR-08 Search and filter expenses (CONTROLLER). Owner: Mohammed Ayman.

Model: repositories/expense_repository.py (filters on description, categories, dates, amounts)
View:  templates/expenses/_fr08_search_filter_view.html (included in the FR-06 history page)
Form:  forms/filter_form.py (FilterForm)
"""
from forms.filter_form import FilterForm


def read_filters(args):
    """Read the search and filter fields from the query string.

    Returns (form, filters, filtering): filters is the keyword dict for ExpenseRepository; filtering is True
    only when valid filters were sent. Invalid ranges keep their errors on the form and the normal history
    is listed.
    """
    form = FilterForm(args)
    if form.is_active() and form.validate():
        return form, form.filters(), True
    return form, {}, False

"""FR-07 Fixed expense categories (CONTROLLER). Owner: Jumana Mostafa Kamel.

Model: models/category_model.py (Category), repositories/category_repository.py
View:  templates/expenses/_fr07_category_select_view.html (category select in the FR-03 and FR-04 pages)
"""
from flask import jsonify
from flask_login import login_required

from controllers.expenses.expenses_blueprint import expenses_bp
from forms.expense_forms import category_choices
from repositories import CategoryRepository


def load_category_choices(form):
    """Load the fixed expense categories into the form."""

    form.categoryId.choices = category_choices()


# FR-07: Get the fixed expense categories
@expenses_bp.route("/categories", methods=["GET"])
@login_required
def get_categories():

    categories = CategoryRepository().all_ordered()

    return jsonify([
        category.to_dict()
        for category in categories
    ]), 200



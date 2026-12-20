"""Personal expense forms (FR-03, FR-04, FR-05, FR-07). Owner: Jumana Mostafa Kamel."""
from datetime import date
from decimal import Decimal

from flask_wtf import FlaskForm
from wtforms import (
    DecimalField,
    DateField,
    SelectField,
    TextAreaField,
    SubmitField
)
from wtforms.validators import (
    InputRequired,
    NumberRange,
    Optional,
    Length,
    ValidationError
)

from models.category_model import ExpenseCategory


def category_choices():
    """FR-07: the 7 fixed categories, in the A-10 order, for a dropdown."""
    return [
        (category.categoryId, category.name)
        for category in ExpenseCategory.all_ordered()
    ]


class PersonalExpenseForm(FlaskForm):

    amount = DecimalField(
        "Amount",
        validators=[
            InputRequired(
                message="Please enter the expense amount."
            ),
            NumberRange(
                min=Decimal("0.01"),
                max=Decimal("1000000.00"),
                message="Amount must be between 0.01 and 1,000,000."
            )
        ],
        places=2
    )

    date = DateField(
        "Date",
        format="%Y-%m-%d",
        default=date.today,
        validators=[
            InputRequired(
                message="Please select the expense date."
            )
        ]
    )

    def validate_amount(self, field):
        """CR-3: at most two decimal places."""

        if field.data is not None and field.data.as_tuple().exponent < -2:
            raise ValidationError(
                "Amount cannot have more than two decimal places."
            )

    def validate_date(self, field):
        """Reject expense dates later than today."""

        if field.data and field.data > date.today():
            raise ValidationError(
                "Expense date cannot be in the future."
            )

    description = TextAreaField(
        "Description",
        validators=[
            Optional(),
            Length(
                max=255,
                message="Description cannot exceed 255 characters."
            )
        ]
    )

    categoryId = SelectField(
        "Category",
        coerce=int,
        validators=[
            InputRequired(
                message="Please select a category."
            )
        ]
    )

    submit = SubmitField("Save Expense")


class DeleteExpenseForm(FlaskForm):

    submit = SubmitField("Confirm Delete")

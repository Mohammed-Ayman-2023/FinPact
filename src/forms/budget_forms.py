
"""Budget forms (FR-14 and FR-15)."""

import re
from datetime import date
from decimal import Decimal

from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    DecimalField,
    SelectField,
    HiddenField,
    SubmitField
)
from wtforms.validators import (
    InputRequired,
    NumberRange,
    ValidationError
)

from forms.expense_forms import category_choices


class BudgetForm(FlaskForm):
    """Form for creating or updating a monthly budget."""

    period = StringField(
        "Month",
        validators=[
            InputRequired(
                message="Please select a budget month."
            )
        ]
    )

    totalAmount = DecimalField(
        "Monthly Budget Amount",
        validators=[
            InputRequired(
                message="Please enter the budget amount."
            ),
            NumberRange(
                min=Decimal("0.01"),
                max=Decimal("1000000.00"),
                message="Budget must be between 0.01 and 1,000,000."
            )
        ]
    )

    confirm_update = HiddenField(default="")

    submit = SubmitField("Save Budget")

    def validate_period(self, field):
        """Accept YYYY-MM and reject past months."""

        if not field.data or not re.fullmatch(
            r"\d{4}-(0[1-9]|1[0-2])",
            field.data
        ):
            raise ValidationError(
                "Please enter a valid month in YYYY-MM format."
            )

        current_period = date.today().strftime("%Y-%m")

        if field.data < current_period:
            raise ValidationError(
                "Past months cannot be changed."
            )

    def validate_totalAmount(self, field):
        """Allow at most two decimal places."""

        if (
            field.data is not None
            and field.data.as_tuple().exponent < -2
        ):
            raise ValidationError(
                "Amount cannot have more than two decimal places."
            )


class LimitForm(FlaskForm):
    """Form for adding or updating a category spending limit."""

    categoryId = SelectField(
        "Category",
        coerce=int,
        validators=[
            InputRequired(
                message="Please select a category."
            )
        ]
    )

    limitAmount = DecimalField(
        "Category Limit Amount",
        validators=[
            InputRequired(
                message="Please enter the category limit."
            ),
            NumberRange(
                min=Decimal("0.01"),
                max=Decimal("1000000.00"),
                message="Limit must be between 0.01 and 1,000,000."
            )
        ]
    )

    submit = SubmitField("Save Limit")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.categoryId.choices = category_choices()

    def validate_limitAmount(self, field):
        """Allow at most two decimal places."""

        if (
            field.data is not None
            and field.data.as_tuple().exponent < -2
        ):
            raise ValidationError(
                "Amount cannot have more than two decimal places."
            )

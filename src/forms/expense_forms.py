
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
    DataRequired,
    NumberRange,
    Optional,
    Length,
    ValidationError
)


class PersonalExpenseForm(FlaskForm):

    amount = DecimalField(
        "Amount",
        validators=[
            DataRequired(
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
            DataRequired(
                message="Please select the expense date."
            )
        ]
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
            DataRequired(
                message="Please select a category."
            )
        ]
    )

    submit = SubmitField("Save Expense")


class DeleteExpenseForm(FlaskForm):

    submit = SubmitField("Confirm Delete")

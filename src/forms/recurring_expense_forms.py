
"""Forms for recurring monthly expenses (FR-23)."""

import re
from decimal import Decimal

from flask_wtf import FlaskForm
from wtforms import (
    DecimalField,
    IntegerField,
    SelectField,
    StringField,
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

from forms.expense_forms import category_choices


class RecurringExpenseForm(FlaskForm):
    amount = DecimalField(
        "Amount",
        places=2,
        validators=[
            InputRequired(),
            NumberRange(
                min=Decimal("0.01"),
                max=Decimal("1000000.00")
            )
        ]
    )

    categoryId = SelectField(
        "Category",
        coerce=int,
        validators=[InputRequired()]
    )

    description = TextAreaField(
        "Description",
        validators=[
            Optional(),
            Length(max=255)
        ]
    )

    dayOfMonth = IntegerField(
        "Day of month (1-28)",
        validators=[
            InputRequired(),
            NumberRange(min=1, max=28)
        ]
    )

    startPeriod = StringField(
        "Start month (YYYY-MM)",
        validators=[
            InputRequired(),
            Length(min=7, max=7)
        ]
    )

    submit = SubmitField("Save recurring expense")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.categoryId.choices = category_choices()

    def validate_startPeriod(self, field):
        value = field.data or ""

        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value):
            raise ValidationError(
                "Enter the start month as YYYY-MM."
            )

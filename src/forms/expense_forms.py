from datetime import date

from flask_wtf import FlaskForm
from wtforms import DecimalField, DateField, StringField, SelectField
from wtforms.validators import (
    DataRequired,
    NumberRange,
    Optional,
    Length,
    ValidationError,
)

from src.models.category import ExpenseCategory


def category_choices():
    return [
        (category.categoryId, category.name)
        for category in ExpenseCategory.all_ordered()
    ]


class ExpenseForm(FlaskForm):
    amount = DecimalField(
        "Amount",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0.01, max=1000000),
        ],
    )

    date = DateField(
        "Date",
        default=date.today,
        validators=[DataRequired()],
    )

    description = StringField(
        "Description",
        validators=[
            Optional(),
            Length(max=255),
        ],
    )

    categoryId = SelectField(
        "Category",
        coerce=int,
        validators=[DataRequired()],
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.categoryId.choices = category_choices()

    def validate_date(self, field):
        if field.data and field.data > date.today():
            raise ValidationError("Expense date cannot be in the future.")
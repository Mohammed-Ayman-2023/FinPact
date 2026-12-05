from datetime import date
from decimal import Decimal
from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    DecimalField,
    HiddenField,
    SelectField,
    SelectMultipleField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional, ValidationError
from wtforms.widgets import CheckboxInput, ListWidget
from models.shared_expense import SharedGroup
class GroupForm(FlaskForm):
    name = StringField("Group name", validators=[DataRequired(), Length(min=2, max=100)])
    members = TextAreaField(
        "Members (separated by commas)",
        validators=[DataRequired()],
        render_kw={"placeholder": "Ali, Sara, Omar"},
    )
    submit = SubmitField("Create group")

    def validate_members(self, field):
        names = SharedGroup.parse_members(field.data)
        if len(names) < 2:
            raise ValidationError("Please enter at least 2 different member names.")


class ExpenseForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=120)])
    amount = DecimalField(
        "Amount (EGP)",
        places=2,
        validators=[DataRequired(), NumberRange(min=Decimal("0.01"))],
    )
    paid_by = SelectField("Paid by", choices=[], validators=[DataRequired()])
    date = DateField("Date", default=date.today, validators=[DataRequired()])
    split_with = SelectMultipleField(
        "Split between",
        choices=[],
        validators=[DataRequired(message="Choose at least one person.")],
        widget=ListWidget(prefix_label=False),
        option_widget=CheckboxInput(),
    )
    description = TextAreaField("Description", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Add expense")
class SplitForm(FlaskForm):
    debtor = HiddenField(validators=[DataRequired()])
    creditor = HiddenField(validators=[DataRequired()])
    submit = SubmitField("mark as settled")

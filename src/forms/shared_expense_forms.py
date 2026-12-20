"""Shared expense and payment forms (FR-09, FR-11, FR-12). Owner: Haneen Abd El-Karim Mohamed.

Participants, custom shares and the payer are dynamic lists, so the controller reads them
from request.form and the Model checks them (FR-10, FR-11).
"""
from datetime import date
from decimal import Decimal

from flask_wtf import FlaskForm
from wtforms import DateField, DecimalField, RadioField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, InputRequired, Length, Optional, ValidationError

MIN_AMOUNT = Decimal("0.01")
MAX_AMOUNT = Decimal("1000000.00")


def valid_money(form, field):
    """CR-3: positive, at most 2 decimals, between 0.01 and 1,000,000.00."""
    value = field.data
    if value is None:
        return  # DataRequired / Optional decide about empty values
    if value.as_tuple().exponent < -2:
        raise ValidationError("Use at most 2 decimal places.")
    if value < MIN_AMOUNT or value > MAX_AMOUNT:
        raise ValidationError("Amount must be between 0.01 and 1,000,000.00 EGP.")


def not_in_future(form, field):
    if field.data and field.data > date.today():
        raise ValidationError("The date cannot be in the future.")


class SharedExpenseForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired("Title is required."),
                                             Length(1, 100, "Title must be 1 to 100 characters.")])
    totalAmount = DecimalField("Total amount (EGP)", places=2,
                               validators=[InputRequired("Total amount is required."), valid_money])
    date = DateField("Date", default=date.today, validators=[DataRequired("Date is required."), not_in_future])
    description = TextAreaField("Description (optional)", validators=[Optional(), Length(max=255)])
    split_mode = RadioField("Split", choices=[("equal", "Equal split"), ("custom", "Custom amounts")],
                            default="equal")
    submit = SubmitField("Save shared expense")


class PaymentForm(FlaskForm):
    payer = SelectField("Paid by", coerce=int, validators=[InputRequired("Choose who paid.")])
    amount = DecimalField("Amount (EGP)", places=2, validators=[InputRequired("Amount is required."), valid_money])
    paymentDate = DateField("Date", default=date.today, validators=[DataRequired(), not_in_future])
    description = StringField("Note (optional)", validators=[Optional(), Length(max=255)])
    submit = SubmitField("Record payment")


class SettlementForm(FlaskForm):
    """FR-20: record that I paid a participant back (no money is moved by FinPact)."""
    receiver = SelectField("Paid back to", coerce=int, validators=[InputRequired("Choose who you paid.")])
    amount = DecimalField("Amount (EGP)", places=2, validators=[InputRequired("Amount is required."), valid_money])
    submit = SubmitField("Record settlement")

"""Search and filter form for the expense history (FR-08). Owner: Mohammed Ayman."""
from flask_wtf import FlaskForm
from wtforms import DateField, DecimalField, SelectMultipleField, StringField
from wtforms.validators import Length, NumberRange, Optional

from forms.expense_forms import category_choices


class FilterForm(FlaskForm):
    class Meta:
        csrf = False  # GET form: filters stay in the URL and work with pagination

    q = StringField("Keyword", validators=[Optional(), Length(max=100)])
    categories = SelectMultipleField("Categories", coerce=int, validators=[Optional()])
    date_from = DateField("From", validators=[Optional()])
    date_to = DateField("To", validators=[Optional()])
    min_amount = DecimalField("Min (EGP)", places=2, validators=[Optional(), NumberRange(min=0)])
    max_amount = DecimalField("Max (EGP)", places=2, validators=[Optional(), NumberRange(min=0)])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.categories.choices = category_choices()

    def validate(self, extra_validators=None):
        ok = super().validate(extra_validators)
        if self.date_from.data and self.date_to.data and self.date_from.data > self.date_to.data:
            self.date_to.errors.append("'From' must not be after 'To'.")
            ok = False
        if (self.min_amount.data is not None and self.max_amount.data is not None
                and self.min_amount.data > self.max_amount.data):
            self.max_amount.errors.append("'Min' must not be greater than 'Max'.")
            ok = False
        return ok

    def is_active(self):
        return any([self.q.data, self.categories.data, self.date_from.data, self.date_to.data,
                    self.min_amount.data is not None, self.max_amount.data is not None])

    def filters(self):
        return dict(keyword=self.q.data or None, category_ids=self.categories.data or None,
                    date_from=self.date_from.data, date_to=self.date_to.data,
                    min_amount=self.min_amount.data, max_amount=self.max_amount.data)

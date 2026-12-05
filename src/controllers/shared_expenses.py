from functools import wraps
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from extensions import db
from forms.shared_expense_forms import ExpenseForm, GroupForm, SplitForm
from models.shared_expense import SharedExpense, SharedGroup
shared_expenses_bp = Blueprint("shared_expenses", __name__, url_prefix="/shared")
def login_check(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        login_manager = getattr(current_app, "login_manager", None)
        if login_manager is not None:
            from flask_login import current_user
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
        return view(*args, **kwargs)
    return wrapper
def current_username():
    if getattr(current_app, "login_manager", None) is not None:
        from flask_login import current_user

        if current_user.is_authenticated:
            for attribute in ("username", "name", "email"):
                value = getattr(current_user, attribute, None)
                if value:
                    return str(value)
    return "Guest"
@shared_expenses_bp.route("/groups")
@login_check
def groups():
    all_groups = SharedGroup.query.order_by(SharedGroup.created_at.desc()).all()
    return render_template("shared/groups.html", groups=all_groups)
@shared_expenses_bp.route("/groups/new", methods=["GET", "POST"])
@login_check
def new_group():
    form = GroupForm()
    if form.validate_on_submit():
        names = SharedGroup.parse_members(form.members.data)
        group = SharedGroup(
            name=form.name.data.strip(),
            created_by=current_username(),
            members=",".join(names),
        )
        db.session.add(group)
        db.session.commit()
        flash("Group created successfully.", "success")
        return redirect(url_for("shared_expenses.group_detail", group_id=group.id))
    return render_template("shared/groups.html", groups=None, form=form)
@shared_expenses_bp.route("/groups/<int:group_id>")
@login_check
def group_detail(group_id):
    group = SharedGroup.query.get_or_404(group_id)
    return render_template(
        "shared/group_detail.html",
        group=group,
        balances=group.calculate_balances(),
        settle_form=SplitForm(),
    )


@shared_expenses_bp.route("/groups/<int:group_id>/add-expense", methods=["GET", "POST"])
@login_check
def add_expense(group_id):
    group = SharedGroup.query.get_or_404(group_id)
    members = group.member_list
    form = ExpenseForm()
    form.paid_by.choices = [(name, name) for name in members]
    form.split_with.choices = [(name, name) for name in members]
    if request.method == "GET":
        form.split_with.data = members  
    if form.validate_on_submit():
        expense = SharedExpense(
            group_id=group.id,
            title=form.title.data.strip(),
            amount=float(form.amount.data),
            paid_by=form.paid_by.data,
            date=form.date.data,
            description=(form.description.data or "").strip(),
        )
        db.session.add(expense)
        expense.split_equally(form.split_with.data)
        db.session.commit()
        flash("Expense added and split equally.", "success")
        return redirect(url_for("shared_expenses.group_detail", group_id=group.id))
    return render_template("shared/add_expense.html", group=group, form=form)
@shared_expenses_bp.route("/groups/<int:group_id>/settle", methods=["POST"])
@login_check
def settle(group_id):
    group = SharedGroup.query.get_or_404(group_id)
    form = SplitForm()
    if form.validate_on_submit():
        group.settle_between(form.debtor.data, form.creditor.data)
        db.session.commit()
        flash(f"{form.debtor.data} and {form.creditor.data} are now settled.", "success")
    else:
        flash("Invalid settle request.", "danger")
    return redirect(url_for("shared_expenses.group_detail", group_id=group.id))

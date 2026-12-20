"""CONTROLLER layer (Bonus 1A): Flask Blueprints grouped into domain sub-packages.

    controllers/
        auth/       sign up, log in/out (FR-01, FR-02) and account settings (FR-21)
        expenses/   personal expenses, history/search, CSV export, recurring (FR-03..FR-08, FR-22, FR-23)
        shared/     shared expenses, payments, settlements, reminders, activity (FR-09..FR-13, FR-20, FR-24, FR-25)
        budgets/    budgets, limits, warnings and notifications (FR-14..FR-17)
        insights/   dashboard, spending analytics, trends (FR-18, FR-19)

File names show the MVC layer and the requirement: every functional requirement has its own
controllers/<domain>/frNN_<name>_controller.py, its view templates/<domain>/frNN_<name>_view.html
(or a _frNN_<name>_view.html partial included in a page) and its model models/<entity>_model.py.
<domain>_blueprint.py files hold a Blueprint shared by several FR controllers of the same domain.

Each sub-package lists its Blueprints in BLUEPRINTS; create_app() calls register_blueprints(app).
Controllers never touch the database: they call the repositories/ layer (Bonus 1C).
"""


def register_blueprints(app):
    from controllers import auth, budgets, expenses, insights, shared

    for package in (auth, expenses, shared, budgets, insights):
        for blueprint in package.BLUEPRINTS:
            app.register_blueprint(blueprint)

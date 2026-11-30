from flask import Blueprint, render_template
from flask_login import current_user, login_required

dashboard = Blueprint("dashboard", __name__)


@dashboard.route("/")
@login_required
def index():

    interviews = sorted(
        current_user.interviews,
        key=lambda interview: interview.created_at,
        reverse=True,
    )

    total = len(interviews)

    completed = [
        interview
        for interview in interviews
        if interview.status == "completed"
    ]

    completed_count = len(completed)

    if completed_count:
        average = round(
            sum(interview.overall_score or 0 for interview in completed)
            / completed_count
        )

        best = max(
            interview.overall_score or 0
            for interview in completed
        )
    else:
        average = 0
        best = 0

    return render_template(
        "dashboard/dashboard.html",
        interviews=interviews,
        total=total,
        completed=completed_count,
        average=average,
        best=best,
    )

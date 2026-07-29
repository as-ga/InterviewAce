
from flask_login import login_required, current_user
from flask import Blueprint, render_template

dashboard = Blueprint("dashboard", __name__)


@dashboard.route("/")
@login_required
def index():
    interviews = current_user.interviews

    total = len(interviews)

    if total:
        avg = sum(i.overall_score or 0 for i in interviews) / total
        best = max(i.overall_score or 0 for i in interviews)
    else:
        avg = 0
        best = 0

    return render_template(
        "dashboard.html",
        interviews=interviews,
        total=total,
        average=round(avg),
        best=best
    )

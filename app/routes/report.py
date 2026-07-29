from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user

from app.models import Interview

report = Blueprint("report", __name__)


@report.route("/<int:interview_id>")
@login_required
def view(interview_id):

    interview = Interview.query.get_or_404(interview_id)

    if interview.user_id != current_user.id:
        abort(403)

    return render_template("report/report.html", interview=interview, report=interview.report)

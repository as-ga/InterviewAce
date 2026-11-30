from flask import Blueprint, abort, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.models import Interview, Message

report = Blueprint("report", __name__)


@report.route("/<int:interview_id>")
@login_required
def view(interview_id):

    interview = Interview.query.get_or_404(interview_id)

    if interview.user_id != current_user.id:
        abort(403)

    if not interview.report:
        return redirect(url_for("routes_bp.interview.room", interview_id=interview.id))

    messages = (
        Message.query
        .filter_by(interview_id=interview.id)
        .order_by(Message.created_at, Message.id)
        .all()
    )

    return render_template(
        "report/report.html",
        interview=interview,
        report=interview.report,
        messages=messages,
    )

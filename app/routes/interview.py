from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    abort
)

from flask_login import (
    login_required,
    current_user,
)

from app.extensions import db
from app.models import Interview

interview = Blueprint("interview", __name__)


@interview.route("/create", methods=["GET", "POST"])
@login_required
def create():

    if request.method == "POST":

        interview = Interview(
            user_id=current_user.id,
            role=request.form["role"],
            experience=request.form["experience"],
            difficulty=request.form["difficulty"],
            interview_type=request.form["interview_type"],
            total_questions=int(request.form["total_questions"]), skills=",".join(request.form.getlist("skills"))
        )

        db.session.add(interview)
        db.session.commit()

        return redirect(url_for("routes_bp.interview.room", interview_id=interview.id))

    return render_template("interview/create.html")


@interview.route("/<int:interview_id>")
@login_required
def room(interview_id):

    interview = Interview.query.get_or_404(interview_id)

    if interview.user_id != current_user.id:
        abort(403)

    return render_template("interview/interview.html", interview=interview)

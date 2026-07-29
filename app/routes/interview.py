from flask_login import login_required, current_user
from app.models import Interview, Message, Report
from app.extensions import db
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    abort
)

from app.services.gemini import (
    generate_first_question,
    generate_next_question,
    evaluate_interview
)

interview = Blueprint("interview", __name__)


# ==========================
# Helper functions (_get_messages, _generate_report, _generate_first_ai_message)
# ==========================
def _get_messages(interview_id):
    return (
        Message.query
        .filter_by(interview_id=interview_id)
        .order_by(Message.created_at)
        .all()
    )


def _generate_report(interview):
    if interview.report:
        return interview.report

    messages = _get_messages(interview.id)
    result = evaluate_interview(interview, messages)

    report = Report(
        interview_id=interview.id,
        technical=result["technical"],
        communication=result["communication"],
        confidence=result["confidence"],
        problem_solving=result["problem_solving"],
        overall=result["overall"],
        strengths="\n".join(result["strengths"]),
        weaknesses="\n".join(result["weaknesses"]),
        recommendations="\n".join(result["recommendations"]),
    )

    interview.status = "completed"
    interview.completed_at = datetime.utcnow()
    interview.overall_score = result["overall"]

    db.session.add(report)
    db.session.commit()

    return report


def _generate_first_ai_message(interview):

    question = generate_first_question(
        role=interview.role,
        experience=interview.experience,
        difficulty=interview.difficulty,
        skills=interview.skills,
    )

    message = Message(
        interview_id=interview.id,
        sender="AI",
        message=question["question"],
        question_type="MAIN",
    )

    db.session.add(message)
    db.session.commit()

    return message

# ==========================
# Routes
# ==========================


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
            total_questions=int(request.form["total_questions"]),
            skills=",".join(request.form.getlist("skills")),
        )

        db.session.add(interview)
        db.session.commit()

        question = generate_first_question(
            role=interview.role,
            experience=interview.experience,
            difficulty=interview.difficulty,
            skills=interview.skills,
        )

        message = Message(
            interview_id=interview.id,
            sender="AI",
            message=question["question"],
            question_type="MAIN",
        )

        db.session.add(message)
        db.session.commit()

        return redirect(url_for("routes_bp.interview.room", interview_id=interview.id))

    return render_template("interview/create.html")


@interview.route("/<int:interview_id>", methods=["GET", "POST"])
@login_required
def room(interview_id):

    interview = Interview.query.get_or_404(interview_id)
    if interview.user_id != current_user.id:
        abort(403)

    # Interview already completed
    if interview.status == "completed":
        if not interview.report:
            _generate_report(interview)
        return redirect(url_for("routes_bp.report.view", interview_id=interview.id))

    if request.method == "POST":
        answer = request.form.get("answer", "").strip()

        if not answer:
            return redirect(url_for("routes_bp.interview.room", interview_id=interview.id))

        # Save user's answer
        db.session.add(
            Message(interview_id=interview.id, sender="USER", message=answer)
        )
        db.session.commit()

        # Number of AI questions asked
        ai_questions = Message.query.filter_by(
            interview_id=interview.id,
            sender="AI",
        ).count()

        # Interview finished
        if ai_questions >= interview.total_questions:

            interview.status = "completed"
            interview.completed_at = datetime.utcnow()

            db.session.commit()
            _generate_report(interview)

            return redirect(url_for("routes_bp.report.view", interview_id=interview.id))

        # Generate next AI question
        next_question = generate_next_question(
            interview,
            _get_messages(interview.id)
        )

        db.session.add(
            Message(
                interview_id=interview.id,
                sender="AI",
                message=next_question,
                question_type="MAIN",
            )
        )

        db.session.commit()

        return redirect(url_for("routes_bp.interview.room", interview_id=interview.id))

    messages = _get_messages(interview.id)

    # Safety check (first question missing)
    if not messages:
        _generate_first_ai_message(interview)
        messages = _get_messages(interview.id)

    current_question = sum(1 for message in messages if message.sender == "AI")

    return render_template(
        "interview/interview.html",
        interview=interview,
        messages=messages,
        current_question=current_question,
    )


@interview.route("/<int:interview_id>/completed")
@login_required
def completed(interview_id):

    interview = Interview.query.get_or_404(interview_id)
    if interview.user_id != current_user.id:
        abort(403)

    return render_template("interview/completed.html", interview=interview)

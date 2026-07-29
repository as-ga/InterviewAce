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

    if interview.status == "completed":
        return redirect(url_for("routes_bp.report.view", interview_id=interview.id))

    if request.method == "POST":
        answer = request.form.get("answer", "").strip()

        if not answer:
            return redirect(url_for("routes_bp.interview.room", interview_id=interview.id))

        # Save user's answer
        user_message = Message(
            interview_id=interview.id,
            sender="USER",
            message=answer,
        )

        db.session.add(user_message)
        db.session.commit()

        # Count AI questions
        ai_questions = Message.query.filter_by(
            interview_id=interview.id,
            sender="AI"
        ).count()

        # Interview completed
        if ai_questions >= interview.total_questions:

            messages = (
                Message.query
                .filter_by(interview_id=interview.id)
                .order_by(Message.created_at)
                .all()
            )

            report = evaluate_interview(
                interview,
                messages,
            )

            report_obj = Report(
                interview_id=interview.id,
                technical=report["technical"],
                communication=report["communication"],
                confidence=report["confidence"],
                problem_solving=report["problem_solving"],
                overall=report["overall"],
                strengths="\n".join(report["strengths"]),
                weaknesses="\n".join(report["weaknesses"]),
                recommendations="\n".join(report["recommendations"]),
            )

            db.session.add(report_obj)

            interview.status = "completed"
            interview.completed_at = datetime.utcnow()
            interview.overall_score = report["overall"]

            db.session.commit()

            return redirect(
                url_for(
                    "routes_bp.report.view",
                    interview_id=interview.id,
                )
            )

        # Get conversation
        messages = (
            Message.query
            .filter_by(interview_id=interview.id)
            .order_by(Message.created_at)
            .all()
        )

        # Generate next question
        next_question = generate_next_question(
            interview,
            messages,
        )

        ai_message = Message(
            interview_id=interview.id,
            sender="AI",
            message=next_question,
            question_type="MAIN",
        )

        db.session.add(ai_message)
        db.session.commit()

        return redirect(
            url_for(
                "routes_bp.interview.room",
                interview_id=interview.id,
            )
        )

    messages = (
        Message.query
        .filter_by(interview_id=interview.id)
        .order_by(Message.created_at)
        .all()
    )

    current_question = (
        Message.query
        .filter_by(
            interview_id=interview.id,
            sender="AI",
        )
        .count()
    )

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

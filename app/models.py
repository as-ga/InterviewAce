from app.extensions import login_manager
from flask_login import UserMixin
from datetime import datetime
from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import Enum


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class User(UserMixin, db.Model, TimestampMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)


class Interview(db.Model, TimestampMixin):
    __tablename__ = "interviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    role = db.Column(db.String(100), nullable=False)
    experience = db.Column(db.String(50), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    interview_type = db.Column(db.String(20), nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    skills = db.Column(db.Text)
    status = db.Column(
        Enum("pending", "completed", name="interview_status"),
        default="pending"
    )
    overall_score = db.Column(db.Integer)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)

    user = db.relationship("User", backref=db.backref(
        "interviews", lazy=True, cascade="all, delete-orphan"))


class Message(db.Model, TimestampMixin):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)

    interview_id = db.Column(db.Integer, db.ForeignKey(
        "interviews.id"), nullable=False)

    sender = db.Column(db.String(10), nullable=False)
    message = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(30))
    interview = db.relationship("Interview", backref=db.backref(
        "messages", lazy=True, cascade="all, delete-orphan"))


class Report(db.Model, TimestampMixin):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey(
        "interviews.id"), unique=True, nullable=False)

    technical = db.Column(db.Integer)
    communication = db.Column(db.Integer)
    confidence = db.Column(db.Integer)
    problem_solving = db.Column(db.Integer)
    overall = db.Column(db.Integer)
    strengths = db.Column(db.Text)
    weaknesses = db.Column(db.Text)
    recommendations = db.Column(db.Text)

    # Relationship
    interview = db.relationship("Interview", backref=db.backref(
        "report", uselist=False, cascade="all, delete-orphan"))

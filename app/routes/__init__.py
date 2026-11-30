from flask import Blueprint

from app.routes.auth import auth
from app.routes.dashboard import dashboard
from app.routes.home import home
from app.routes.interview import interview
from app.routes.report import report

routes_bp = Blueprint("routes_bp", __name__)

routes_bp.register_blueprint(home, url_prefix="/")
routes_bp.register_blueprint(auth, url_prefix="/auth")
routes_bp.register_blueprint(dashboard, url_prefix="/dashboard")
routes_bp.register_blueprint(interview, url_prefix="/interview")
routes_bp.register_blueprint(report, url_prefix="/report")

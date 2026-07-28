from app.routes.home import home
from flask import Blueprint

routes_bp = Blueprint("routes_bp", __name__)


routes_bp.register_blueprint(home, url_prefix="/")

from flask import Blueprint

auth_bp = Blueprint("auth", __name__)

from . import smart  # noqa: E402,F401  (registers routes on auth_bp)

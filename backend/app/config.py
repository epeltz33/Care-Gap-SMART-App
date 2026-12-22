"""Configuration loaded from environment variables. Secrets never live in code."""

import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "")

    # Server-side sessions: tokens stay in the DB-backed store, the browser
    # only holds an opaque session ID cookie (docs/decisions.md 001).
    SESSION_TYPE = "sqlalchemy"
    SESSION_PERMANENT = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_SAMESITE = "Lax"

    FHIR_BASE_URL = os.environ.get("FHIR_BASE_URL", "")
    SMART_CLIENT_ID = os.environ.get("SMART_CLIENT_ID", "")
    SMART_CLIENT_SECRET = os.environ.get("SMART_CLIENT_SECRET", "")
    SMART_REDIRECT_URI = os.environ.get("SMART_REDIRECT_URI", "")
    SMART_SCOPES = os.environ.get("SMART_SCOPES", "")


class DevConfig(Config):
    # Local dev runs over http://localhost, so Secure cookies would be dropped.
    SESSION_COOKIE_SECURE = False


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SESSION_COOKIE_SECURE = False

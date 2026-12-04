import os

SECRET_KEY = os.environ.get("SUPERSET_SECRET_KEY", "superset-secret-key-change-me")
SQLALCHEMY_DATABASE_URI = os.environ.get(
    "SUPERSET_DATABASE_URI",
    "postgresql://superset:superset@postgres/superset",
)

SUPERSET_LOAD_EXAMPLES = False
WTF_CSRF_ENABLED = False
TALISMAN_ENABLED = False

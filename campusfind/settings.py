import os
import urllib.parse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# --- Secrets / environment (set these as environment variables when you deploy) ---
SECRET_KEY = os.environ.get("SECRET_KEY") or os.environ.get("DJANGO_SECRET_KEY", "dev-only-change-me")
ON_VERCEL = bool(os.environ.get("VERCEL"))
DEBUG = os.environ.get("DEBUG", "0" if ON_VERCEL else "1") == "1"
ALLOWED_HOSTS = [h for h in os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h]
CSRF_TRUSTED_ORIGINS = [o for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",") if o]
if ON_VERCEL:
    ALLOWED_HOSTS.append(".vercel.app")
    CSRF_TRUSTED_ORIGINS.append("https://*.vercel.app")

# --- CampusFind settings ---
SCHOOL_EMAIL_DOMAIN = "g.batstate-u.edu.ph"
CAMPUS_NAME = "BSU Alangilan Campus"
DESK_NAME = "OSO Office"          # the office that receives found items and verifies claims
MATCH_THRESHOLD = 55              # minimum compatibility % before a match is saved and emailed
PASSWORD_RESET_TIMEOUT = 3600       # password reset links work for one hour
REPORT_LIMIT = 5                   # anti-spam: at most this many new reports per user ...
REPORT_WINDOW_MINUTES = 10         # ... within this many minutes
CLAIMED_VISIBLE_HOURS = 24        # claimed items stay visible this long, then disappear

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core.apps.CoreConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "campusfind.urls"
WSGI_APPLICATION = "campusfind.wsgi.application"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "core.context.site",
    ]},
}]

# The web server (wsgi.py) uses the pooled address; migrate and other commands use the direct one.
_db_url = (os.environ.get("DATABASE_URL_POOLED") if os.environ.get("USE_POOLED_DB") else None) or os.environ.get("DATABASE_URL")
if _db_url:
    # Postgres (Vercel sets DATABASE_URL when you add a database)
    _u = urllib.parse.urlparse(_db_url)
    _q = dict(urllib.parse.parse_qsl(_u.query))
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": _u.path.lstrip("/"),
        "USER": urllib.parse.unquote(_u.username or ""),
        "PASSWORD": urllib.parse.unquote(_u.password or ""),
        "HOST": _u.hostname,
        "PORT": _u.port or "",
        "OPTIONS": {"sslmode": _q["sslmode"]} if "sslmode" in _q else {},
        "DISABLE_SERVER_SIDE_CURSORS": True,   # needed behind connection poolers
    }}
else:  # local development
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Manila"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "/dashboard/"
LOGOUT_REDIRECT_URL = "login"

# --- Email ---
# All emails are sent from the official CampusFind Gmail account. Only its App Password is secret, so it is
# NOT written here: set EMAIL_HOST_PASSWORD as an environment variable in Vercel. Without it, emails are
# only printed in the server log (handy for testing).
OFFICIAL_SENDER = "officialcampusfind.bsu@gmail.com"
if os.environ.get("EMAIL_HOST_PASSWORD"):
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
    EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
    EMAIL_USE_TLS = True
    EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", OFFICIAL_SENDER)
    EMAIL_HOST_PASSWORD = os.environ["EMAIL_HOST_PASSWORD"].replace(" ", "")   # Google shows App Passwords with spaces
    DEFAULT_FROM_EMAIL = f"CampusFind <{EMAIL_HOST_USER}>"
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
    DEFAULT_FROM_EMAIL = "CampusFind <no-reply@campusfind.local>"

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

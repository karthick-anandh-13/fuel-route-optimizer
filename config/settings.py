
"""
Django settings for config project.
Fuel Route Optimizer
Configured for local development and Vercel production deployment.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured


# --------------------------------------------------
# BASE DIRECTORY AND ENVIRONMENT VARIABLES
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


# --------------------------------------------------
# ENVIRONMENT HELPERS
# --------------------------------------------------

def _environment_int(name, default, minimum=0):
    value = os.getenv(name, str(default))

    try:
        result = int(value)
    except ValueError as exc:
        raise ImproperlyConfigured(
            f"{name} must be an integer."
        ) from exc

    if result < minimum:
        raise ImproperlyConfigured(
            f"{name} must be at least {minimum}."
        )

    return result


def _environment_bool(name, default):
    return os.getenv(
        name, str(default)
    ).lower() in ("true", "1", "yes")


def _get_host(value):
    """Convert a URL or hostname into a Django hostname."""
    value = value.strip()

    if not value:
        return None

    value = value.replace("https://", "").replace("http://", "")
    return value.split("/")[0].split(":")[0]


# --------------------------------------------------
# SECURITY SETTINGS
# --------------------------------------------------

IS_VERCEL = os.getenv("VERCEL", "").lower() == "1"

DEBUG = _environment_bool(
    "DJANGO_DEBUG",
    not IS_VERCEL,
)

SECRET_KEY = os.getenv(
    "DJANGO_SECRET_KEY", ""
).strip()

if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY must be configured in Vercel."
        )

    SECRET_KEY = "django-insecure-development-only-key"


if not DEBUG and (
    len(SECRET_KEY) < 50
    or len(set(SECRET_KEY)) < 5
    or SECRET_KEY.startswith("django-insecure-")
):
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be a unique, randomly generated "
        "value of at least 50 characters."
    )


# --------------------------------------------------
# ALLOWED HOSTS - LOCALHOST + VERCEL
# --------------------------------------------------

ALLOWED_HOSTS = []

if DEBUG:
    ALLOWED_HOSTS.extend([
        "localhost",
        "127.0.0.1",
    ])


# Vercel deployment hostname
vercel_url = _get_host(os.getenv("VERCEL_URL", ""))

if vercel_url:
    ALLOWED_HOSTS.append(vercel_url)


# Vercel production domain
vercel_production_url = _get_host(
    os.getenv("VERCEL_PROJECT_PRODUCTION_URL", "")
)

if vercel_production_url:
    ALLOWED_HOSTS.append(vercel_production_url)


# Additional custom domains
custom_hosts = os.getenv(
    "DJANGO_ALLOWED_HOSTS", ""
).split(",")

ALLOWED_HOSTS.extend(
    host
    for host in (_get_host(item) for item in custom_hosts)
    if host
)

ALLOWED_HOSTS = list(set(ALLOWED_HOSTS))


# --------------------------------------------------
# CSRF TRUSTED ORIGINS
# --------------------------------------------------

CSRF_TRUSTED_ORIGINS = []

if DEBUG:
    CSRF_TRUSTED_ORIGINS.extend([
        "http://localhost",
        "http://127.0.0.1",
    ])


if vercel_url:
    CSRF_TRUSTED_ORIGINS.append(
        f"https://{vercel_url}"
    )

if vercel_production_url:
    CSRF_TRUSTED_ORIGINS.append(
        f"https://{vercel_production_url}"
    )


custom_origins = os.getenv(
    "DJANGO_CSRF_TRUSTED_ORIGINS", ""
).split(",")

CSRF_TRUSTED_ORIGINS.extend(
    origin.strip().rstrip("/")
    for origin in custom_origins
    if origin.strip()
)


# --------------------------------------------------
# HTTPS AND PROXY SETTINGS
# --------------------------------------------------

SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https",
)

SECURE_SSL_REDIRECT = _environment_bool(
    "DJANGO_SECURE_SSL_REDIRECT",
    not DEBUG,
)

SECURE_HSTS_SECONDS = _environment_int(
    "DJANGO_SECURE_HSTS_SECONDS",
    "0" if DEBUG else "31536000",
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = _environment_bool(
    "DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS",
    not DEBUG,
)

SECURE_HSTS_PRELOAD = _environment_bool(
    "DJANGO_SECURE_HSTS_PRELOAD",
    False,
)

SESSION_COOKIE_SECURE = _environment_bool(
    "DJANGO_SESSION_COOKIE_SECURE",
    not DEBUG,
)

CSRF_COOKIE_SECURE = _environment_bool(
    "DJANGO_CSRF_COOKIE_SECURE",
    not DEBUG,
)

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = "DENY"


# --------------------------------------------------
# API KEY AUTHENTICATION
# --------------------------------------------------

API_REQUIRE_KEY = _environment_bool(
    "API_REQUIRE_KEY",
    not DEBUG,
)

API_ACCESS_KEY = os.getenv(
    "API_ACCESS_KEY", ""
).strip()

if API_REQUIRE_KEY and not API_ACCESS_KEY:
    raise ImproperlyConfigured(
        "API_ACCESS_KEY must be configured when API_REQUIRE_KEY is true."
    )


# --------------------------------------------------
# OPENROUTESERVICE CONFIGURATION
# --------------------------------------------------

OPENROUTE_API_KEY = os.getenv(
    "OPENROUTE_API_KEY", ""
).strip()

LOCATIONIQ_API_KEY = os.getenv(
    "LOCATIONIQ_API_KEY", ""
).strip()

GEOCODING_PROVIDER = os.getenv(
    "GEOCODING_PROVIDER", "ors"
).lower()

MAPS_CONTACT_EMAIL = os.getenv(
    "MAPS_CONTACT_EMAIL", ""
).strip()

GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY", ""
).strip()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite",
).strip()


# --------------------------------------------------
# APPLICATIONS
# --------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-party applications
    "rest_framework",
    "drf_spectacular",

    # Project applications
    "stations",
    "routing",
    "optimizer",
    "api",
]


# --------------------------------------------------
# MIDDLEWARE
# --------------------------------------------------

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# --------------------------------------------------
# URL AND TEMPLATE CONFIGURATION
# --------------------------------------------------

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
        "OPTIONS": {
            "timeout": 20,
        },
    }
}


# --------------------------------------------------
# PASSWORD VALIDATION
# --------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# --------------------------------------------------
# DJANGO REST FRAMEWORK
# --------------------------------------------------

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",

    "DEFAULT_PERMISSION_CLASSES": [
        "api.permissions.APIKeyPermission",
    ],

    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],

    "DEFAULT_THROTTLE_RATES": {
        "anon": "60/minute",
        "user": "300/minute",
    },

    "DEFAULT_PAGINATION_CLASS": (
        "api.pagination.StandardResultsPagination"
    ),

    "PAGE_SIZE": 25,

    "EXCEPTION_HANDLER": "api.exceptions.api_exception_handler",

    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
}


# --------------------------------------------------
# OPENAPI / SWAGGER DOCUMENTATION
# --------------------------------------------------

SPECTACULAR_SETTINGS = {
    "TITLE": "Fuel Route Optimizer API",
    "DESCRIPTION": (
        "REST API for route calculation, fuel station discovery, "
        "and fuel cost optimization."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}


# --------------------------------------------------
# INTERNATIONALIZATION
# --------------------------------------------------

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# --------------------------------------------------
# STATIC FILES
# --------------------------------------------------

STATIC_URL = "/static/"

STATIC_ROOT = BASE_DIR / "staticfiles"


# --------------------------------------------------
# DJANGO CACHE
# --------------------------------------------------

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "fuel-route-optimizer-cache",
        "TIMEOUT": 3600,
        "OPTIONS": {
            "MAX_ENTRIES": 5000,
        },
    }
}


# --------------------------------------------------
# EMAIL CONFIGURATION
# --------------------------------------------------

EMAIL_BACKEND = (
    "django.core.mail.backends.console.EmailBackend"
)


# --------------------------------------------------
# DEFAULT PRIMARY KEY
# --------------------------------------------------

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

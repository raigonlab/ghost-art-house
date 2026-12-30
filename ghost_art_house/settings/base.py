"""
Settings shared by every environment.

Secrets are read from environment variables and never stored here.
Locally they come from env.py, which is excluded from Git.
"""

import os
from importlib import import_module
from pathlib import Path

import dj_database_url
from django.contrib.messages import constants as messages
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parents[2]

# Load local secrets when env.py exists. It never exists in production.
if (BASE_DIR / 'env.py').exists():
    import_module('env')


def get_required_env(name):
    """Return an environment variable, or stop with a clear error."""
    value = os.environ.get(name)
    if not value:
        raise ImproperlyConfigured(f'Set the {name} environment variable.')
    return value


def get_list_env(name):
    """Return a comma-separated environment variable as a list."""
    value = os.environ.get(name, '')
    return [item.strip() for item in value.split(',') if item.strip()]


# Security

SECRET_KEY = get_required_env('SECRET_KEY')

# Off unless explicitly turned on, so a missing variable is always safe.
DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'

ALLOWED_HOSTS = []


# Applications

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # After staticfiles on purpose: this package is used for uploaded
    # images only, and Django's own collectstatic must stay in charge
    'cloudinary_storage',
    'cloudinary',
    'home',
    'accounts',
    'artworks',
    'auctions',
    'checkout',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # Renews the demo for the assessor, when DEMO_AUTO_REFRESH is True
    'home.middleware.DemoRefreshMiddleware',
    # Closes ended auctions and expires unpaid orders on each request
    'checkout.middleware.AuctionClockMiddleware',
]

ROOT_URLCONF = 'ghost_art_house.urls'

WSGI_APPLICATION = 'ghost_art_house.wsgi.application'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'checkout.context_processors.pending_payment',
                'artworks.context_processors.approved_artwork',
                'home.context_processors.theme',
                'home.context_processors.house',
            ],
        },
    },
]


# Database: the only place where it is configured.

DATABASES = {
    'default': dj_database_url.parse(
        get_required_env('DATABASE_URL'),
        conn_max_age=600,
        conn_health_checks=True,
        ssl_require=True,
    ),
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Password validation

PASSWORD_VALIDATION = 'django.contrib.auth.password_validation'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': f'{PASSWORD_VALIDATION}.UserAttributeSimilarityValidator'},
    {'NAME': f'{PASSWORD_VALIDATION}.MinimumLengthValidator'},
    {'NAME': f'{PASSWORD_VALIDATION}.CommonPasswordValidator'},
    {'NAME': f'{PASSWORD_VALIDATION}.NumericPasswordValidator'},
]


# Language and time: dates are stored in UTC.

LANGUAGE_CODE = 'en-gb'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# Authentication: where login lives and where users land afterwards

LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'home:index'
LOGOUT_REDIRECT_URL = 'home:index'

# Messages: Bootstrap names the red alert "danger", Django names it "error"

MESSAGE_TAGS = {messages.ERROR: 'danger'}


# Static files

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'


# Uploaded images: stored on Cloudinary, because Render's free disk is
# wiped on every deploy. The Cloudinary packages read CLOUDINARY_URL from
# the environment; it is checked here to stop early with a clear message.

get_required_env('CLOUDINARY_URL')

MEDIA_URL = '/media/'


# Payments: Stripe in test mode. The keys come only from the environment;
# the webhook secret proves that a notification really came from Stripe.

# The live demo renews itself on visits (home/middleware.py). Off unless
# set, so local work and tests never change the demo by surprise
DEMO_AUTO_REFRESH = (
    os.environ.get('DEMO_AUTO_REFRESH', 'False').lower() == 'true'
)

STRIPE_PUBLIC_KEY = os.environ.get('STRIPE_PUBLIC_KEY', '')
STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY', '')
STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET', '')
STRIPE_CURRENCY = 'eur'

STORAGES = {
    'default': {
        'BACKEND': 'cloudinary_storage.storage.MediaCloudinaryStorage',
    },
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
}

# The house's public email, shown in the footer and on the privacy page.
# Public on purpose, so it is not a secret and lives here, in one place
CONTACT_EMAIL = 'create@raigonlab.com'

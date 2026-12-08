"""Settings for the live site on Render."""

from .base import *  # noqa: F401,F403
from .base import get_list_env

# Always off, even if the environment variable is set by mistake.
DEBUG = False

ALLOWED_HOSTS = get_list_env('ALLOWED_HOSTS')
CSRF_TRUSTED_ORIGINS = get_list_env('CSRF_TRUSTED_ORIGINS')

# HTTPS only. Render handles HTTPS and reports it through this header.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Browsers remember to use HTTPS for one hour. Increase once the live
# site is confirmed to work.
SECURE_HSTS_SECONDS = 3600

# Compress static files and give each version a unique name.
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}

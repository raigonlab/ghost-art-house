"""
Example of the local secrets file.

Copy this file to env.py and fill in the values there. Never write real
values in this file, because it is public.
"""

import os

os.environ.setdefault('SECRET_KEY', '')
os.environ.setdefault('DATABASE_URL', '')
os.environ.setdefault('CLOUDINARY_URL', '')
os.environ.setdefault('STRIPE_PUBLIC_KEY', '')
os.environ.setdefault('STRIPE_SECRET_KEY', '')
os.environ.setdefault('STRIPE_WEBHOOK_SECRET', '')
os.environ.setdefault('DEBUG', 'True')

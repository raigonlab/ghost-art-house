"""
Example of the local secrets file.

Copy this file to env.py and fill in the values there. Never write real
values in this file, because it is public.
"""

import os

# --- Django ---
# Signs sessions, CSRF tokens and password resets. Long and random.
os.environ.setdefault('SECRET_KEY', '')
# True shows detailed error pages on the local computer only.
# Production settings always turn it off.
os.environ.setdefault('DEBUG', 'True')

# --- Database (Neon PostgreSQL) ---
# Connection string of the Neon development branch, password included.
os.environ.setdefault('DATABASE_URL', '')

# --- Images (Cloudinary) ---
# API environment variable from the Cloudinary dashboard.
os.environ.setdefault('CLOUDINARY_URL', '')

# --- Payments (Stripe, test mode only) ---
# Publishable key (pk_test_...): used by the browser to show the card
# form. It may be seen by anyone.
os.environ.setdefault('STRIPE_PUBLIC_KEY', '')
# Secret key (sk_test_...): used by the server to create payments.
# It must never reach the browser or Git.
os.environ.setdefault('STRIPE_SECRET_KEY', '')
# Webhook signing secret (whsec_...): proves a payment notice really
# came from Stripe. Locally, `stripe listen` prints it.
os.environ.setdefault('STRIPE_WEBHOOK_SECRET', '')

# --- Demo data (seed_demo) ---
# Password of the demo artists and collectors. Public: shared in the README.
os.environ.setdefault('DEMO_PASSWORD', '')
# Password of the curator admin account. Different from DEMO_PASSWORD and
# never shared in the repository.
os.environ.setdefault('DEMO_ADMIN_PASSWORD', '')

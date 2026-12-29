"""
Template filters for artwork images.

Cloudinary keeps each artwork as the artist uploaded it, often several
thousand pixels wide. The `picture` filter asks Cloudinary for a copy
sized for the place it is shown, in the lightest format the browser
accepts, and laid on white paper, so a transparent PNG never shows the
page or the frame through it. Any other storage (the tests, a local
file) gets its URL back unchanged.
"""
from django import template

register = template.Library()

# Cloudinary reads its delivery options from the path, right after
# /image/upload/: https://cloudinary.com/documentation/transformation_reference
UPLOAD_PATH = '/image/upload/'


@register.filter
def picture(image, width):
    """Return the image's URL, sized to at most `width` pixels wide."""
    if not image:
        return ''
    url = image.url
    if UPLOAD_PATH not in url:
        return url
    options = f'c_limit,w_{int(width)},b_white,f_auto,q_auto'
    return url.replace(UPLOAD_PATH, f'{UPLOAD_PATH}{options}/', 1)

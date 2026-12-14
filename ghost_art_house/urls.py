"""Main URL configuration: sends each address to the right app."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('artworks/', include('artworks.urls')),
    path('auctions/', include('auctions.urls')),
    path('checkout/', include('checkout.urls')),
    path('', include('home.urls')),
]

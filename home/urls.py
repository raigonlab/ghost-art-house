"""URLs for the home app."""

from django.urls import path

from . import views

app_name = 'home'

urlpatterns = [
    path('', views.index, name='index'),
    path('theme/', views.set_theme, name='theme'),
    path('for-artists/', views.for_artists, name='for_artists'),
    path('privacy/', views.privacy, name='privacy'),
]

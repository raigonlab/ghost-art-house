"""URLs for the accounts app."""

from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.AccountView.as_view(), name='account'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path(
        'artist/<int:pk>/', views.ArtistDetailView.as_view(), name='artist'
    ),
    path(
        'artist/new/', views.BecomeArtistView.as_view(), name='become_artist'
    ),
    path(
        'artist/edit/', views.EditArtistProfileView.as_view(),
        name='edit_artist_profile',
    ),
]

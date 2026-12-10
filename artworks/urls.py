"""URLs for the artworks app."""

from django.urls import path

from . import views

app_name = 'artworks'

urlpatterns = [
    path('submit/', views.SubmitArtworkView.as_view(), name='submit'),
    path('mine/', views.MyArtworksView.as_view(), name='mine'),
    path('<int:pk>/', views.ArtworkDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', views.EditArtworkView.as_view(), name='edit'),
    path(
        '<int:pk>/delete/', views.DeleteArtworkView.as_view(), name='delete'
    ),
]

"""URLs for the auctions app."""

from django.urls import path

from . import views

app_name = 'auctions'

urlpatterns = [
    path(
        'start/<int:pk>/', views.StartAuctionView.as_view(), name='start'
    ),
]

"""URLs for the checkout app."""

from django.urls import path

from . import views

app_name = 'checkout'

urlpatterns = [
    path('webhook/', views.StripeWebhookView.as_view(), name='webhook'),
    path('<int:pk>/', views.ShippingView.as_view(), name='shipping'),
    path('<int:pk>/pay/', views.PayView.as_view(), name='pay'),
    path(
        '<int:pk>/complete/', views.PaymentReturnView.as_view(),
        name='complete',
    ),
    path(
        '<int:pk>/purchase/', views.PurchaseView.as_view(),
        name='purchase',
    ),
    path('<int:pk>/sale/', views.SaleShippingView.as_view(), name='sale'),
]

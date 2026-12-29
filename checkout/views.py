"""Views for the checkout app: the winner's two steps to pay."""

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import DetailView, TemplateView, UpdateView

from . import payments
from .forms import ShippingForm
from .models import COMMISSION_RATE, Order

SHIPPING_FIELDS = ShippingForm.Meta.fields


class WinnerOrderMixin(LoginRequiredMixin):
    """
    Lets in only the buyer of this order, while it can still be paid.
    Anyone else's order is simply not found, so the site never confirms
    that it exists.
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.order = get_object_or_404(
            Order.objects.select_related('auction__artwork__artist'),
            pk=kwargs['pk'], buyer=request.user,
        )
        if self.order.status == Order.Status.PAID:
            messages.info(request, 'This order is already paid.')
            return redirect('accounts:account')
        if not self.order.can_be_paid():
            messages.error(request, 'The payment deadline has passed.')
            return redirect('accounts:account')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['order'] = self.order
        context['artwork'] = self.order.auction.artwork
        return context


class ShippingView(WinnerOrderMixin, UpdateView):
    """Step one: the total, set by the server, and the shipping address."""

    form_class = ShippingForm
    template_name = 'checkout/shipping.html'

    def get_object(self, queryset=None):
        return self.order

    def get_initial(self):
        # Prefill from the buyer's last address, so it is not typed again
        if self.order.has_shipping_address():
            return {}
        last = (
            Order.objects.filter(buyer=self.request.user)
            .exclude(pk=self.order.pk).exclude(address_line1='')
            .order_by('-created_at').first()
        )
        if last:
            return {name: getattr(last, name) for name in SHIPPING_FIELDS}
        return {'full_name': self.request.user.get_full_name()}

    def form_valid(self, form):
        form.save()
        return redirect('checkout:pay', pk=self.order.pk)


class PayView(WinnerOrderMixin, TemplateView):
    """Step two: Stripe's Payment Element, for the amount on the order."""

    template_name = 'checkout/pay.html'

    def get(self, request, *args, **kwargs):
        if not self.order.has_shipping_address():
            return redirect('checkout:shipping', pk=self.order.pk)
        self.intent = payments.get_payment_intent(self.order)
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['client_secret'] = self.intent.client_secret
        context['return_url'] = self.request.build_absolute_uri(
            reverse('checkout:complete', args=[self.order.pk])
        )
        # Test keys mean test cards only: say which card to use. With
        # live keys the notice disappears on its own
        context['stripe_test_mode'] = (
            settings.STRIPE_PUBLIC_KEY.startswith('pk_test_')
        )
        return context


class PaymentReturnView(WinnerOrderMixin, View):
    """
    Where Stripe sends the buyer back. The message follows what Stripe
    says about the payment; only the webhook marks the order as paid.
    """

    def get(self, request, *args, **kwargs):
        status = payments.get_payment_status(self.order)
        if status in ('succeeded', 'processing'):
            messages.success(
                request,
                'Payment received. Your order is confirmed as soon as '
                'Stripe notifies us.',
            )
            return redirect('accounts:account')
        messages.error(
            request, 'Your payment did not go through. Please try again.'
        )
        return redirect('checkout:pay', pk=self.order.pk)


class PurchaseView(LoginRequiredMixin, DetailView):
    """
    The buyer's page after paying: the order, where it is sent and the
    certificate of authenticity. Anyone else's order, or one not yet
    paid, is simply not found.
    """

    template_name = 'checkout/purchase.html'
    context_object_name = 'order'

    def get_object(self, queryset=None):
        return get_object_or_404(
            Order.objects.select_related('auction__artwork__artist'),
            pk=self.kwargs['pk'], buyer=self.request.user,
            status=Order.Status.PAID,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['artwork'] = self.object.auction.artwork
        return context


class SaleShippingView(LoginRequiredMixin, DetailView):
    """
    The artist's page for a paid sale: who bought it and where to send it.
    The buyer's address is personal, so it shows only to the artist of
    this artwork, and only once the sale is paid; otherwise not found.
    """

    template_name = 'checkout/sale.html'
    context_object_name = 'order'

    def get_object(self, queryset=None):
        return get_object_or_404(
            Order.objects.select_related('auction__artwork__artist'),
            pk=self.kwargs['pk'], status=Order.Status.PAID,
            auction__artwork__artist__user=self.request.user,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['artwork'] = self.object.auction.artwork
        context['commission_percent'] = int(COMMISSION_RATE * 100)
        return context


@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(View):
    """
    Where Stripe tells the server about payments. Stripe cannot send our
    CSRF token, so its signature is checked instead, and a payment is
    then confirmed with Stripe directly before it changes an order.
    Every other valid event is acknowledged, so Stripe does not keep
    sending it.
    """

    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        event = payments.read_webhook_event(
            request.body, request.META.get('HTTP_STRIPE_SIGNATURE', '')
        )
        if event is None:
            return HttpResponseBadRequest('Invalid signature.')
        if event['type'] == 'payment_intent.succeeded':
            payment_intent_id = event['data']['object']['id']
            amount = payments.confirmed_amount(payment_intent_id)
            if amount is not None:
                Order.objects.confirm_payment(payment_intent_id, amount)
        return HttpResponse(status=200)

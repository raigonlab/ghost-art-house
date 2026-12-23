/* jshint esversion: 11 */
/* global Stripe */
/*
 * Checkout, step two: shows Stripe's Payment Element and confirms the
 * payment. The amount was fixed on the server when the PaymentIntent was
 * created; this script only collects the card details, inside Stripe's
 * own fields. Adapted from Stripe's documentation:
 * https://docs.stripe.com/payments/accept-a-payment?platform=web&ui=elements
 */
const paymentForm = document.getElementById('payment-form');

if (paymentForm) {
    const stripe = Stripe(paymentForm.dataset.publicKey);
    // Stripe's fields follow the site's theme: its dark "night" look on
    // Black, its plain one on White
    const theme = document.documentElement.dataset.theme;
    const elements = stripe.elements({
        clientSecret: paymentForm.dataset.clientSecret,
        appearance: {theme: theme === 'white' ? 'stripe' : 'night'},
    });
    elements.create('payment').mount('#payment-element');

    const button = document.getElementById('pay-button');
    const message = document.getElementById('payment-message');
    const buttonText = button.textContent;

    paymentForm.addEventListener('submit', async function (event) {
        event.preventDefault();
        // "Processing…" and a disabled button stop a second payment
        button.disabled = true;
        button.textContent = button.dataset.processingText;
        message.textContent = '';

        const result = await stripe.confirmPayment({
            elements: elements,
            confirmParams: { return_url: paymentForm.dataset.returnUrl },
        });

        // Reached only when Stripe could not confirm: show why, allow a retry
        message.textContent = result.error.message;
        button.disabled = false;
        button.textContent = buttonText;
    });
}

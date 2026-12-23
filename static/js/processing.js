/* jshint esversion: 11 */
/*
 * Progress feedback for slow forms (image upload, and later payment).
 * While the form is sent, its button is disabled and shows the text in
 * its data-processing-text attribute, so it cannot be clicked twice.
 * The server validates everything again; this only improves feedback.
 */
document.querySelectorAll('form[data-processing-form]').forEach(function (form) {
    form.addEventListener('submit', function () {
        const button = form.querySelector('[data-processing-text]');
        if (button) {
            button.disabled = true;
            button.textContent = button.dataset.processingText;
        }
    });
});

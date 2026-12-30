/* jshint esversion: 11 */
/*
 * Messages that leave on their own.
 * Good news (marked with data-dismiss-after, in seconds) closes itself
 * after that time; warnings and errors have no mark and stay until the
 * visitor closes them. The time pauses while the pointer or the keyboard
 * focus is on a message, so nobody loses it while reading. With reduced
 * motion the message goes without its fade. Without JavaScript every
 * message simply stays, with its close button.
 */
(function () {
    'use strict';

    var reduceMotion = window.matchMedia(
        '(prefers-reduced-motion: reduce)'
    ).matches;

    document.querySelectorAll('[data-dismiss-after]').forEach(
        function (message) {
            var delay = Number(message.dataset.dismissAfter) * 1000;
            var timer = null;

            function close() {
                if (reduceMotion) {
                    message.classList.remove('fade');
                }
                // Bootstrap's own alert closing, as the close button does
                window.bootstrap.Alert.getOrCreateInstance(message).close();
            }

            function start() {
                timer = window.setTimeout(close, delay);
            }

            function pause() {
                window.clearTimeout(timer);
            }

            message.addEventListener('mouseenter', pause);
            message.addEventListener('mouseleave', start);
            message.addEventListener('focusin', pause);
            message.addEventListener('focusout', start);
            start();
        }
    );
}());

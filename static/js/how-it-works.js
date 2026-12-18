/*
 * How it works: one picture that changes as the steps scroll past.
 *
 * Progressive enhancement. Without this script the three pictures stand
 * side by side. On a wide screen, unless the visitor asks for reduced
 * motion, the pictures move into one sticky frame and each step, when it
 * reaches the middle of the screen, fades its own picture in. Nothing
 * moves on its own: only the visitor's scrolling changes the picture.
 */
(function () {
    'use strict';

    const how = document.querySelector('.how');
    if (!how || !('IntersectionObserver' in window)) {
        return;
    }
    const reduceMotion = window.matchMedia(
        '(prefers-reduced-motion: reduce)'
    ).matches;
    const wide = window.matchMedia('(min-width: 768px)').matches;
    const steps = Array.from(how.querySelectorAll('.how-step'));
    const figures = Array.from(how.querySelectorAll('.how-figure'));
    if (reduceMotion || !wide || figures.length !== steps.length) {
        return;
    }

    // Move the pictures, not copies, into one frame, so a screen reader
    // still reads each alternative text once
    const stage = document.createElement('div');
    stage.className = 'how-stage';
    figures.forEach(function (figure) {
        stage.appendChild(figure);
    });
    how.querySelector('.how-steps').before(stage);
    how.classList.add('how-scroll');
    figures[0].classList.add('is-shown');

    // Show the picture of the step that crosses the middle of the screen
    const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (!entry.isIntersecting) {
                return;
            }
            const shown = steps.indexOf(entry.target);
            figures.forEach(function (figure, index) {
                figure.classList.toggle('is-shown', index === shown);
            });
        });
    }, {rootMargin: '-45% 0px -45% 0px'});
    steps.forEach(function (step) {
        observer.observe(step);
    });
}());

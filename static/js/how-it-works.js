/* jshint esversion: 11 */
/*
 * The story at the top of the home page: made, finished, on your wall.
 *
 * Progressive enhancement. Without this script, or when the visitor asks
 * for reduced motion, the three steps stand one under the other and
 * nothing moves. With it, the steps share one full-screen frame and each
 * one dissolves into the next as the visitor scrolls: the scroll position
 * sets the fade, so nothing ever moves on its own.
 */
(function () {
    'use strict';

    // The "How it works" link opens the facts it leads to, which are
    // folded away under the collection's title
    const howLinks = document.querySelectorAll('a[href="#how-it-works"]');
    howLinks.forEach(function (link) {
        link.addEventListener('click', function () {
            const how = document.getElementById('how-it-works');
            if (how) {
                how.open = true;
            }
        });
    });

    const story = document.querySelector('.story-with-pictures');
    if (!story) {
        return;
    }
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        return;
    }
    const panels = Array.from(story.querySelectorAll('.story-panel'));
    const words = panels.map(function (panel) {
        return panel.querySelector('.story-words');
    });
    story.classList.add('story-scroll');

    function clamp(value) {
        return Math.min(Math.max(value, 0), 1);
    }

    // How far through the story the visitor has scrolled, from 0 at the
    // first step to the number of steps less one at the last
    function progress() {
        const travel = story.offsetHeight - window.innerHeight;
        const scrolled = -story.getBoundingClientRect().top;
        return clamp(scrolled / travel) * (panels.length - 1);
    }

    // The pictures cut: each later step arrives over the one before in a
    // short tenth of the stretch between two steps, a clean change, not
    // a long dissolve. The words take turns: a sentence fades out before
    // the next one fades in, so two sentences never show at once
    function update() {
        const now = progress();
        panels.forEach(function (panel, index) {
            if (index > 0) {
                panel.style.opacity = clamp((now - (index - 1) - 0.45) / 0.1);
            }
            words[index].style.opacity = clamp(
                1 - Math.abs(now - index) / 0.45
            );
        });
    }

    // At most one update per frame, however fast the scroll events come
    let waiting = false;
    function requestUpdate() {
        if (!waiting) {
            waiting = true;
            window.requestAnimationFrame(function () {
                waiting = false;
                update();
            });
        }
    }

    window.addEventListener('scroll', requestUpdate, {passive: true});
    window.addEventListener('resize', requestUpdate);
    update();
}());

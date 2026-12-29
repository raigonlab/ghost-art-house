/* jshint esversion: 11 */
/*
 * The light on the home page's dark wall.
 *
 * One broad shaft of light, like sun through a window, crosses the room
 * from left to right as the visitor scrolls down the page. It follows
 * the scroll with a gentle delay and comes to rest softly. It moves only
 * when the visitor scrolls, never on its own (WCAG 2.2.2). With reduced
 * motion, or without this script, the light stays still where the
 * stylesheet puts it. In White, the sun through leaves drifts a little
 * with the same scroll.
 *
 * The light's colour follows the visitor's own clock: the script names
 * the time of day on the page once, when it loads, and the stylesheet
 * tints the light. Nothing changes while the visitor is reading.
 */
(function () {
    'use strict';

    const shaft = document.querySelector('.wall-shaft');
    const glow = document.querySelector('.wall-glow');
    const leaves = document.querySelector('.wall-leaves');
    if (!shaft || !glow) {
        return;
    }

    // Morning from 5 to 12, afternoon to 18, evening the rest of the
    // day, by the visitor's clock, which the server does not know
    const hour = new Date().getHours();
    let daylight = 'evening';
    if (hour >= 5 && hour < 12) {
        daylight = 'morning';
    } else if (hour >= 12 && hour < 18) {
        daylight = 'afternoon';
    }
    document.documentElement.dataset.daylight = daylight;

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        return;
    }

    // Place the light at a point of its journey, from 0 (the left edge)
    // to 1 (the right edge); the glow at the top of the room follows it
    function place(journey) {
        const shaftX = (-45 + 150 * journey).toFixed(2) + 'vw';
        const glowX = (100 * journey).toFixed(1) + '%';
        shaft.style.setProperty('--shaft-x', shaftX);
        glow.style.setProperty('--glow-x', glowX);
        if (leaves) {
            const leavesX = (10 - 20 * journey).toFixed(2) + 'vw';
            leaves.style.setProperty('--leaves-x', leavesX);
        }
    }

    // How far down the page the visitor is, from 0 to 1
    function scrolled() {
        const page = document.documentElement;
        const travel = page.scrollHeight - window.innerHeight;
        return travel > 0 ? window.scrollY / travel : 0;
    }

    // Each frame the light covers a small part of the way still to go,
    // so it eases behind the scroll and stops without a jolt
    let current = scrolled();
    let target = current;
    let moving = false;

    function step() {
        current += (target - current) * 0.06;
        place(current);
        if (Math.abs(target - current) > 0.0005) {
            window.requestAnimationFrame(step);
        } else {
            moving = false;
        }
    }

    function follow() {
        target = scrolled();
        if (!moving) {
            moving = true;
            window.requestAnimationFrame(step);
        }
    }

    place(current);
    window.addEventListener('scroll', follow, {passive: true});
    window.addEventListener('resize', follow);
}());

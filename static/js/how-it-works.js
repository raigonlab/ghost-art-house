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

    // Arriving from another page by the footer's "How it works", the
    // facts open at once
    if (window.location.hash === '#how-it-works') {
        const how = document.getElementById('how-it-works');
        if (how) {
            how.open = true;
        }
    }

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

    // Snap stops, one at each step and one where the collection begins:
    // on a phone (see style.css) a swipe moves one step, forward or
    // back, so the story is read a picture at a time. The browser does
    // the moving; nothing holds the visitor's scroll
    panels.concat([null]).forEach(function (panel, index) {
        const stop = document.createElement('div');
        stop.className = panel ? 'story-stop' : 'story-stop story-stop-end';
        stop.setAttribute('aria-hidden', 'true');
        stop.style.setProperty('--stop', index);
        story.appendChild(stop);
    });
    document.documentElement.classList.add('story-snap');

    // Three fine segments over the bar, one for each step, that fill as
    // the visitor scrolls: they show the story has three pictures and
    // how far through it they are. Only drawn here, where the steps
    // share one frame; the step's own words ("01 · Made") already say
    // where a screen reader is, so the segments are hidden from it
    // The ending: on the last photo, the work on its new wall, one soft
    // band of sunlight crosses the picture once, carried by the scroll,
    // like the light that then crosses the collection's wall
    const sweep = document.createElement('div');
    sweep.className = 'story-sweep';
    sweep.setAttribute('aria-hidden', 'true');
    const lastPanel = panels[panels.length - 1];
    lastPanel.insertBefore(sweep, lastPanel.querySelector('.story-words'));

    const bar = story.querySelector('.story-bar');
    const meter = document.createElement('ol');
    meter.className = 'story-progress';
    meter.setAttribute('aria-hidden', 'true');
    const fills = panels.map(function () {
        const segment = document.createElement('li');
        const fill = document.createElement('span');
        segment.appendChild(fill);
        meter.appendChild(segment);
        return fill;
    });
    if (bar) {
        bar.insertBefore(meter, bar.firstChild);
        // The bar now lies over the photos, so each step's words stand
        // on top of it: they keep a gap above its real height, which
        // grows on a phone, where its lines wrap
        const fitBar = function () {
            story.style.setProperty('--bar', bar.offsetHeight + 'px');
        };
        fitBar();
        if ('ResizeObserver' in window) {
            new window.ResizeObserver(fitBar).observe(bar);
        } else {
            window.addEventListener('resize', fitBar);
        }
    }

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

    // The pictures blend: each later step dissolves in over the one
    // before soon after the scroll leaves a step, so
    // for a moment the two photos are seen through each other. The words
    // take turns: a sentence fades out before the next one fades in, so
    // two sentences never show at once
    function update() {
        const now = progress();
        panels.forEach(function (panel, index) {
            if (index > 0) {
                panel.style.opacity = clamp((now - (index - 1) - 0.1) / 0.5);
            }
            words[index].style.opacity = clamp(
                1 - Math.abs(now - index) / 0.45
            );
            // The first segment is full on arrival; each next one fills
            // on the way to its step
            fills[index].style.transform =
                'scaleX(' + clamp(now - index + 1) + ')';
        });
        // The light crosses in the last stretch, once the photo has fully
        // arrived: from the left edge to the right, brightest midway
        const crossing = clamp((now - (panels.length - 1.45)) / 0.45);
        sweep.style.transform =
            'translateX(' + (-100 + 200 * crossing).toFixed(2) + '%)';
        sweep.style.opacity = Math.sin(Math.PI * crossing).toFixed(3);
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

/* jshint esversion: 11 */
/*
 * The Drift and Grid switch on the auctions page (#60). Each choice is a
 * plain link that reloads the page, so the switch works without this
 * file. With it, a thumb slides under the choice before the page
 * changes, so the visitor sees the switch move. With reduced motion
 * asked for in the system, nothing slides and the link goes at once.
 */
(function () {
    const nav = document.querySelector('.view-switch');
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    if (!nav || reduced.matches) {
        return;
    }

    // The thumb: one filled pill that sits under the current choice
    const thumb = document.createElement('span');
    thumb.className = 'view-thumb';
    thumb.setAttribute('aria-hidden', 'true');
    nav.prepend(thumb);

    // Place the thumb exactly under one choice
    function placeUnder(option) {
        thumb.style.width = option.offsetWidth + 'px';
        thumb.style.transform = 'translateX(' + option.offsetLeft + 'px)';
    }

    const current = nav.querySelector('[aria-current="true"]');
    if (!current) {
        return;
    }
    // The first placing is instant: the thumb must not slide in on load
    thumb.style.transition = 'none';
    placeUnder(current);
    void thumb.offsetWidth;
    thumb.style.transition = '';
    // From now on the thumb, not the link, shows the choice
    nav.classList.add('view-switch-sliding');

    nav.querySelectorAll('.view-option').forEach(function (option) {
        option.addEventListener('click', function (event) {
            if (option === current) {
                return;
            }
            // Slide first, then follow the link once the thumb arrives
            event.preventDefault();
            current.removeAttribute('aria-current');
            option.setAttribute('aria-current', 'true');
            placeUnder(option);
            thumb.addEventListener('transitionend', function () {
                window.location.href = option.href;
            }, {once: true});
        });
    });
}());

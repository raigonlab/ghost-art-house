/* jshint esversion: 11 */
/*
 * The upload folder: the real file input covers the light paper area,
 * so a file dropped on it, or chosen with the keyboard, arrives exactly
 * as without this script. The script only adds what the eye needs: the
 * folder darkens while a file is held over it, and once a file is in,
 * a preview of the work and its name appear.
 * Object URLs: https://developer.mozilla.org/en-US/docs/Web/API/URL/createObjectURL_static
 */
document.querySelectorAll('.drop-zone').forEach(function (zone) {
    const input = zone.querySelector('input[type="file"]');
    const preview = zone.querySelector('[data-drop-preview]');
    const picture = preview.querySelector('img');
    const name = zone.querySelector('[data-drop-name]');
    let address = null;

    // Show that the folder is ready to take the file
    ['dragenter', 'dragover'].forEach(function (type) {
        zone.addEventListener(type, function () {
            zone.classList.add('is-over');
        });
    });
    ['dragleave', 'drop'].forEach(function (type) {
        zone.addEventListener(type, function () {
            zone.classList.remove('is-over');
        });
    });

    // Preview the chosen image; anything else just names the file, and
    // the server still checks the format and size
    input.addEventListener('change', function () {
        const file = input.files[0];
        if (address) {
            URL.revokeObjectURL(address);
            address = null;
        }
        if (!file) {
            preview.hidden = true;
            name.textContent = '';
            return;
        }
        name.textContent = file.name;
        if (file.type.startsWith('image/')) {
            address = URL.createObjectURL(file);
            picture.src = address;
            preview.hidden = false;
        } else {
            preview.hidden = true;
        }
    });
});

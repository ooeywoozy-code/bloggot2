document.addEventListener("DOMContentLoaded", function() {
    const toggle = document.getElementById('js-effects-toggle');

    if (!toggle) return;

    // Preference (default: enabled)
    const jsEnabled = localStorage.getItem('jsEffectsEnabled') !== 'false';
    toggle.checked = jsEnabled;

    applyJsEffects(jsEnabled);

    // Listen for changes
    toggle.addEventListener('change', function() {
        const enabled = this.checked;
        localStorage.setItem('jsEffectsEnabled', enabled);
        applyJsEffects(enabled);
    });

    function applyJsEffects(enabled) {
        const rainContainer = document.getElementById('rain-container');
        const lightningCanvas = document.getElementById('lightning-canvas');

        if (enabled) {
            // Enable effects
            if (rainContainer) rainContainer.style.display = 'block';
            if (lightningCanvas) lightningCanvas.style.display = 'block';
            document.body.style.pointerEvents = 'auto';
        } else {
            // Disable effects
            if (rainContainer) rainContainer.style.display = 'none';
            if (lightningCanvas) lightningCanvas.style.display = 'none';
        }
    }
});

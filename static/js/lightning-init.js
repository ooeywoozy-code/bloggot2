var canvas, ctx, lt, points = [];
var lightningSound;

document.addEventListener("DOMContentLoaded", function () {
    // Initialize sound
    lightningSound = new Audio('/static/sounds/click.mp3');
    lightningSound.volume = 0.3;

    canvas = document.createElement('canvas');
    canvas.id = 'lightning-canvas';
    canvas.style.position = 'fixed';
    canvas.style.top = '0';
    canvas.style.left = '0';
    canvas.style.width = '100%';
    canvas.style.height = '100%';
    canvas.style.pointerEvents = 'none';
    canvas.style.zIndex = '9999';
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;

    document.body.appendChild(canvas);
    ctx = canvas.getContext("2d");

    window.addEventListener('resize', function() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
        updatePoints();
    });

    function updatePoints() {
        points = [];
        points.push(new Vector(0, 0, canvas.width / 2, canvas.height / 2));
        points.push(new Vector(0, 0, 20, 20));
        points.push(new Vector(0, 0, canvas.width / 2, 20));
        points.push(new Vector(0, 0, canvas.width - 20, 20));
        points.push(new Vector(0, 0, 20, canvas.height - 20));
        points.push(new Vector(0, 0, canvas.width / 2, canvas.height - 20));
        points.push(new Vector(0, 0, canvas.width - 20, canvas.height - 20));
    }

    updatePoints();

    var opt = {
        Segments: 35,
        Threshold: 0.355,
        Width: 1,
        Color: 'white',
        Blur: 5,
        BlurColor: 'white',
        Alpha: 1,
        GlowColor: '#000055',
        GlowWidth: 40,
        GlowBlur: 100,
        GlowAlpha: 30
    };

    lt = new Lightning(opt);

    document.addEventListener("click", function(e) {
        // Check
        var effectsToggle = document.getElementById('js-effects-toggle');
        var effectsEnabled = effectsToggle ? effectsToggle.checked : true;

        if (!effectsEnabled) {
            return;
        }

   
        if (lightningSound) {
            // Makes audio really good and perfect and it doesnt definitely sound delayed and piss me off
            lightningSound.pause();
            lightningSound.currentTime = 0;
            lightningSound.play().catch(function(error) {
                console.log('Audio play failed:', error);
            });
        }

        var target = new Vector(0, 0, e.clientX, e.clientY);

        points.forEach(p => {
            lt.Cast(ctx, p, target);
        });

        setTimeout(() => {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        }, 200);
    });
});

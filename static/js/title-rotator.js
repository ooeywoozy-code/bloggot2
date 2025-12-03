(function() {
    'use strict';
    var phrases = [
        "HELLO WORLD!!",
        "FINAL PROJECT",
        "WELCOME BACK",
        "I <3 808",
        "LUCIUS XIONG",
        "BLOGGING WEBSITE"
    ];

    var width  = 26;
    var delay  = 110;
    var allFrames = [];

    function pad(s) { return s.padEnd(width, " "); }

    function noise(len) {
        var chars = "!@#$%^&*+=-_/\\<>[]{}?|~123456789";
        var out = "";
        for (var i = 0; i < len; i++)
            out += chars[Math.floor(Math.random()*chars.length)];
        return out;
    }

    function generateFramesForPhrase(phrase) {
        var frames = [];

        for (var i = 0; i < 10; i++)
            frames.push(pad(noise(phrase.length)));

        var revealed = new Array(phrase.length).fill(false);
        var revealOrder = [];
        for (var i = 0; i < phrase.length; i++) revealOrder.push(i);


        for (var i = revealOrder.length - 1; i > 0; i--) {
            var j = Math.floor(Math.random() * (i + 1));
            var temp = revealOrder[i];
            revealOrder[i] = revealOrder[j];
            revealOrder[j] = temp;
        }

        for (var step = 0; step <= phrase.length; step++) {

            if (step > 0) {
                revealed[revealOrder[step - 1]] = true;
            }

            for (var flick = 0; flick < 4; flick++) {
                var glitched = "";
                for (var pos = 0; pos < phrase.length; pos++) {
                    if (revealed[pos]) {
                        glitched += phrase[pos];
                    } else {
                        glitched += noise(1);
                    }
                }
                frames.push(pad(glitched));
            }
        }

        for (var i = 0; i < 6; i++) {
            frames.push(pad(" " + phrase + " "));
            frames.push(pad(phrase));
        }



        // break down
        var corrupted = new Array(phrase.length).fill(false);
        var corruptOrder = [];
        for (var i = 0; i < phrase.length; i++) corruptOrder.push(i);

        for (var i = corruptOrder.length - 1; i > 0; i--) {
            var j = Math.floor(Math.random() * (i + 1));
            var temp = corruptOrder[i];
            corruptOrder[i] = corruptOrder[j];
            corruptOrder[j] = temp;
        }

        for (var step = 0; step <= phrase.length; step++) {
            if (step > 0) {
                corrupted[corruptOrder[step - 1]] = true;
            }

            for (var flick = 0; flick < 3; flick++) {
                var broken = "";
                for (var pos = 0; pos < phrase.length; pos++) {
                    if (corrupted[pos]) {
                        broken += noise(1);
                    } else {
                        broken += phrase[pos];
                    }
                }
                frames.push(pad(broken));
            }
        }

        for (var i = 0; i < 10; i++)
            frames.push(pad(noise(phrase.length)));

        return frames;
    }

    function generateAllFrames() {
        allFrames = [];
        for (var i = 0; i < phrases.length; i++) {
            var phraseFrames = generateFramesForPhrase(phrases[i]);
            allFrames = allFrames.concat(phraseFrames);
        }
    }

    generateAllFrames();

    var idx = 0;
    var intervalId = null;

    function updateTitle() {
        document.title = allFrames[idx];
        idx = (idx + 1) % allFrames.length;

        if (idx === 0) {
            generateAllFrames();
        }
    }

    function startAnimation() {
        if (intervalId === null) {
            updateTitle(); 
            intervalId = setInterval(updateTitle, delay);
        }
    }

    if (document.readyState === "loading")
        document.addEventListener("DOMContentLoaded", startAnimation);
    else
        startAnimation();

    // on unfocus, brick
    //document.addEventListener('visibilitychange', function() {
    //    if (document.hidden && intervalId !== null) {
    //        clearInterval(intervalId);
    //        intervalId = null;
    //    } else if (!document.hidden && intervalId === null) {
    //        startAnimation();
    //    }
    //});

})();

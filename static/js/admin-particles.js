document.addEventListener('DOMContentLoaded', function() {
    const adminUsernames = document.querySelectorAll('.admin-username');

    adminUsernames.forEach(function(username) {
        const particleContainer = document.createElement('div');
        particleContainer.className = 'admin-particles';
        username.style.position = 'relative';
        username.appendChild(particleContainer);

        function createParticle() {
            const particle = document.createElement('div');
            particle.className = 'particle';

            // Rtd horizontal
            const xOffset = (Math.random() - 0.5) * 20;
            particle.style.setProperty('--x-offset', xOffset + 'px');

            // Rtd starting along the width of the username
            const startX = Math.random() * 100;
            particle.style.left = startX + '%';
            particle.style.bottom = '0';

            // Rtd delay
            const delay = Math.random() * 2;
            particle.style.animationDelay = delay + 's';

            particleContainer.appendChild(particle);

            // kill particle
            setTimeout(function() {
                if (particle.parentNode) {
                    particle.parentNode.removeChild(particle);
                }
            }, 3000 + (delay * 1000));
        }

        // Create particles at intervals
        function generateParticles() {
            createParticle();
            const nextDelay = 500 + Math.random() * 1000;
            setTimeout(generateParticles, nextDelay);
        }

        // Start generating particles
        generateParticles();
    });
});

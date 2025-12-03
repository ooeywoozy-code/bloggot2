// Rain effect with splat animation
var makeItRain = function() {
  var rainContainer = document.querySelector('.rain');
  if (!rainContainer) return;

  // Clear out everything
  rainContainer.innerHTML = '';

  var increment = 0;
  var drops = "";

  while (increment < 100) {
    // Random number between 98 and 1
    var randoHundo = Math.floor(Math.random() * (98 - 1 + 1) + 1);
    // Random number between 5 and 2
    var randoFiver = Math.floor(Math.random() * (5 - 2 + 1) + 2);
    // Increment
    increment += randoFiver;

    // Add in a new raindrop with various randomizations to certain CSS properties
    drops += '<div class="drop" style="left: ' + increment + '%; bottom: ' + (randoFiver + randoFiver - 1 + 100) + '%; animation-delay: 0.' + randoHundo + 's; animation-duration: 0.5' + randoHundo + 's;"><div class="stem" style="animation-delay: 0.' + randoHundo + 's; animation-duration: 0.5' + randoHundo + 's;"></div><div class="splat" style="animation-delay: 0.' + randoHundo + 's; animation-duration: 0.5' + randoHundo + 's;"></div></div>';
  }

  rainContainer.innerHTML = drops;
};

// Initialize rain when DOM is loaded
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', makeItRain);
} else {
  makeItRain();
}

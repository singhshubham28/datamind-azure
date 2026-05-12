// Text to be typed out word by word
const textToType = "Data Mind innovatively transforms data analysis and visualization, aiming to revolutionize the current landscape.";

// Function to animate typing effect
function typeText(index) {
  const el = document.getElementById('typing-text');
  if (!el) return; // ← FIX: stop if element doesn't exist (e.g. on Streamlit page)
  const text = textToType.slice(0, index);
  el.innerHTML = text;
  index++;
  if (index <= textToType.length) {
    setTimeout(function() {
      typeText(index);
    }, 30);
  }
}

// Wait for the page to load before triggering the typing effect
window.addEventListener('load', function() {
  typeText(0);
});

const setFavicon = (emoji) => {
  const canvas = document.createElement('canvas');
  canvas.height = 32;
  canvas.width = 32;
  const ctx = canvas.getContext('2d');
  ctx.font = '28px serif';
  ctx.fillText(emoji, -2, 24);
  const favicon = document.querySelector('link[rel=icon]');
  if (favicon) { favicon.href = canvas.toDataURL(); }
}
setFavicon('🧊');

function redirectURL() {
  window.location.href = "http://localhost:8501";
}
function redirect() {
  window.location.href = "http://localhost:8502";
}
function redirectHome() {
  window.location.href = "/";
}
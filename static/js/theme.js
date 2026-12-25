// Light and dark mode. The choice is remembered in the browser.
const savedTheme = localStorage.getItem("look");
document.documentElement.dataset.theme = savedTheme || "light";

// Helpers used by every page.

const SECTION_NAMES = JSON.parse(document.body.dataset.sections);   // {mcq: "MCQ", ...}
const LETTERS = "ABCD";

// Make an HTML element: el("p", {className: "muted"}, "Hello")
// Text is always added as TEXT, never as HTML. So "<script>" from the AI is shown, not run.
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(props)) {
    if (name in node) node[name] = value;
    else node.setAttribute(name, value);          // for example aria-label
  }
  node.append(...children.flat(Infinity).filter((child) => child !== null && child !== undefined));
  return node;
}

// Call our server. Throws an Error with a readable message if something fails.
async function api(path, body) {
  const options = body === undefined ? {} : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  };
  let response;
  try {
    response = await fetch("/api" + path, options);
  } catch {
    throw new Error("The server is not running. Start it with: python app.py");
  }
  const data = await response.json().catch(() => ({}));
  if (response.status === 401) location.href = "/login?next=" + encodeURIComponent(location.pathname + location.search + location.hash);
  if (!response.ok) throw new Error(data.error || "Request failed. Try again.");
  return data;
}

// Loading, empty and error boxes all look the same way on every page.
function stateBox(kind, message, action) {
  return el("div", { className: "state " + kind, role: kind === "error" ? "alert" : "status" }, el("p", {}, message), action);
}

// Show "loading", run the work, and show an error box with "Try again" if it fails.
async function load(box, work) {
  box.replaceChildren(stateBox("loading", "Loading…"));
  try {
    box.replaceChildren(...[await work()].flat(Infinity));
  } catch (error) {
    box.replaceChildren(stateBox("error", error.message, el("button", { type: "button", onclick: () => load(box, work) }, "Try again")));
  }
}

// Only http(s) links are allowed. rel protects our page from the opened one.
function sourceLink(title, url) {
  if (!/^https?:\/\//i.test(url || "")) return el("span", {}, title || "Unknown source");
  return el("a", { href: url, target: "_blank", rel: "noopener noreferrer" }, title);
}

function list(items, tag = "ul") {
  return el(tag, {}, items.map((item) => el("li", { className: "lines" }, item)));
}

// rows: lists of cells. Columns named in "numbers" are right-aligned.
function table(headings, rows, numbers = []) {
  const cell = (tag) => (value, i) => el(tag, { className: numbers.includes(i) ? "num" : "" }, value);
  return el("div", { className: "scroll" }, el("table", {},
    el("thead", {}, el("tr", {}, headings.map(cell("th")))),
    el("tbody", {}, rows.map((row) => el("tr", {}, row.map(cell("td")))))));
}

const percent = (value) => Math.round(value * 100) + "%";

// The server saves UTC time as "2026-01-31 14:05:00"
const dayText = (utc) => new Date(utc.replace(" ", "T") + "Z").toLocaleDateString("en-IN", { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" });

let toastTimer;
function toast(message) {
  const box = document.getElementById("toast");
  box.textContent = message;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { box.textContent = ""; }, 4000);
}

const logoutButton = document.getElementById("logout");
if (logoutButton) logoutButton.onclick = () => api("/logout", {}).then(() => { location.href = "/login"; }).catch((error) => toast(error.message));

// The menus at the top close after a click outside or the Escape key.
const menus = document.querySelectorAll(".menu");
document.addEventListener("click", (event) => { for (const menu of menus) if (menu.open && !menu.contains(event.target)) menu.open = false; });
document.addEventListener("keydown", (event) => { if (event.key === "Escape") for (const menu of menus) if (menu.open) { menu.open = false; menu.querySelector("summary").focus(); } });

// Light and dark: a button for visitors and the admin area, and a list in the settings
const themeButton = document.getElementById("theme"), settings = document.getElementById("settings");
const lookNow = () => document.documentElement.dataset.theme;
function showLook() { if (themeButton) themeButton.textContent = lookNow() === "dark" ? "Light mode" : "Dark mode"; }
function setLook(name) {
  document.documentElement.dataset.theme = name;
  localStorage.setItem("look", name);
  showLook();
  document.dispatchEvent(new Event("themechange"));    // charts redraw with new colours
}
if (themeButton) themeButton.onclick = () => setLook(lookNow() === "dark" ? "light" : "dark");
showLook();

// The settings are saved in this browser. "off" is the only saved word, so everything is on at first.
if (settings) {
  const list = document.getElementById("set-look");
  list.value = lookNow();
  list.onchange = () => setLook(list.value);
  for (const name of ["motion", "greeting"]) {
    const box = document.getElementById("set-" + name);
    box.checked = localStorage.getItem(name) !== "off";
    box.onchange = () => {
      if (box.checked) localStorage.removeItem(name); else localStorage.setItem(name, "off");
      document.dispatchEvent(new Event(name + "change"));
    };
  }
  document.getElementById("open-settings").onclick = () => { for (const menu of menus) menu.open = false; settings.showModal(); };
  document.getElementById("close-settings").onclick = () => settings.close();
  settings.onclick = (event) => { if (event.target === settings) settings.close(); };        // a click beside the card
}

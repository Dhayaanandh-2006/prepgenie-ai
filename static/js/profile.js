// The profile: "Edit" opens the fields, the picture changes while you type, and everything is saved without leaving the page.
const profileForm = document.getElementById("profile"), passwordForm = document.getElementById("password"), face = document.getElementById("face");
const editButton = document.getElementById("edit"), fields = document.getElementById("fields"), onlyEdit = document.getElementById("only-edit");
const cancelButton = document.getElementById("cancel"), noPhoto = document.getElementById("no-photo");

const after = /^\/[\w/-]*$/.test(new URLSearchParams(location.search).get("next") || "") && !new URLSearchParams(location.search).get("next").startsWith("//") ? new URLSearchParams(location.search).get("next") : "/";      // never another website
let photo = face.querySelector("img")?.getAttribute("src") || null;

const colour = () => profileForm.elements.colour.value, typedName = () => profileForm.elements.name.value.trim();
function picture(size) {
  return el("span", { className: `face ${size} ${colour()}`, "aria-hidden": "true" }, photo ? el("img", { src: photo, alt: "" }) : (typedName()[0] || "?").toUpperCase());
}
function redraw() {
  face.replaceChildren(picture("large"));
  document.getElementById("shown-name").textContent = typedName() || "Your name";
  document.getElementById("first-name").textContent = typedName().split(/\s+/)[0] || "you";
}
function redrawMenu() {                            // the small pictures at the top of the page
  for (const spot of document.querySelectorAll(".me .face")) spot.replaceWith(picture(""));
  document.getElementById("menu-name").textContent = typedName();
}
function editing(on) {
  fields.disabled = !on;
  onlyEdit.hidden = !on;
  editButton.hidden = on;
  if (on) profileForm.elements.name.focus();
  else editButton.focus();
}
editButton.onclick = () => editing(true);
if (cancelButton) cancelButton.onclick = () => { profileForm.reset(); redraw(); editing(false); };
profileForm.oninput = redraw;

function send(form, path, values, done) {
  form.onsubmit = async (event) => {
    event.preventDefault();
    const button = form.querySelector("[type=submit]");
    button.disabled = true;
    try { await api(path, values(Object.fromEntries(new FormData(form)))); done(); } catch (error) { toast(error.message); }
    button.disabled = false;
  };
}
send(profileForm, "/profile", (v) => ({ ...v, batch: v.batch ? Number(v.batch) : null }), () => {
  if (profileForm.dataset.new) { location.href = after; return; }
  for (const field of profileForm.elements) {      // "Cancel" now goes back to the saved values
    if (field.type === "radio") field.defaultChecked = field.checked;
    else if (field.options) for (const option of field.options) option.defaultSelected = option.selected;
    else if ("defaultValue" in field) field.defaultValue = field.value;
  }
  redrawMenu();
  editing(false);
  toast("Your profile is saved.");
});
if (passwordForm) send(passwordForm, "/profile/password", (v) => v, () => {
  if (!passwordForm.elements.old) return location.reload();        // from now on the old password is needed
  passwordForm.reset();
  toast("Your password is changed.");
});

// The photo itself is chosen and placed in photo.js
document.addEventListener("photochange", ({ detail }) => { photo = detail; noPhoto.hidden = !photo; redraw(); redrawMenu(); });
noPhoto.onclick = () => savePhoto("", "Your photo is removed.").catch((error) => toast(error.message));

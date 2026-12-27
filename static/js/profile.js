// The profile: "Edit" opens the fields, the picture changes while you type, and everything is saved without leaving the page.
const profileForm = document.getElementById("profile"), passwordForm = document.getElementById("password"), face = document.getElementById("face");
const editButton = document.getElementById("edit"), fields = document.getElementById("fields"), onlyEdit = document.getElementById("only-edit");
const cancelButton = document.getElementById("cancel"), photoInput = document.getElementById("photo"), noPhoto = document.getElementById("no-photo");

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

// The photo is cut to a small square here. Drawing it again also removes hidden details, such as the place where it was taken.
async function small(file) {
  const image = await createImageBitmap(file), side = Math.min(image.width, image.height), size = 320;
  const canvas = el("canvas", { width: size, height: size }), pen = canvas.getContext("2d");
  pen.fillStyle = "#fff";
  pen.fillRect(0, 0, size, size);
  pen.imageSmoothingQuality = "high";
  pen.drawImage(image, (image.width - side) / 2, (image.height - side) / 2, side, side, 0, 0, size, size);
  return canvas.toDataURL("image/jpeg", 0.85).split(",")[1];
}
async function savePhoto(text, message) {
  try {
    photo = (await api("/profile/photo", { photo: text })).photo;
    noPhoto.hidden = !photo;
    redraw();
    redrawMenu();
    toast(message);
  } catch (error) { toast(error.message); }
}
photoInput.onchange = async () => {
  const file = photoInput.files[0];
  photoInput.value = "";                           // so that the same photo can be chosen again
  if (!file) return;
  let text;
  try { text = await small(file); } catch { toast("This picture does not open. Choose a JPG or PNG picture."); return; }
  savePhoto(text, "Your photo is saved.");
};
noPhoto.onclick = () => savePhoto("", "Your photo is removed.");

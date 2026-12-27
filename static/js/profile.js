// The profile: the picture changes while you type, and both forms are saved without leaving the page.
const profileForm = document.getElementById("profile"), passwordForm = document.getElementById("password"), face = document.getElementById("face");

const after = /^\/[\w/-]*$/.test(new URLSearchParams(location.search).get("next") || "") && !new URLSearchParams(location.search).get("next").startsWith("//") ? new URLSearchParams(location.search).get("next") : "/";      // never another website

profileForm.oninput = () => {
  const name = profileForm.elements.name.value.trim();
  face.className = "face large " + profileForm.elements.colour.value;
  face.textContent = (name[0] || "?").toUpperCase();
  document.getElementById("shown-name").textContent = name || "Your name";
};

function send(form, path, values, done) {
  form.onsubmit = async (event) => {
    event.preventDefault();
    const button = form.querySelector("button");
    button.disabled = true;
    try { await api(path, values(Object.fromEntries(new FormData(form)))); done(); } catch (error) { toast(error.message); }
    button.disabled = false;
  };
}
send(profileForm, "/profile", (v) => ({ ...v, batch: v.batch ? Number(v.batch) : null }), () => { if (profileForm.dataset.new) location.href = after; else { toast("Your profile is saved."); const small = document.querySelector(".top .face"); small.className = "face " + profileForm.elements.colour.value; small.textContent = face.textContent; } });
if (passwordForm) send(passwordForm, "/profile/password", (v) => v, () => { passwordForm.reset(); toast("Your password is changed."); });

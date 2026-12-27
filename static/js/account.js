// The Sign up page and the Log in page. Each step is a card, and only one card is shown.
const accountForm = document.getElementById("account"), isNew = Boolean(accountForm.dataset.new);
const mailForm = document.getElementById("mail-form"), codeForm = document.getElementById("code-form");
const next = new URLSearchParams(location.search).get("next"), wantedPage = new URL(next && URL.canParse(next, location.origin) ? next : "/", location.origin);
const byId = (id) => document.getElementById(id);

document.querySelector("[data-keep]").search = location.search;      // the other page also goes back to the wanted page

function goOn(admin) {
  if (isNew) location.replace("/profile?new=1" + (next ? "&next=" + encodeURIComponent(wantedPage.pathname) : ""));
  else if (admin && !next) location.replace("/admin");
  else location.replace(wantedPage.origin === location.origin ? wantedPage.href : "/");      // never to another website
}

function show(step) {
  for (const card of document.querySelectorAll(".door-card")) card.hidden = card.id !== step;
  byId(step).querySelector("input").focus();
}

// Every form: switch the button off, do the work, and show what went wrong.
function handle(form, trouble, work) {
  form.onsubmit = async (event) => {
    event.preventDefault();
    const button = form.querySelector("[type=submit]");
    if (button.disabled) return;
    button.disabled = true;
    trouble.hidden = true;
    try { await work(Object.fromEntries(new FormData(form))); } catch (error) { trouble.textContent = error.message; trouble.hidden = false; }
    button.disabled = false;
  };
}

handle(accountForm, byId("problem"), async (values) => {
  const { admin, verify, wait } = await api(isNew ? "/signup" : "/login", values);
  if (verify) askCode(verify, wait);
  else goOn(admin);
});

if (mailForm) {
  byId("by-code").onclick = () => {
    const typed = accountForm.elements.email.value.trim();
    if (typed.includes("@")) mailForm.elements.email.value = typed;
    show("step-mail");
  };
  handle(mailForm, byId("mail-problem"), async (values) => { const { verify, wait } = await api("/login/code", values); askCode(verify, wait); });
}

// The code from the mail
let clock;
function askCode(email, wait) {
  byId("code-email").textContent = email;
  codeForm.reset();
  byId("code-problem").hidden = true;
  show("step-code");
  waitForNext(wait);
}
function waitForNext(seconds) {
  const button = byId("code-again"), end = Date.now() + seconds * 1000;
  const count = () => {
    const left = Math.ceil((end - Date.now()) / 1000);
    button.disabled = left > 0;
    button.textContent = left > 0 ? `Send a new code in ${left} s` : "Send a new code";
    if (left <= 0) clearInterval(clock);
  };
  clearInterval(clock);
  clock = setInterval(count, 500);
  count();
}
if (codeForm) {
  const box = codeForm.elements.code, trouble = byId("code-problem");
  box.oninput = () => { box.value = box.value.replace(/\D/g, "").slice(0, 6); if (box.value.length === 6) codeForm.requestSubmit(); };
  handle(codeForm, trouble, async (values) => {
    try { await api(isNew ? "/signup/verify" : "/login/code/verify", values); goOn(); } catch (error) { box.select(); throw error; }
  });
  byId("code-again").onclick = async ({ target }) => {
    target.disabled = true;
    trouble.hidden = true;
    try {
      const { wait } = await (isNew ? api("/signup/code", {}) : api("/login/code", { email: byId("code-email").textContent }));
      waitForNext(wait);
      box.value = "";
      toast("A new code is on its way.");
    } catch (error) { trouble.textContent = error.message; trouble.hidden = false; target.disabled = false; }
  };
  for (const button of document.querySelectorAll("[data-back]")) button.onclick = () => show("step-one");
}

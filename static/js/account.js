// The Sign up page and the Log in page.
const accountForm = document.getElementById("account"), problem = document.getElementById("problem");
const next = new URLSearchParams(location.search).get("next"), wantedPage = new URL(next && URL.canParse(next, location.origin) ? next : "/", location.origin);

document.querySelector("[data-keep]").search = location.search;      // the other page also goes back to the wanted page

accountForm.onsubmit = async (event) => {
  event.preventDefault();
  const button = accountForm.querySelector("button");
  button.disabled = true;
  problem.hidden = true;
  try {
    const { admin, verify, wait } = await api(accountForm.dataset.new ? "/signup" : "/login", Object.fromEntries(new FormData(accountForm)));
    if (verify) return askCode(verify, wait);
    if (accountForm.dataset.new) return toProfile();
    if (admin && !next) return location.replace("/admin");
    location.replace(wantedPage.origin === location.origin ? wantedPage.href : "/");      // never to another website
  } catch (error) {
    problem.textContent = error.message;
    problem.hidden = false;
    button.disabled = false;
  }
};

function toProfile() { location.replace("/profile?new=1" + (next ? "&next=" + encodeURIComponent(wantedPage.pathname) : "")); }

// Step 2: the code from the mail.
const codeForm = document.getElementById("code-form");
let clock;
function askCode(email, wait) {
  accountForm.hidden = true;
  codeForm.hidden = false;
  document.getElementById("code-email").textContent = email;
  document.querySelectorAll(".way-steps li").forEach((li, i) => { li.className = i === 0 ? "done" : i === 1 ? "now" : ""; });
  codeForm.elements.code.focus();
  waitForNext(wait);
}
function waitForNext(seconds) {
  const button = document.getElementById("code-again"), end = Date.now() + seconds * 1000;
  const show = () => { const left = Math.ceil((end - Date.now()) / 1000); button.disabled = left > 0; button.textContent = left > 0 ? `Send a new code in ${left} s` : "Send a new code"; if (left <= 0) clearInterval(clock); };
  clearInterval(clock);
  clock = setInterval(show, 500);
  show();
}
if (codeForm) {
  const trouble = document.getElementById("code-problem"), say = (text) => { trouble.textContent = text; trouble.hidden = !text; };
  codeForm.elements.code.oninput = ({ target }) => { target.value = target.value.replace(/\D/g, "").slice(0, 6); if (target.value.length === 6) codeForm.requestSubmit(); };
  codeForm.onsubmit = async (event) => {
    event.preventDefault();
    const button = codeForm.querySelector("[type=submit]");
    if (button.disabled) return;
    button.disabled = true;
    say("");
    try { await api("/signup/verify", { code: codeForm.elements.code.value }); toProfile(); } catch (error) { say(error.message); codeForm.elements.code.select(); button.disabled = false; }
  };
  document.getElementById("code-again").onclick = async ({ target }) => {
    target.disabled = true;
    say("");
    try { waitForNext((await api("/signup/code", {})).wait); toast("A new code is on its way."); codeForm.elements.code.value = ""; } catch (error) { say(error.message); target.disabled = false; }
  };
  document.getElementById("code-back").onclick = () => { codeForm.hidden = true; accountForm.hidden = false; accountForm.querySelector("button").disabled = false; document.querySelectorAll(".way-steps li").forEach((li, i) => { li.className = i ? "" : "now"; }); };
}

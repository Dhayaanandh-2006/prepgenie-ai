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
    const { admin } = await api(accountForm.dataset.new ? "/signup" : "/login", Object.fromEntries(new FormData(accountForm)));
    if (accountForm.dataset.new) return location.replace("/profile?new=1" + (next ? "&next=" + encodeURIComponent(wantedPage.pathname) : ""));
    if (admin && !next) return location.replace("/admin");
    location.replace(wantedPage.origin === location.origin ? wantedPage.href : "/");      // never to another website
  } catch (error) {
    problem.textContent = error.message;
    problem.hidden = false;
    button.disabled = false;
  }
};

// Sends an own interview experience to the admin.
const share = document.getElementById("share");
share.onsubmit = async (event) => {
  event.preventDefault();
  const button = share.querySelector("button"), values = Object.fromEntries(new FormData(share));
  button.disabled = true;
  try {
    await api("/experiences", { ...values, year: Number(values.year) });
    share.replaceChildren(el("p", {}, "Thank you. It is shown here as soon as the admin has read it."));
  } catch (error) { toast(error.message); button.disabled = false; }
};

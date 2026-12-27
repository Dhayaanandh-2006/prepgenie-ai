// Search in the list of students.
const find = document.getElementById("find"), rows = [...document.querySelectorAll("#rows tr")];
if (find && rows.length) find.oninput = () => {
  const words = find.value.toLowerCase().split(/\s+/).filter(Boolean);
  for (const row of rows) row.hidden = !words.every((word) => row.textContent.toLowerCase().includes(word));
  document.getElementById("nothing").hidden = rows.some((row) => !row.hidden);
};

// Interview experiences: show or delete.
for (const button of document.querySelectorAll("[data-action]")) button.onclick = async () => {
  if (button.dataset.action === "delete" && !confirm("Delete this experience for ever?")) return;
  button.disabled = true;
  try {
    const reply = await fetch("/admin/experiences/" + button.parentElement.dataset.story, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ action: button.dataset.action }) });
    if (!reply.ok) throw new Error();
    location.reload();
  } catch { toast("It was not saved. Try again."); button.disabled = false; }
};

// The coding tracker: every tick is saved at once.
const ticks = [...document.querySelectorAll(".dsa input")];
function showDone() {
  const done = ticks.filter((t) => t.checked).length;
  document.getElementById("done-count").textContent = `${done} of ${ticks.length} solved`;
  document.getElementById("done-bar").value = done;
  for (const part of document.querySelectorAll(".dsa")) { const all = [...part.querySelectorAll("input")]; part.querySelector("summary span").textContent = `${all.filter((t) => t.checked).length} of ${all.length}`; }
}
for (const tick of ticks) tick.onchange = async () => {
  showDone();
  try { await api("/tracker", { problem: tick.value, done: tick.checked }); } catch (error) { toast(error.message); tick.checked = !tick.checked; showDone(); }
};
showDone();

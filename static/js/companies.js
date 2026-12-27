// First make sure that the questions of this company are saved as a topic.
document.querySelectorAll("[data-go]").forEach((button) => {
  button.onclick = async () => {
    button.disabled = true;
    try {
      const { topic_id } = await api("/companies/" + button.dataset.company, {});
      location.href = "/topic/" + topic_id;
    } catch (error) { toast(error.message); }
    button.disabled = false;
  };
});

const problems = document.getElementById("problems"), wantedIds = problems.dataset.ids.split(" ");
api("/challenges").then((all) => problems.replaceChildren(problemList(onlyThese(all, wantedIds), "", "/code?list=" + problems.dataset.list)))
  .catch((error) => problems.replaceChildren(stateBox("error", error.message)));

// Rounds, Coding, Prepare. The arrow keys work too, as in every list of tabs.
const partTabs = [...document.querySelectorAll("#parts [role=tab]")];
function openPart(tab, focus) {
  for (const t of partTabs) {
    t.setAttribute("aria-selected", t === tab);
    t.tabIndex = t === tab ? 0 : -1;
    document.getElementById(t.getAttribute("aria-controls")).hidden = t !== tab;
  }
  if (focus) tab.focus();
}
partTabs.forEach((tab, i) => {
  tab.onclick = () => openPart(tab);
  tab.onkeydown = ({ key }) => { const step = { ArrowRight: 1, ArrowLeft: -1 }[key]; if (step) openPart(partTabs[(i + step + partTabs.length) % partTabs.length], true); };
});

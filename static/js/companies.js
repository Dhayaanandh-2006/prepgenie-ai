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

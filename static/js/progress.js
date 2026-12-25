function accuracyBlock(title, rows) {
  return el("section", { className: "sheet" }, el("h2", {}, title),
    percentChart(rows.map((r) => ({ name: r.name, value: r.accuracy, detail: `${r.right} of ${r.attempts} right` })), title),
    table(["Name", "Right", "Attempts", "Accuracy"], rows.map((r) => [r.name, String(r.right), String(r.attempts), percent(r.accuracy)]), [1, 2, 3]));
}

function cardList(title, questions, emptyText) {
  return [el("h2", {}, title), ...(questions.length
    ? questions.map((q, i) => el("div", {}, el("p", { className: "muted" }, "Topic: ", el("a", { href: "/topic/" + q.topic_id }, q.topic)), questionCard(q, i + 1)))
    : [stateBox("empty", emptyText)])];
}

load(document.getElementById("progress"), async () => {
  const data = await api("/progress");
  const lists = cardList("Bookmarks", data.bookmarks, "No bookmarks yet. Press “Bookmark” on any question to keep it here.");
  if (!data.attempts) {
    return [stateBox("empty", "No answers yet. Open a topic, view an answer and mark it right or wrong.", el("a", { href: "/", className: "button" }, "Choose a topic")), ...lists];
  }
  return [
    el("section", { className: "sheet marks" }, el("p", { className: "big" }, percent(data.right / data.attempts)), el("p", {}, `${data.right} right out of ${data.attempts} attempts`)),
    accuracyBlock("Accuracy by topic", data.topics), accuracyBlock("Accuracy by question type", data.sections),
    ...cardList("Wrong questions to retry", data.retry, "Nothing to retry. Questions you get wrong will appear here."), ...lists,
  ];
});

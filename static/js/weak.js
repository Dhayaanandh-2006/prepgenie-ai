load(document.getElementById("weak"), async () => {
  const data = await api("/weak-topics");
  if (!data.attempts) {
    return stateBox("empty", "No answers yet. Practice a few questions, then come back to see your weak topics.", el("a", { href: "/", className: "button" }, "Choose a topic"));
  }
  const useModel = data.mode === "model";
  const title = useModel ? "Chance of a wrong answer" : "Accuracy by topic, weakest first";
  const value = (t) => (useModel ? t.wrong_chance : t.accuracy);
  const parts = [
    el("p", { className: "notice" }, data.message),
    data.attempts < data.needed ? el("p", {}, `${data.attempts} of ${data.needed} attempts `, el("progress", { max: data.needed, value: data.attempts, "aria-label": "Attempts so far" })) : "",
    el("section", { className: "sheet" }, el("h2", {}, title),
      percentChart(data.topics.map((t) => ({ name: t.topic, value: value(t), detail: `${t.right} of ${t.attempts} right` })), title),
      table(["Topic", ...(useModel ? ["Chance of wrong"] : []), "Accuracy", "Attempts"],
        data.topics.map((t) => [el("a", { href: "/topic/" + t.topic_id }, t.topic), ...(useModel ? [percent(t.wrong_chance)] : []), percent(t.accuracy), String(t.attempts)]), [1, 2, 3])),
  ];
  if (data.report) {
    const r = data.report;
    parts.push(el("section", { className: "sheet" }, el("h2", {}, "Is the model any good?"),
      el("p", {}, `Tested on your newest ${r.tested_on} attempts, which it did not see while learning. The baseline always predicts your average.`),
      table(["Measure", "Model", "Baseline"], [
        ["Accuracy (higher is better)", percent(r.model_accuracy), percent(r.baseline_accuracy)],
        ["Brier score (lower is better)", r.model_brier.toFixed(3), r.baseline_brier.toFixed(3)]], [1, 2])));
  }
  if (data.weights) {
    parts.push(el("section", { className: "sheet" }, el("h2", {}, "What the model looks at"),
      el("p", {}, "A positive weight raises the chance of a wrong answer. A negative weight lowers it."),
      table(["Feature", "Weight"], data.weights.map((w) => [w.feature, w.weight.toFixed(2)]), [1])));
  }
  return parts;
});

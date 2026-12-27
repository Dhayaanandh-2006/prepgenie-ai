// 10 questions a day. A day counts when all of them are answered, right or wrong.
const box = document.getElementById("daily"), strip = el("section", { className: "sheet streak" });
let data, steps;

function drawTop() {
  const done = data.questions.filter((q) => q.last !== null).length, right = data.questions.filter((q) => q.last).length;
  const words = data.finished ? `Finished for today: ${right} of ${data.questions.length} right. Come back tomorrow.`
    : `${done} of ${data.questions.length} done. ` + (data.streak ? "Finish today to keep your streak." : "Finish all of them to start a streak.");
  strip.replaceChildren(
    el("div", {}, el("p", { className: "big" }, `${data.streak} ${data.streak === 1 ? "day" : "days"}`), el("p", {}, "in a row", data.best > data.streak ? el("span", { className: "muted" }, ` (your best: ${data.best})`) : null)),
    el("ol", { className: "week", "aria-label": "The last 14 days" }, data.days.map((d) => {
      const date = new Date(d.day + "T00:00:00");
      return el("li", { className: d.done ? "done" : "", title: `${date.toDateString()}: ${d.done ? "finished" : "not finished"}` }, el("span", {}, date.toLocaleDateString("en-IN", { weekday: "narrow" })), el("strong", {}, String(date.getDate())));
    })),
    el("p", { className: "muted", role: "status" }, words));
}

document.addEventListener("attempt", async ({ detail }) => {
  const q = data.questions.find((x) => x.id === detail.id);
  if (!q) return;
  q.last = Number(detail.correct);
  steps.refresh();
  if (!data.finished && data.questions.every((x) => x.last !== null)) {
    try {
      const { questions, ...now } = await api("/daily");                // the server counts the day
      Object.assign(data, now);
      if (data.finished) window.party?.();
    } catch (error) { toast(error.message); }
  }
  drawTop();
});

load(box, async () => {
  data = await api("/daily");
  drawTop();
  const look = (q) => (q.last === null ? "" : q.last ? "right" : "wrong"), open = data.questions.findIndex((q) => q.last === null);
  steps = stepper({ items: data.questions, draw: questionCard, look, start: Math.max(0, open), label: "Questions of today" });
  return [strip, el("div", { className: "sheet palette" }, steps.numbers), steps.place,
    el("div", { className: "actions" }, el("button", { type: "button", className: "quiet", onclick: () => steps.back() }, "← Back"), el("button", { type: "button", onclick: () => steps.next() }, "Next →"))];
});

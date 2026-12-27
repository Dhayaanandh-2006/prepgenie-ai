// The report of one mock test: score, subjects, time, older scores and all solutions.
const box = document.getElementById("report");

function tiles(r) {
  const tile = (value, words) => el("div", { className: "tile" }, el("span", { className: "big" }, value), el("span", {}, words));
  return el("section", { className: "sheet tiles" },
    tile(r.score === null ? "–" : percent(r.score), `${r.right} of ${r.graded} right`),
    tile(String(r.wrong), "wrong"), tile(String(r.skipped), "not answered"),
    tile(clockText(r.seconds), `used of ${r.minutes} minutes`),
    tile(r.results.length ? clockText(r.seconds / r.results.length) : "–", `for each question. You had ${clockText(r.pace)}`));
}

function subjects(r) {
  const marked = r.areas.filter((a) => a.score !== null);
  return el("section", { className: "sheet" }, el("h2", {}, "Score by subject"),
    marked.length ? percentChart(marked.map((a) => ({ name: a.name, value: a.score, detail: `${a.right} right, ${a.wrong} wrong, ${a.skipped} empty` })), "Score by subject") : null,
    table(["Subject", "Right", "Wrong", "Empty", "Time for one"], r.areas.map((a) => [a.name, String(a.right), String(a.wrong), String(a.skipped), clockText(a.seconds / a.questions)]), [1, 2, 3, 4]));
}

function study(r) {
  return el("section", { className: "sheet" }, el("h2", {}, "What to study next"),
    r.next.length ? el("ol", {}, r.next.map((a) => el("li", {}, el("strong", {}, `${a.name} (${percent(a.score)}). `), a.text)))
      : el("p", {}, "No subject is under 70%. Take a longer test, or one of a harder company."));
}

function older(r) {
  if (!r.before.length || r.score === null) return null;
  const last = r.before.at(-1).score, change = Math.round((r.score - last) * 100);
  return el("section", { className: "sheet" }, el("h2", {}, "Your older scores in this test"),
    el("p", {}, change > 0 ? `${change} points better than last time.` : change < 0 ? `${-change} points lower than last time.` : "The same as last time."),
    el("ol", { className: "bars" }, [...r.before, r].map((t) => {
      const bar = el("span", { className: "bar" });
      bar.style.setProperty("--h", Math.max(3, t.score * 100) + "%");
      const inside = [el("strong", {}, percent(t.score)), bar, el("span", { className: "muted" }, dayText(t.submitted_at))];
      return el("li", {}, t === r ? inside : el("a", { href: "/report/" + t.id }, inside));
    })));
}

function answers(r) {
  const card = (q, number) => {
    const chosen = q.public.options ? q.public.options[q.given] : q.given;
    const slow = q.seconds > r.pace * 1.5 ? " (long)" : "";
    return el("article", { className: "sheet marks card" }, cardHeader(q, number), questionBody(q), q.public.options ? list(q.public.options) : null,
      el("p", { className: "lines" }, el("strong", {}, "You answered: "), chosen || "nothing", el("span", { className: "muted" }, ` · ${clockText(q.seconds)}${slow}`)), verdict(q.was_correct),
      el("div", { className: "answer" }, solvedAnswer(q), q.given && q.was_correct === null ? markButtons(q, null, "mock") : null));
  };
  const look = (q) => (!q.given ? "empty" : q.was_correct === null ? "" : q.was_correct ? "right" : "wrong");
  const place = el("div");
  function draw(onlyWrong) {
    const items = onlyWrong ? r.results.filter((q) => look(q) !== "right") : r.results;
    if (!items.length) return place.replaceChildren(stateBox("empty", "Nothing here. Every answer was right."));
    const steps = stepper({ items, draw: (q) => card(q, r.results.indexOf(q) + 1), look });
    [...steps.numbers.children].forEach((button, i) => { button.textContent = r.results.indexOf(items[i]) + 1; });
    place.replaceChildren(el("div", { className: "sheet palette" }, steps.numbers), steps.place,
      el("div", { className: "actions" }, el("button", { type: "button", className: "quiet", onclick: steps.back }, "← Back"), el("button", { type: "button", onclick: steps.next }, "Next →")));
  }
  const only = el("input", { type: "checkbox", onchange: () => draw(only.checked) });
  draw(false);
  return el("section", {}, el("div", { className: "title-row" }, el("h2", {}, "All questions with solutions"), el("label", { className: "bubble" }, only, el("span", {}, "Only the wrong and empty ones"))), place);
}

load(box, async () => {
  const r = await api("/mocks/" + box.dataset.id);
  document.querySelector("h1").textContent = r.title;
  if (new URLSearchParams(location.search).get("new")) {
    history.replaceState(null, "", location.pathname);
    if (r.score >= .7) window.party?.();                         // fireworks for 70% or more
  }
  return [el("p", { className: "muted" }, dayText(r.submitted_at)), tiles(r), study(r), subjects(r), older(r), answers(r)].filter(Boolean);
});

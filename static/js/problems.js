// The list of coding questions, used on the Compiler page and on the Companies page.
const solved = JSON.parse(localStorage.getItem("solved") || "{}");      // {question id: best time in seconds, or 0 without the clock}
const minutesText = (seconds) => `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;
const LEVEL_NAMES = { easy: "Easy", medium: "Med.", hard: "Hard" };

// Only the questions of one company, numbered 1, 2, 3 and so on.
const onlyThese = (all, ids) => all.filter((q) => ids.includes(q.id)).map((q, i) => ({ ...q, number: i + 1 }));

function problemList(questions, current, page = "/code") {
  let level = "", status = "";
  const rows = el("ul", { className: "problems" }), count = el("p", { className: "muted", role: "status" });
  const search = el("input", { type: "search", placeholder: "Search questions", "aria-label": "Search questions", oninput: () => draw() });
  const found = () => questions.filter((q) => (!level || q.level === level) && (!status || (q.id in solved) === (status === "solved"))
    && `${q.number}. ${q.title}`.toLowerCase().includes(search.value.trim().toLowerCase()));
  const draw = () => {
    const shown = found();
    count.textContent = `${questions.filter((q) => q.id in solved).length} of ${questions.length} solved` + (shown.length < questions.length ? ` · ${shown.length} shown` : "");
    random.disabled = !shown.length;
    rows.replaceChildren(...shown.map((q) => el("li", {}, el("a", { href: `${page}#${q.id}`, className: "problem", "aria-current": q.id === current ? "true" : "false" },
      el("span", { className: "problem-done", role: "img", "aria-label": q.id in solved ? "Solved" : "Not solved" }, q.id in solved ? "✓" : ""), el("span", { className: "problem-title" }, `${q.number}. ${q.title}`),
      el("span", { className: "problem-time" }, solved[q.id] ? "best " + minutesText(solved[q.id]) : `${q.minutes} min`), el("span", { className: "level " + q.level }, LEVEL_NAMES[q.level])))));
    if (!shown.length) rows.append(el("li", { className: "problem" }, "No question fits. Change the search or the filter."));
  };
  const filter = (label, choices, set) => el("select", { "aria-label": label, onchange: (event) => { set(event.target.value); draw(); } }, choices.map(([value, name]) => el("option", { value }, name)));
  const random = el("button", { type: "button", className: "quiet", onclick: () => { const others = found().filter((q) => q.id !== current), shown = others.length ? others : found(); location.href = `${page}#${shown[Math.floor(Math.random() * shown.length)].id}`; } }, "Pick one for me");
  const bar = el("div", { className: "problem-bar" }, search, filter("Level", [["", "All levels"], ["easy", "Easy"], ["medium", "Medium"], ["hard", "Hard"]], (v) => { level = v; }),
    filter("Status", [["", "All"], ["todo", "Not solved"], ["solved", "Solved"]], (v) => { status = v; }), random);
  draw();
  return el("div", {}, bar, count, rows);
}

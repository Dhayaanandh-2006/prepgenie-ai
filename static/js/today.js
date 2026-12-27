// The line at the top of the home page: the streak, and what the plan says for today.
(async () => {
  const box = document.getElementById("today");
  try {
    const now = await api("/today"), open = now.tasks.filter((t) => !t.done);
    box.replaceChildren(
      el("div", {}, el("h2", {}, now.finished ? "Daily questions finished" : "10 questions today"), el("p", { className: "muted" }, now.streak ? `${now.streak} ${now.streak === 1 ? "day" : "days"} in a row` : "Start a streak today"),
        el("a", { className: "button", href: "/daily" }, now.finished ? "Look at them" : "Start")),
      el("div", {}, el("h2", {}, now.left > 0 ? `${now.left} ${now.left === 1 ? "day" : "days"} to your drive` : "Your study plan"),
        now.left > 0 ? el("p", { className: "muted" }, open.length ? `${open.length} of ${now.tasks.length} tasks open today. Next: ${open[0].text}` : "All tasks of today are done.") : el("p", { className: "muted" }, "Say when your drive is, and get tasks for each day."),
        el("a", { className: "button", href: "/plan" }, now.left > 0 ? "Open my plan" : "Make a plan")));
    box.hidden = false;
  } catch { /* the page works without this line */ }
})();

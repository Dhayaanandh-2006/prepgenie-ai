// The study plan: a short form, then the tasks of today, what is left from before, and all days.
const box = document.getElementById("plan");
const nice = (day) => new Date(day + "T00:00:00").toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });

function setupForm(data) {
  const now = data.setup || { drive: "", language: "python", hours: 2, company: "" };
  const select = (name, options, value) => el("select", { name }, Object.entries(options).map(([key, text]) => el("option", { value: key, selected: String(value) === key }, text)));
  const button = el("button", { type: "submit" }, data.setup ? "Change my plan" : "Make my plan");
  const form = el("form", {},
    el("div", { className: "fields" },
      el("label", {}, "My drive is on", el("input", { type: "date", name: "drive", required: true, min: data.today, value: now.drive })),
      el("label", {}, "My language", select("language", data.languages, now.language)),
      el("label", {}, "Time each day", select("hours", { 1: "1 hour", 2: "2 hours", 3: "3 hours", 4: "4 hours or more" }, now.hours)),
      el("label", {}, "Company", select("company", { "": "Any company", ...data.companies }, now.company))), button);
  form.onsubmit = async (event) => {
    event.preventDefault();
    button.disabled = true;
    try {
      const values = Object.fromEntries(new FormData(form));
      box.replaceChildren(...show(await api("/plan", { ...values, hours: Number(values.hours) })));
      scrollTo(0, 0);
    } catch (error) { toast(error.message); button.disabled = false; }
  };
  return form;
}

function show(data) {
  if (!data.plan) {
    return [el("section", { className: "sheet" }, el("p", {}, "Say when your drive is. You get a few small tasks for each day: first the programming language, then data structures, then databases, systems and networks. Aptitude runs through all days, and the last days are for the company and interviews."), setupForm(data))];
  }
  const all = data.plan.flatMap((d) => d.tasks), bar = el("progress", { max: all.length, "aria-label": "Finished tasks" }), count = el("span");
  const refresh = () => { const done = all.filter((t) => t.done).length; bar.value = done; count.textContent = `${done} of ${all.length} tasks done`; };

  function taskLine(task) {
    const tick = el("input", { type: "checkbox", checked: task.done, "aria-label": "Done: " + task.text, onchange: async () => {
      task.done = tick.checked;
      for (const other of box.querySelectorAll("input[type=checkbox]")) if (other.dataset.key === task.key) other.checked = task.done;
      refresh();
      try { await api("/plan/task", { key: task.key, done: task.done }); } catch (error) { toast(error.message); tick.checked = task.done = !task.done; refresh(); }
    } });
    tick.dataset.key = task.key;
    return el("li", {}, el("span", { className: "bubble" }, tick), el("a", { href: task.link }, task.text));
  }
  const tasks = (items) => el("ul", { className: "tasks" }, items.map(taskLine));

  const now = data.plan.find((d) => d.date === data.today), late = data.plan.filter((d) => d.date < data.today).flatMap((d) => d.tasks).filter((t) => !t.done && !/^(daily|rest):/.test(t.key));
  const weeks = [];
  data.plan.forEach((d, i) => { if (i % 7 === 0) weeks.push([]); weeks.at(-1).push(d); });
  refresh();
  return [
    el("section", { className: "sheet done-strip" }, el("strong", {}, data.left > 1 ? `${data.left} days left` : data.left === 1 ? "The drive is tomorrow" : data.left === 0 ? "The drive is today. Good luck!" : "The drive is over"), count, bar),
    now ? el("section", { className: "sheet" }, el("h2", {}, `Today: ${now.part}`), tasks(now.tasks)) : null,
    late.length ? el("section", { className: "sheet" }, el("h2", {}, `Left from earlier days (${late.length})`), el("p", { className: "muted" }, "Do one of these a day. You need not do all of them at once."), tasks(late.slice(0, 5))) : null,
    el("h2", {}, "All days"),
    ...weeks.map((week, i) => el("details", { className: "sheet", open: week.some((d) => d.date === data.today) }, el("summary", {}, `Week ${i + 1}: ${nice(week[0].date)} to ${nice(week.at(-1).date)}`),
      week.map((d) => el("section", { className: "plan-day" + (d.date === data.today ? " today" : "") }, el("h3", {}, nice(d.date), " ", el("span", { className: "muted" }, d.part)), tasks(d.tasks))))),
    el("details", { className: "sheet" }, el("summary", {}, "Change the date, the language or the company"), el("p", { className: "muted" }, "The new plan starts today. Topics that you finished stay finished."), setupForm(data)),
  ].filter(Boolean);
}

load(box, async () => show(await api("/plan")));

const box = document.getElementById("topic");
const jobBox = document.getElementById("job");
const topicId = box.dataset.id;
const panels = {};            // section -> {tab, panel, cards, shown ids}
let topic;

function summary() {
  const own = !topic.sources.length && topic.questions.some((q) => q.source_title === "Your upload");      // from the student's files, not from the web
  return el("section", { className: "sheet" },
    el("h2", { id: "summary" }, "Topic summary"), el("p", { className: "lines" }, topic.explanation),
    topic.formulas.length ? [el("h3", {}, "Formulas"), topic.formulas.map((f) => [el("p", { className: "formula" }, f.formula), el("p", { className: "muted" }, f.meaning)]).flat()] : null,
    el("h3", {}, "Key points"), list(topic.key_points),
    own ? null : el("h3", {}, "Sources"),
    !own && topic.sources.length < 4 ? el("p", { className: "notice" }, `Only ${topic.sources.length} reliable source(s) were found, so check important facts yourself.`) : null,
    topic.sources.map((s) => el("details", {}, el("summary", {}, s.title), el("p", {}, sourceLink(s.url, s.url)), list(s.facts))));
}

// "Generate more" for one section
function moreForm(section) {
  const level = el("select", {}, ["mixed", "easy", "medium", "hard"].map((v) => el("option", { value: v }, v)));
  const count = el("select", {}, [1, 2, 3, 5, 8].map((n) => el("option", { value: n, selected: n === 3 }, String(n))));
  const button = el("button", { type: "submit" }, "Generate more");
  const form = el("form", { className: "more" }, el("label", {}, "Difficulty", level), el("label", {}, "Questions", count), button);
  form.onsubmit = async (event) => {
    event.preventDefault();
    button.disabled = true;
    try {
      const { job_id } = await api("/generate", { topic: topic.name, difficulty: level.value, sections: [section], count: Number(count.value), more: true });
      await follow(job_id);
    } catch (error) { toast(error.message); }
    button.disabled = false;
  };
  return form;
}

function select(section) {
  for (const [name, p] of Object.entries(panels)) {
    p.tab.setAttribute("aria-selected", name === section);
    p.tab.tabIndex = name === section ? 0 : -1;
    p.panel.hidden = name !== section;
  }
}

function tabs() {
  const hidden = topic.hidden.map((h) => h.section);
  const names = Object.keys(SECTION_NAMES).filter((s) => !hidden.includes(s));
  const bar = el("div", { className: "tabs", role: "tablist", "aria-label": "Question types" });
  for (const section of names) {
    const cards = el("div");
    const tab = el("button", { type: "button", role: "tab", id: "tab-" + section, "aria-controls": "panel-" + section, onclick: () => select(section) });
    const panel = el("div", { role: "tabpanel", id: "panel-" + section, "aria-labelledby": "tab-" + section }, cards, moreForm(section));
    panels[section] = { tab, panel, cards, shown: new Set() };
    bar.append(tab);
  }
  bar.onkeydown = (event) => {                    // arrow keys move between tabs
    const move = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!move) return;
    const now = names.findIndex((n) => panels[n].tab === document.activeElement);
    const next = names[(now + move + names.length) % names.length];
    select(next);
    panels[next].tab.focus();
  };
  return [bar, ...names.map((n) => panels[n].panel)];
}

// Adds only NEW cards, so answers that are already open stay open.
function addCards() {
  for (const [section, p] of Object.entries(panels)) {
    const fresh = topic.questions.filter((q) => q.section === section && !p.shown.has(q.id));
    if (fresh.length && !p.shown.size) p.cards.replaceChildren();
    for (const q of fresh) {
      p.shown.add(q.id);
      p.cards.append(questionCard(q, p.shown.size));
    }
    if (!p.shown.size) p.cards.replaceChildren(stateBox("empty", `No ${SECTION_NAMES[section]} questions yet. Use the button below to make some.`));
    p.tab.textContent = `${SECTION_NAMES[section]} (${p.shown.size})`;
  }
}

function leftOut() {
  if (!topic.hidden.length) return null;
  return el("details", { className: "sheet" }, el("summary", {}, `${topic.hidden.length} question type(s) left out for this topic`),
    list(topic.hidden.map((h) => `${SECTION_NAMES[h.section]}: ${h.reason || "It does not suit this topic."}`)));
}

async function follow(jobId) {
  let done = 0;
  await followJob(jobId, jobBox, async (job) => {
    if (job.done > done || job.stage === "ready") {
      done = job.done;
      topic = await api("/topics/" + topicId);
      addCards();
    }
  });
}

load(box, async () => {
  topic = await api("/topics/" + topicId);
  const parts = [summary(), ...tabs(), leftOut()].filter(Boolean);
  addCards();
  const first = Object.keys(panels).find((s) => panels[s].shown.size) || Object.keys(panels)[0];
  if (first) select(first);
  return parts;
}).then(() => {
  const job = new URLSearchParams(location.search).get("job");
  if (!job || !topic) return;
  history.replaceState(null, "", location.pathname + location.search);
  follow(job).then(() => history.replaceState(null, "", location.pathname));   // finished: clean the address
});

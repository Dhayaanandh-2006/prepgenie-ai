// The practice page of a topic: one question at a time, with filters and the progress of the whole set.
const box = document.getElementById("topic"), jobBox = document.getElementById("job");
const topicId = box.dataset.id;
const cards = new Map();                                    // question id -> card, so an open answer stays open
const shown = { section: "", area: "", level: "", state: "", words: "" };
const STATES = { "": "All", new: "Not done yet", wrong: "Wrong last time", right: "Right last time", saved: "Bookmarked", past: "Types from past years" };
let topic, steps;

function summary() {
  const own = !topic.sources.length && topic.questions.some((q) => ["Your upload", "PrepGenie practice question"].includes(q.source_title));      // from files, not from the web
  return el("details", { className: "sheet", open: !topic.questions.some((q) => q.last !== null) },
    el("summary", {}, "Topic summary"), el("p", { className: "lines" }, topic.explanation),
    topic.formulas.length ? [el("h3", {}, "Formulas"), topic.formulas.map((f) => [el("p", { className: "formula" }, f.formula), el("p", { className: "muted" }, f.meaning)]).flat()] : null,
    topic.key_points.length ? [el("h3", {}, "Key points"), list(topic.key_points)] : null,
    own ? null : el("h3", {}, "Sources"),
    !own && topic.sources.length < 4 ? el("p", { className: "notice" }, `Only ${topic.sources.length} reliable source(s) were found, so check important facts yourself.`) : null,
    topic.sources.map((s) => el("details", {}, el("summary", {}, s.title), el("p", {}, sourceLink(s.url, s.url)), list(s.facts))));
}

// "120 of 208 done"
const doneText = el("strong"), rightText = el("span", { className: "muted" }), doneBar = el("progress", { "aria-label": "Questions done" });
function showDone() {
  const all = topic.questions.length, done = topic.questions.filter((q) => q.last !== null).length, right = topic.questions.filter((q) => q.last).length;
  doneText.textContent = `${done} of ${all} done`;
  rightText.textContent = done ? `${right} right, ${done - right} wrong` : "Answer a question to start.";
  doneBar.max = all || 1;
  doneBar.value = done;
}

// ---- Filters ----
const fits = (q) => (!shown.section || q.section === shown.section) && (!shown.area || q.area === shown.area) && (!shown.level || q.difficulty === shown.level)
  && (!shown.words || (q.question + " " + (q.public.code || "")).toLowerCase().includes(shown.words))
  && { "": true, new: q.last === null, wrong: q.last === 0, right: q.last === 1, saved: Boolean(q.bookmarked), past: q.past }[shown.state];

function choice(name, label, options) {                       // options: {value: text}
  const select = el("select", { onchange: () => { shown[name] = select.value; drawSteps(); } }, Object.entries(options).filter(([, text]) => text).map(([value, text]) => el("option", { value, selected: shown[name] === value }, text)));
  return el("label", {}, label, select);
}

function filters() {
  const count = (key) => topic.questions.reduce((sum, q) => ({ ...sum, [q[key]]: (sum[q[key]] || 0) + 1 }), {});
  const named = (counts, name) => Object.fromEntries(Object.entries(counts).map(([key, n]) => [key, `${name(key)} (${n})`]));
  const types = count("section"), areas = count("area");
  const words = el("input", { type: "search", value: shown.words, placeholder: "Word in the question", oninput: () => { shown.words = words.value.trim().toLowerCase(); drawSteps(); } });
  return el("div", { className: "fields filters" },
    choice("section", "Type", { "": "All types", ...named(types, (key) => SECTION_NAMES[key]) }),
    Object.keys(areas).length > 1 ? choice("area", "Subject", { "": "All subjects", ...named(areas, (key) => key) }) : null,
    choice("level", "Level", { "": "All levels", easy: "Easy", medium: "Medium", hard: "Hard" }),
    choice("state", "Show", topic.questions.some((q) => q.past) ? STATES : { ...STATES, past: undefined }), el("label", {}, "Search", words));
}

// ---- One question at a time ----
const place = el("div"), filterPlace = el("div");
const look = (q) => (q.last === null ? "" : q.last ? "right" : "wrong");

function drawSteps(keepOpen) {
  const items = topic.questions.filter(fits), open = keepOpen && steps?.item();
  if (!items.length) {
    steps = null;
    place.replaceChildren(stateBox("empty", topic.questions.length ? "No question fits these filters." : "No questions yet. Use the form below to make some.",
      topic.questions.length ? el("button", { type: "button", onclick: () => { Object.keys(shown).forEach((key) => { shown[key] = ""; }); drawFilters(); drawSteps(); } }, "Show all questions") : null));
    return;
  }
  const same = open ? items.findIndex((q) => q.id === open.id) : -1, fresh = items.findIndex((q) => q.last === null);
  const back = el("button", { type: "button", className: "quiet", onclick: () => steps.back() }, "← Back"), next = el("button", { type: "button", onclick: () => steps.next() }, "Next →");
  const where = el("span", { className: "muted" });
  steps = stepper({ items, look, start: Math.max(0, same >= 0 ? same : fresh), label: "Questions of this topic",
    draw: (q, number) => { if (!cards.has(q.id)) cards.set(q.id, questionCard(q, number)); return cards.get(q.id); },
    onShow: () => requestAnimationFrame(() => {
      back.disabled = steps.at() === 0;
      next.disabled = steps.at() === items.length - 1;
      where.textContent = `${steps.at() + 1} of ${items.length}`;
      cards.get(steps.item().id).querySelector("header strong").textContent = "Q" + (steps.at() + 1);
    }) });
  place.replaceChildren(el("details", { className: "sheet palette", open: items.length <= 60 }, el("summary", {}, `Jump to a question (${items.length})`), steps.numbers), steps.place,
    el("div", { className: "actions step-buttons" }, back, next, where));
}
const drawFilters = () => filterPlace.replaceChildren(filters());

document.addEventListener("attempt", ({ detail }) => {          // sent by card.js after an answer was saved
  const q = topic?.questions.find((x) => x.id === detail.id);
  if (!q) return;
  q.last = Number(detail.correct);
  steps?.refresh();
  showDone();
});
document.addEventListener("keydown", (event) => {               // arrow keys, but not while typing
  if (!steps || event.altKey || event.ctrlKey || event.metaKey || event.target.closest("input, textarea, select, [role=dialog], .chat")) return;
  if (event.key === "ArrowRight") steps.next();
  if (event.key === "ArrowLeft") steps.back();
});

// "Make more questions"
function moreForm() {
  const left = topic.hidden.map((h) => h.section), names = Object.keys(SECTION_NAMES).filter((s) => !left.includes(s));
  const usual = ["mcq", "quantitative", "theory", "interview", "truefalse"].filter((s) => names.includes(s));
  const amounts = (max) => [5, 10, 15, 20, 30].filter((n) => n < max).concat(max < 30 ? max : []).map((n) => el("option", { value: n }, String(n)));
  const count = el("select", {}, amounts(30));
  const section = el("select", { onchange: () => { count.replaceChildren(...amounts(section.value ? 8 : 30)); } }, el("option", { value: "" }, "Any kind"), names.map((s) => el("option", { value: s }, SECTION_NAMES[s])));
  const level = el("select", {}, ["mixed", "easy", "medium", "hard"].map((v) => el("option", { value: v }, v[0].toUpperCase() + v.slice(1))));
  const button = el("button", { type: "submit" }, "Make them");
  const form = el("form", { className: "more" }, el("label", {}, "How many more?", count), el("label", {}, "How hard?", level), el("label", {}, "Kind", section), button);
  form.onsubmit = async (event) => {
    event.preventDefault();
    button.disabled = true;
    try {
      const { job_id } = await api("/generate", { topic: topic.name, difficulty: level.value, sections: section.value ? [section.value] : usual.length ? usual : names, total: Number(count.value), more: true });
      await follow(job_id);
    } catch (error) { toast(error.message); }
    button.disabled = false;
  };
  return el("details", { className: "sheet", open: !topic.questions.length }, el("summary", {}, "Make more questions"), form,
    topic.hidden.length ? [el("p", { className: "muted" }, `${topic.hidden.length} question type(s) are left out for this topic:`), list(topic.hidden.map((h) => `${SECTION_NAMES[h.section]}: ${h.reason || "It does not suit this topic."}`))] : null);
}

async function follow(jobId) {
  let done = 0;
  await followJob(jobId, jobBox, async (job) => {
    if (job.done > done || job.stage === "ready") {
      done = job.done;
      topic = await api("/topics/" + topicId);
      drawFilters();
      drawSteps(true);
      showDone();
    }
  });
}

load(box, async () => {
  topic = await api("/topics/" + topicId);
  drawFilters();
  drawSteps();
  showDone();
  return [el("section", { className: "sheet done-strip" }, doneText, rightText, doneBar, topic.questions.length ? el("a", { href: `/mock?topic=${topicId}` }, "Take a test of this topic") : null),
    summary(), filterPlace, place, topic.company ? null : moreForm()].filter(Boolean);
}).then(() => {
  const job = new URLSearchParams(location.search).get("job");
  if (!job || !topic) return;
  history.replaceState(null, "", location.pathname + location.search);
  follow(job).then(() => history.replaceState(null, "", location.pathname));   // finished: clean the address
});

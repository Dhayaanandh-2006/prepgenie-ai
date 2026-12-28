// The Mock test page. The running test is kept in this browser, so a closed tab or a lost connection does not end it.
const start = document.getElementById("mock-start"), setup = document.getElementById("mock-setup"), area = document.getElementById("mock");
const KEPT = "mock-test-" + document.body.dataset.user;
let clock;                                       // the running timer

// Other pages link here with a length, a topic or a company, for example /mock?count=20&minutes=25 or /mock?company=tcs
const wanted = new URLSearchParams(location.search);
for (const name of ["count", "minutes"]) {
  if (Number(wanted.get(name)) > 0) setup[name].value = Math.min(Number(wanted.get(name)), Number(setup[name].max));
}

const read = () => { try { return JSON.parse(localStorage.getItem(KEPT)); } catch { return null; } };
const keep = (state) => { try { localStorage.setItem(KEPT, JSON.stringify(state)); } catch { /* storage is full or off: the test still works in this tab */ } };

api("/topics").then((topics) => {
  setup.topic.append(...topics.filter((t) => t.questions).map((t) => el("option", { value: t.id }, t.name)));
  if (topics.some((t) => String(t.id) === wanted.get("topic"))) setup.topic.value = wanted.get("topic");
}).catch((error) => toast(error.message));

async function begin(button, body) {
  button.disabled = true;
  try {
    const test = await api("/mocks", body);
    instructions(test);
  } catch (error) {
    area.replaceChildren(stateBox("error", error.message));
    area.scrollIntoView({ block: "nearest" });
  }
  button.disabled = false;
}

setup.onsubmit = (event) => {
  event.preventDefault();
  begin(setup.querySelector("button"), { topic_id: Number(setup.topic.value) || null, count: Number(setup.count.value), minutes: Number(setup.minutes.value) });
};
document.querySelectorAll("[data-exam]").forEach((button) => {
  button.onclick = () => begin(button, { company: button.dataset.exam });
  if (button.dataset.exam === wanted.get("company")) button.click();
});

// The page before the test, like in a real exam. The clock starts only after "Start now".
function instructions(test) {
  start.hidden = true;
  area.replaceChildren(el("section", { className: "sheet" }, el("h2", {}, test.title),
    table(["Part", "Questions", "Minutes"], test.parts.map((p) => [p.name, String(p.count), String(p.minutes)]), [1, 2]),
    el("ul", {}, [
      test.parts.length > 1 ? "Each part has its own time. When the time ends, the next part opens, and you cannot go back." : "When the time ends, the test is submitted.",
      "Inside a part you can answer in any order. Tap a number to jump to that question.",
      "Press “Mark for review” if you want to look at a question again.",
      "You see the solutions and your report after you submit."].map((line) => el("li", {}, line))),
    el("div", { className: "actions" },
      el("button", { type: "button", onclick: () => run({ test, answers: {}, marked: [], seen: [], seconds: {}, part: 0, endsAt: Date.now() + test.parts[0].minutes * 60000 }) }, "Start now"),
      el("button", { type: "button", className: "quiet", onclick: () => { start.hidden = false; area.replaceChildren(); } }, "Back"))));
  scrollTo(0, 0);
}

function run(state) {
  const { test } = state, part = test.parts[state.part];
  const from = test.parts.slice(0, state.part).reduce((sum, p) => sum + p.count, 0);
  const questions = test.questions.slice(from, from + part.count), last = state.part === test.parts.length - 1;
  const boxes = new Map();
  let openedAt = Date.now();
  start.hidden = true;
  document.querySelector("h1").hidden = true;          // more room for the question
  clearInterval(clock);

  const answered = (q) => (boxes.has(q.id) ? boxes.get(q.id).value() : state.answers[q.id] ?? "") !== "";
  const look = (q) => [answered(q) ? "answered" : state.seen.includes(q.id) ? "empty" : "", state.marked.includes(q.id) ? "marked" : ""].filter(Boolean).join(" ");

  function note() {                               // write down the answers and the time of the open question
    const open = steps.item();
    for (const [id, box] of boxes) state.answers[id] = box.value();
    state.seconds[open.id] = (state.seconds[open.id] || 0) + (Math.min(Date.now(), state.endsAt) - openedAt) / 1000;
    openedAt = Date.now();
    keep(state);
  }

  function draw(q, number) {
    const box = tryBox(q, `mock${test.id}-${q.id}`), given = state.answers[q.id];
    if (given) fillIn(box.node, given);
    boxes.set(q.id, box);
    box.node.addEventListener("input", () => { note(); steps.refresh(); count(); });
    return el("article", { className: "sheet marks card" }, cardHeader(q, number), questionBody(q), box.node);
  }

  const steps = stepper({ items: questions, draw, look, label: "Questions of this part", onShow: (q, before) => {
    if (before) { const now = Date.now(); state.seconds[before.id] = (state.seconds[before.id] || 0) + (now - openedAt) / 1000; openedAt = now; }
    if (!state.seen.includes(q.id)) state.seen.push(q.id);
    requestAnimationFrame(buttons);
    keep(state);
  } });

  const review = el("button", { type: "button", className: "quiet", onclick: () => {
    const id = steps.item().id;
    state.marked = state.marked.includes(id) ? state.marked.filter((x) => x !== id) : [...state.marked, id];
    keep(state); steps.refresh(); buttons(); count();
  } });
  const clear = el("button", { type: "button", className: "quiet", onclick: () => { empty(steps.card(steps.item())); note(); steps.refresh(); count(); } }, "Clear answer");
  const back = el("button", { type: "button", className: "quiet", onclick: () => steps.back() }, "← Back");
  const next = el("button", { type: "button", onclick: () => steps.next() }, "Next →");
  const finish = el("button", { type: "button", onclick: () => {
    const open = questions.filter((q) => !answered(q)).length, marked = questions.filter((q) => state.marked.includes(q.id)).length;
    const words = [open ? `${open} question(s) have no answer.` : "", marked ? `${marked} question(s) are marked for review.` : "", last ? "Submit the test?" : "End this part? You cannot come back to it."];
    if (!(open || marked || !last) || confirm(words.filter(Boolean).join(" "))) end();
  } }, last ? "Submit test" : "End this part");
  const time = el("strong", { role: "timer" }), counts = el("p", { className: "legend" });

  function buttons() {
    review.textContent = state.marked.includes(steps.item().id) ? "Remove the mark" : "Mark for review";
    back.disabled = steps.at() === 0;
    next.disabled = steps.at() === questions.length - 1;
    clear.hidden = steps.item().section === "coding";
  }
  function count() {
    const done = questions.filter(answered).length, marked = questions.filter((q) => state.marked.includes(q.id)).length;
    counts.replaceChildren(el("span", { className: "answered" }, `${done} answered`), el("span", { className: "empty" }, `${questions.length - done} not answered`), el("span", { className: "marked" }, `${marked} for review`));
  }

  function end() {
    note();
    clearInterval(clock);
    if (last) return submit(state, finish);
    state.part += 1;
    state.endsAt = Date.now() + test.parts[state.part].minutes * 60000;      // a fixed end time stays right even if the tab sleeps
    keep(state);
    toast(`Next part: ${test.parts[state.part].name}`);
    run(state);
  }

  function tick() {
    const left = Math.max(0, Math.round((state.endsAt - Date.now()) / 1000));
    time.textContent = clockText(left);
    time.className = left <= 60 ? "low" : "";
    if (left === 0) end();
  }

  area.replaceChildren(
    el("div", { className: "timer" }, el("span", {}, el("span", { className: "part-name" }, test.parts.length > 1 ? `Part ${state.part + 1} of ${test.parts.length}: ${part.name}` : test.title), " ", time), finish),
    el("div", { className: "exam" },
      el("div", {}, steps.place, el("div", { className: "actions exam-buttons" }, back, next, review, clear)),
      el("aside", { className: "sheet palette" }, el("h3", {}, "Questions"), steps.numbers, counts)));
  buttons();
  count();
  clock = setInterval(tick, 200);       // often, so that no second is skipped
  tick();
  scrollTo(0, 0);
}

function fillIn(node, given) {
  const option = node.querySelector(`input[type=radio][value="${CSS.escape(given)}"]`), text = node.querySelector("input[type=text], textarea");
  if (option) option.checked = true;
  else if (text && !node.classList.contains("editor")) text.value = given;
}
function empty(node) {
  node.querySelectorAll("input[type=radio]").forEach((input) => { input.checked = false; });
  node.querySelectorAll(".card > p > label > :is(input, textarea)").forEach((input) => { input.value = ""; });
}

async function submit(state, button) {
  button.disabled = true;
  try {
    await api(`/mocks/${state.test.id}/submit`, { answers: state.answers, times: state.seconds });
  } catch (error) {
    if (!/already submitted/.test(error.message)) {
      toast(error.message + " Your answers are safe.");
      button.disabled = false;
      button.textContent = "Submit test";
      button.onclick = () => submit(state, button);             // answers are still here: try again
      return;
    }
  }
  localStorage.removeItem(KEPT);
  for (const q of state.test.questions) for (const language of ["python", "java", "c", "cpp"]) localStorage.removeItem(`code:mock${state.test.id}-${q.id}:${language}`);
  location.href = "/report/" + state.test.id + "?new=1";
}

// A test that was not finished
const old = read();
if (old?.test && !wanted.get("company")) {
  area.replaceChildren(el("section", { className: "sheet" }, el("h2", {}, "You have an open test"),
    el("p", {}, `${old.test.title}, part ${old.part + 1} of ${old.test.parts.length}. The clock goes on while the page is closed.`),
    el("div", { className: "actions" }, el("button", { type: "button", onclick: () => run(old) }, "Go on"),
      el("button", { type: "button", className: "quiet", onclick: () => { if (confirm("Delete the open test?")) { localStorage.removeItem(KEPT); area.replaceChildren(); } } }, "Delete it"))));
}

const oldTests = document.getElementById("old-tests");
load(oldTests, async () => {
  const tests = await api("/mocks");
  if (!tests.length) return stateBox("empty", "No tests yet. After your first test you find the report here.");
  return el("ul", { className: "topics" }, tests.map((t) => el("li", {}, el("a", { href: "/report/" + t.id },
    el("span", {}, t.title), el("span", {}, `${t.score === null ? "not marked" : percent(t.score)}, ${t.count} questions, ${dayText(t.submitted_at)}`)))));
});

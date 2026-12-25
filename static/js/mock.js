const setup = document.getElementById("mock-setup");
const area = document.getElementById("mock");
let clock;                                       // the running timer

// The home page links here with a length, for example /mock?count=20&minutes=25
const wanted = new URLSearchParams(location.search);
for (const name of ["count", "minutes"]) {
  if (Number(wanted.get(name)) > 0) setup[name].value = Math.min(Number(wanted.get(name)), Number(setup[name].max));
}

const warnBeforeLeaving = (event) => event.preventDefault();

api("/topics").then((topics) => {
  setup.topic.append(...topics.filter((t) => t.questions).map((t) => el("option", { value: t.id }, t.name)));
  if (topics.some((t) => String(t.id) === wanted.get("topic"))) setup.topic.value = wanted.get("topic");
}).catch((error) => toast(error.message));

setup.onsubmit = async (event) => {
  event.preventDefault();
  const button = setup.querySelector("button");
  button.disabled = true;
  try {
    startTest(await api("/mocks", { topic_id: Number(setup.topic.value) || null, count: Number(setup.count.value), minutes: Number(setup.minutes.value) }));
  } catch (error) {
    area.replaceChildren(stateBox("error", error.message, el("a", { href: "/", className: "button" }, "Search for a topic")));
  }
  button.disabled = false;
};

function startTest(test) {
  setup.hidden = true;
  const boxes = test.questions.map((q) => ({ q, attempt: tryBox(q) }));
  const time = el("strong", { role: "timer" });
  const submit = el("button", { type: "button" }, "Submit test");
  const endsAt = Date.now() + test.minutes * 60000;   // a fixed end time stays right even if the tab sleeps

  async function send() {
    clearInterval(clock);
    submit.disabled = true;
    const answers = Object.fromEntries(boxes.map(({ q, attempt }) => [q.id, attempt.value()]));
    try {
      const { results } = await api(`/mocks/${test.id}/submit`, { answers });
      removeEventListener("beforeunload", warnBeforeLeaving);
      showResults(results);
    } catch (error) {
      toast(error.message);
      submit.disabled = false;                        // answers are still on the page: try again
    }
  }

  function tick() {
    const left = Math.max(0, Math.round((endsAt - Date.now()) / 1000));
    time.textContent = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`;
    time.className = left <= 60 ? "low" : "";
    if (left === 0) send();
  }

  submit.onclick = () => {
    const empty = boxes.filter(({ attempt }) => attempt.value() === "").length;
    if (!empty || confirm(`${empty} question(s) have no answer. Submit anyway?`)) send();
  };
  area.replaceChildren(
    el("div", { className: "timer" }, el("span", {}, "Time left ", time), submit),
    ...boxes.map(({ q, attempt }, i) => el("article", { className: "sheet marks card" }, cardHeader(q, i + 1), questionBody(q), attempt.node)));
  addEventListener("beforeunload", warnBeforeLeaving);
  clock = setInterval(tick, 1000);
  tick();
  scrollTo(0, 0);
}

function showResults(results) {
  const right = results.filter((r) => r.was_correct).length;
  const wrong = results.filter((r) => r.was_correct === false).length;
  const written = results.filter((r) => r.given && r.was_correct === null).length;
  const skipped = results.filter((r) => !r.given).length;
  area.replaceChildren(
    el("section", { className: "sheet" }, el("p", { className: "big" }, `${right} of ${results.length - written} right`),
      el("p", {}, `${wrong} wrong, ${skipped} skipped` + (written ? `. ${written} written answer(s): compare yours with the solution and mark it yourself.` : ".")),
      el("button", { type: "button", onclick: () => location.reload() }, "Take another test")),
    ...results.map((q, i) => {
      const chosen = q.public.options ? q.public.options[q.given] : q.given;
      return el("article", { className: "sheet marks card" }, cardHeader(q, i + 1), questionBody(q),
        q.public.options ? list(q.public.options) : null,
        el("p", { className: "lines" }, el("strong", {}, "You answered: "), chosen || "nothing"), verdict(q.was_correct),
        el("div", { className: "answer" }, solvedAnswer(q), q.given && q.was_correct === null ? markButtons(q, null, "mock") : null));
    }));
  scrollTo(0, 0);
  const graded = right + wrong;
  if (graded && right / graded >= 0.7) window.party?.();      // fireworks for 70% or more
}

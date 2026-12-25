// The Compiler page: a timed test, and coding questions with test cases.
const place = document.getElementById("compiler");
const LEVELS = ["easy", "medium", "hard"];
let challenges = [], everything = [], ticking, round = null;                              // round: {ids, at, endsAt, results}

const show = (...nodes) => { clearInterval(ticking); place.replaceChildren(...nodes.flat(Infinity).filter(Boolean)); };
const stay = (event) => event.preventDefault();

function clock(seconds, atEnd) {                                         // a fixed end time stays right even if the tab sleeps
  const ends = Date.now() + seconds * 1000, node = el("strong", { role: "timer" });
  const tick = () => {
    const left = Math.max(0, Math.ceil((ends - Date.now()) / 1000));
    node.textContent = minutesText(left);
    node.className = left <= 60 ? "low" : "";
    if (!left) { clearInterval(ticking); atEnd(); }
  };
  clearInterval(ticking);
  ticking = setInterval(tick, 500);
  tick();
  return node;
}

function remember(id, seconds) {
  const before = solved[id];
  solved[id] = seconds && (!before || seconds < before) ? seconds : before ?? 0;
  localStorage.setItem("solved", JSON.stringify(solved));
}

// The page has two sections: a test with the clock, and one question with the editor.
const listPage = place.dataset.list ? "/code?list=" + place.dataset.list : "/code";      // one short list, or all questions
let practise;                                                            // puts a question into the second section
function startPage(id) {
  const kinds = [["easy", "1 easy"], ["medium", "1 medium"], ["hard", "1 hard"], ["", "All 3"]];
  let kind = "";
  const choice = el("div", { className: "segments levels" }, kinds.map(([value, label]) => el("label", { className: "bubble" },
    el("input", { type: "radio", name: "kind", checked: !value, onchange: () => { kind = value; } }), el("span", {}, label))));
  const work = el("div");
  const all = el("div", { id: "all-questions", hidden: true, onclick: (event) => { if (event.target.closest("a")) showAll(false); } });
  const step = (by) => () => { const at = challenges.findIndex((c) => c.id === open); location.hash = challenges[(at + by + challenges.length) % challenges.length].id; };
  const showAll = (on) => {
    all.hidden = !on;
    work.hidden = on;
    pickButton.setAttribute("aria-expanded", on);
    if (on) { all.replaceChildren(problemList(challenges, open, listPage)); all.querySelector("input").focus(); }
  };
  const pickButton = el("button", { type: "button", id: "pick", "aria-expanded": "false", "aria-controls": "all-questions", onclick: () => showAll(all.hidden) }, "☰ Problem list");
  let open = id;
  practise = async (wanted) => {
    const c = await api("/challenges/" + wanted);
    open = wanted;
    showAll(false);
    work.replaceChildren(practice(c));
  };
  show(el("section", { className: "sheet round-card" }, el("div", {}, el("h2", {}, "Timed test"),
      el("p", {}, "Solve against the clock. You see how many test cases pass. You cannot go back to a question, and the helper is off. All 3 questions together take 60 minutes."), choice),
      el("button", { type: "button", onclick: () => startRound(kind ? [pick(kind)] : LEVELS.map(pick)) }, "Start the test")),
    el("section", { className: "sheet" }, el("h2", {}, "Write the code"),
      el("div", { className: "picker" }, pickButton,
        el("button", { type: "button", className: "quiet", onclick: step(-1) }, "← Previous"), el("button", { type: "button", className: "quiet", onclick: step(1) }, "Next →"),
        place.dataset.list ? el("a", { href: "/code" }, `Show all ${everything.length} questions`) : null), all, work));
  return practise(id);
}

function statement(c) {
  const listed = challenges.find((x) => x.id === c.id);                  // the timed test can also use a question that is not on this list
  const part = (name, text) => [el("h3", {}, name), el("p", { className: "lines" }, text)];
  return el("section", { className: "task" }, el("h2", {}, listed ? `${listed.number}. ${c.title}` : c.title), el("p", { className: "muted" }, el("span", { className: "level-pill level " + c.level }, c.level[0].toUpperCase() + c.level.slice(1)), ` about ${c.minutes} minutes`), el("p", { className: "lines" }, c.story),
    part("Input", c.input), part("Output", c.output), part("Limits", c.limits),
    c.samples.map((s, i) => [el("h3", {}, `Example ${i + 1}`), el("div", { className: "compare" }, el("div", {}, el("p", { className: "run-label" }, "Input"), el("pre", {}, s.input)), el("div", {}, el("p", { className: "run-label" }, "Output"), el("pre", {}, s.output)))]));
}

function practice(c) {
  const editor = codeEditor({ save: "c-" + c.id, challenge: { id: c.id, sample: c.samples[0].input, done: (reply) => { if (reply.ok) remember(c.id, 0); } } });
  const extra = el("div");
  const solution = el("details", { ontoggle: async () => {
    if (!solution.open || extra.childElementCount) return;
    try { const s = await api(`/challenges/${c.id}/solution`); extra.replaceChildren(el("h3", {}, "C"), el("pre", {}, s.c), el("h3", {}, "Python"), el("pre", {}, s.python)); }
    catch (error) { toast(error.message); }
  } }, el("summary", {}, "Show a solution"), extra);
  const help = (label, ask) => el("button", { type: "button", className: "quiet", onclick: () => openHelper({ challenge: c.id, editor: editor.context, title: c.title, ask }) }, label);
  return el("div", { className: "work" }, statement(c), el("div", {}, editor.node,
    el("div", { className: "actions" }, help("Give me a hint", ["Give me a hint.", "hint"]), help("Explain the question", ["Explain this question step by step.", "steps"]),
      el("button", { type: "button", className: "quiet", onclick: () => startRound([c.id]) }, `Try it with the clock (${c.minutes} min)`)), solution));
}

// The test: one question with its own time, or an easy, a medium and a hard one in 60 minutes. No way back, no help.
function pick(level) {
  const all = everything.filter((c) => c.level === level), fresh = all.filter((c) => !(c.id in solved)), from = fresh.length ? fresh : all;
  return from[Math.floor(Math.random() * from.length)].id;
}
function startRound(ids) {
  const minutes = ids.length > 1 ? 60 : everything.find((c) => c.id === ids[0]).minutes;
  round = { ids, at: 0, results: [], began: Date.now(), endsAt: Date.now() + minutes * 60 * 1000 };
  document.body.classList.add("in-round");
  addEventListener("beforeunload", stay);
  roundPage().catch((error) => { leaveRound(); failed(error); });
}
async function roundPage() {
  if (round.at === round.ids.length) return endRound("You finished the test.");
  const c = await api("/challenges/" + round.ids[round.at]), alone = round.ids.length === 1;
  const result = round.results[round.at] = { id: c.id, title: c.title, passed: 0, total: c.samples.length + c.hidden_count };
  const editor = codeEditor({ challenge: { id: c.id, sample: c.samples[0].input, done: (reply, right) => {
    if (!round) return;                                                  // the time ended while the tests were running
    result.passed = Math.max(result.passed, right);
    if (!reply.ok || result.seconds) return;
    result.seconds = Math.max(1, Math.round((Date.now() - round.began) / 1000));
    remember(c.id, alone ? result.seconds : 0);
  } } });
  const last = round.at === round.ids.length - 1;
  const next = el("button", { type: "button", onclick: () => {
    if (!confirm(`${result.passed} of ${result.total} tests passed so far. ${last ? "Finish the test?" : "Go on? You cannot come back to this question."}`)) return;
    round.at++;
    roundPage().catch((error) => { round.at--; toast(error.message); });
  } }, last ? "Finish" : "Next question");
  show(el("div", { className: "work sheet" }, statement(c), editor.node));
  place.prepend(el("div", { className: "timer" }, el("span", {}, `Question ${round.at + 1} of ${round.ids.length} · time left `, clock((round.endsAt - Date.now()) / 1000, () => endRound("Time is up."))), next));
  scrollTo(0, 0);
}
function endRound(words) {
  const { results } = round;
  leaveRound();
  const right = results.reduce((sum, r) => sum + r.passed, 0), total = results.reduce((sum, r) => sum + r.total, 0), one = results.length === 1 && results[0];
  show(el("section", { className: "sheet" }, el("h2", {}, words), el("p", { className: "big" }, `${right} of ${total} tests passed`),
    one && one.seconds ? el("p", {}, `Solved in ${minutesText(one.seconds)}. Best time: ${minutesText(solved[one.id])}`) : null,
    table(["Question", "Passed tests"], results.map((r) => [r.title, `${r.passed} of ${r.total}`]), [1]), el("p", { className: "muted" }, "Only tests that you checked before the end count."),
    el("button", { type: "button", onclick: () => startPage(results[0].id).catch(failed) }, "Back to the questions")));
}
function leaveRound() { round = null; document.body.classList.remove("in-round"); removeEventListener("beforeunload", stay); }

async function route() {
  if (round) { if (!confirm("Leave the test? Your result is lost.")) return history.replaceState(null, "", "#"); leaveRound(); }
  clearInterval(ticking);
  const asked = location.hash.slice(1), known = challenges.some((c) => c.id === asked);
  const id = known ? asked : (challenges.find((c) => !(c.id in solved)) || challenges[0]).id;
  await (document.getElementById("pick") ? practise(id) : startPage(id));
}
const failed = (error) => show(stateBox("error", error.message, el("button", { type: "button", onclick: () => location.reload() }, "Try again")));
addEventListener("hashchange", () => route().catch(failed));
api("/challenges").then((all) => { everything = all; challenges = place.dataset.list ? onlyThese(all, place.dataset.ids.split(" ")) : all; return route(); }).catch(failed);

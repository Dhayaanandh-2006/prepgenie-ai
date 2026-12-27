// The mock interview: start it, answer the questions one by one, read the feedback.
const box = document.getElementById("interview"), smart = Boolean(box.dataset.smart);
let run, place = 0;

// "type" is the page /interview. "hr" and "coach" are the two parts of /ai-interview.
for (const button of box.querySelectorAll("[data-mode]")) button.onclick = async () => {
  const { mode, kind } = button.dataset, trainer = mode === "coach", tips = document.getElementById("with-coach")?.checked;
  button.disabled = true;
  try {
    const data = await api("/interviews", { kind: kind || document.getElementById(mode + "-kind").value, training: trainer });
    if (mode === "type") return openRun(data);
    run = data;
    history.replaceState(null, "", location.pathname + "?id=" + run.id);
    talkRoom({ trainer, coached: trainer || tips, onEnd: finish });
    scrollTo(0, 0);
  } catch (error) { toast(error.message); button.disabled = false; }
};

function openRun(data) {
  run = data;
  history.replaceState(null, "", location.pathname + "?id=" + run.id);
  const next = run.questions.findIndex((q) => !q.feedback);
  place = next < 0 ? run.questions.length : next;
  draw();
}

function feedbackBox(q) {
  const f = q.feedback, part = (title, lines) => lines.length ? [el("h4", {}, title), list(lines)] : [];
  return el("div", { className: "answer" },
    el("p", { className: "verdict " + (f.score >= 6 ? "good" : "bad") }, `${f.score} of 10 points`),
    part("What is good", f.good), part("What to change", f.better),
    q.guide ? [el("h4", {}, "A good answer"), el("p", { className: "lines" }, q.guide)] : null,
    f.next ? [el("h4", {}, q.more ? "Then the interviewer asked" : "The interviewer may ask next"), el("p", {}, f.next)] : null,
    el("p", { className: "muted" }, f.by === "ai" ? "Checked by the AI. It can make mistakes." : "Checked by simple rules: length, important words and an example. They cannot see if a fact is wrong, so compare with the good answer."));
}

function draw() {
  const total = run.questions.length;
  if (place >= total) return finish();
  const q = run.questions[place], count = el("span", { className: "muted" }), status = el("p", { role: "status" });
  const text = el("textarea", { rows: 9, maxLength: 4000, value: q.answer || localStorage.getItem(key()) || "", "aria-label": "Your answer", placeholder: "Type what you would say…" });
  const send = el("button", { type: "submit" }, q.feedback ? "Check the new answer" : "Check my answer");
  const showCount = () => { const n = text.value.trim() ? text.value.trim().split(/\s+/).length : 0; count.textContent = `${n} words (80 to 150 are good)`; };
  text.oninput = () => { showCount(); localStorage.setItem(key(), text.value); };
  showCount();
  const form = el("form", { onsubmit: async (event) => {
    event.preventDefault();
    if (!text.value.trim()) return toast("Type your answer first.");
    send.disabled = text.readOnly = true;
    status.textContent = "Reading your answer…";
    const draft = key();
    try {
      run = await api(`/interviews/${run.id}/answer`, { place, answer: text.value });
      localStorage.removeItem(draft);
      draw();
      box.querySelector(".answer").scrollIntoView({ block: "nearest" });
    } catch (error) { status.textContent = error.message; send.disabled = text.readOnly = false; }
  } }, text, el("div", { className: "actions" }, send, count), status);
  box.replaceChildren(
    el("p", { className: "muted" }, `${run.title}: question ${place + 1} of ${total}`),
    el("section", { className: "sheet interview-card" }, el("p", { className: "question" }, q.question), form, q.feedback ? feedbackBox(q) : null),
    el("div", { className: "actions" },
      place ? el("button", { type: "button", className: "quiet", onclick: () => { place--; draw(); } }, "← Back") : null,
      el("button", { type: "button", className: q.feedback ? "" : "quiet", onclick: () => { place++; draw(); scrollTo(0, 0); } }, place + 1 === total ? "Finish" : q.feedback ? "Next question →" : "Skip →")),
    smart ? el("p", { className: "muted" }, "Your answers are sent to an AI service on the internet to be checked. Do not type phone numbers or other private details.") : "");
}
const key = () => `interview-${document.body.dataset.user}-${run.id}-${place}`;

function finish() {
  const done = run.questions.filter((q) => q.feedback);
  box.replaceChildren(
    el("section", { className: "sheet" }, el("h2", {}, run.title), el("p", { className: "final" }, run.score === null ? "You answered no question." : `${run.score} of 10 points on average, ${done.length} of ${run.questions.length} questions answered`),
      el("p", { className: "muted" }, "Say your weakest answer aloud again tomorrow.")),
    coachReport() || "",
    ...run.questions.map((q, i) => el("details", { className: "sheet" }, el("summary", {}, `${q.question} ${q.feedback ? `(${q.feedback.score} of 10)` : "(skipped)"}`),
      q.feedback ? [el("p", { className: "lines" }, q.answer), feedbackBox(q), q.more ? [el("h3", {}, q.more.question), el("p", { className: "lines" }, q.more.answer), feedbackBox(q.more)] : null] : null,
      el("div", { className: "actions" }, el("button", { type: "button", className: "quiet", onclick: () => { place = i; draw(); scrollTo(0, 0); } }, q.feedback ? "Answer again" : "Answer it now")))),
    el("div", { className: "actions" }, done.length ? el("button", { type: "button", onclick: ({ target }) => downloadPdf(target, run.title + " result", box) }, "Download PDF") : null,
      el("a", { className: "button quiet", href: location.pathname }, "Back to all interviews")));
}

const wanted = new URLSearchParams(location.search).get("id"), company = new URLSearchParams(location.search).get("company");
if (/^\d+$/.test(wanted || "")) load(box, async () => { openRun(await api("/interviews/" + wanted)); return [...box.childNodes]; });
else load(document.getElementById("old"), async () => {
  const old = await api("/interviews");
  if (!old.length) return stateBox("empty", "No interviews yet. Start one above.");
  return el("ul", { className: "topics" }, old.map((r) => el("li", {}, el("a", { href: location.pathname + "?id=" + r.id }, el("span", {}, `${r.title}, ${dayText(r.created_at)}`), el("span", {}, `${r.score} of 10`)))));
});
if (company) box.querySelector(`[data-kind="${CSS.escape(company)}"]`)?.focus();

// One question card. Used on the topic, progress and mock test pages.

// The part where the student tries first. value() gives the answer, "" if nothing was entered.
let groupNumber = 0;
function tryBox(q, save) {
  if (q.section === "coding") return codeEditor({ python: q.starter, question: q.public.examples.length ? q.id : null, save });
  if (q.public.options) {
    const letters = q.section === "truefalse" ? ["", ""] : [...LETTERS].map((letter) => letter + ") ");
    const group = "options-" + ++groupNumber;      // unique, because one question can be on a page twice
    const node = el("div", { className: "options", role: "radiogroup", "aria-label": "Options" }, q.public.options.map((option, i) =>
      el("label", { className: "bubble" }, el("input", { type: "radio", name: group, value: i }), el("span", {}, letters[i] + option))));
    return { node, value: () => node.querySelector("input:checked")?.value ?? "" };
  }
  const labels = { quantitative: "Your answer" + (q.public.unit ? ` in ${q.public.unit}` : ""), blanks: "Missing word", output: "What is printed?" };
  const input = q.section === "quantitative" || q.section === "blanks"
    ? el("input", { type: "text", autocomplete: "off" }) : el("textarea", { spellcheck: false });
  return { node: el("p", {}, el("label", {}, (labels[q.section] || "Your answer (optional)"), el("br"), input)), value: () => input.value.trim() };
}

function cardHeader(q, number) {
  return el("header", {}, el("strong", {}, `Q${number}`), el("span", {}, SECTION_NAMES[q.section]),
    el("span", {}, q.difficulty), q.past ? el("span", { className: "tag good" }, "Type from past years") : null, q.reported ? el("span", { className: "tag" }, "You reported this answer") : null);
}

// Saves an answer. The practice page and the daily page listen for "attempt".
async function saveAttempt(q, correct, mode = "practice") {
  await api(`/questions/${q.id}/attempt`, { correct, mode });
  document.dispatchEvent(new CustomEvent("attempt", { detail: { id: q.id, correct } }));
}

// "I got it right / wrong", for answers that the student compares with the solution.
// marked: true or false if the server already marked the answer. Then it is saved at once, and can be changed.
function markButtons(q, marked, mode = "practice") {
  const box = el("div", { className: "actions" });
  const button = (label, correct, className = "") => el("button", { type: "button", className, onclick: () => save(correct) }, label);
  async function save(correct) {
    box.querySelectorAll("button").forEach((b) => { b.disabled = true; });     // stops double clicks
    try {
      await saveAttempt(q, correct, mode);
      box.replaceChildren(el("p", { role: "status" }, correct ? "Saved as right." : "Saved as wrong. It is now in your retry list."),
        marked === null ? "" : button(correct ? "I was wrong" : "I was right", !correct, "quiet"));
    } catch (error) {
      toast(error.message);
      box.replaceChildren(button("I got it right", true), button("I got it wrong", false));
    }
  }
  if (marked === null) box.append(button("I got it right", true), button("I got it wrong", false));
  else save(marked);
  return box;
}

function verdict(correct) {
  if (correct === null) return null;
  return el("p", { className: "verdict " + (correct ? "good" : "bad") }, correct ? "✓ Your answer is right" : "✗ Your answer is wrong");
}

function colourOptions(node, q) {
  if (!q.public.options) return;
  const right = q.section === "truefalse" ? (q.answer.correct ? 0 : 1) : q.answer.correct_index;
  node.querySelectorAll("label").forEach((label, i) => {
    const input = label.querySelector("input");
    input.disabled = true;
    if (i === right) label.classList.add("is-right");
    else if (input.checked) label.classList.add("is-wrong");
  });
}

function bookmarkButton(q) {
  const button = el("button", { type: "button", className: "quiet" });
  const show = () => { button.textContent = q.bookmarked ? "★ Bookmarked" : "☆ Bookmark"; button.setAttribute("aria-pressed", Boolean(q.bookmarked)); };
  button.onclick = async () => {
    try {
      q.bookmarked = (await api(`/questions/${q.id}/bookmark`, { saved: !q.bookmarked })).saved;
      show();
    } catch (error) { toast(error.message); }
  };
  show();
  return button;
}

function reportButton(q) {
  const text = el("textarea", { required: true, maxLength: 500 });
  const form = el("form", { hidden: true }, el("label", {}, "What is wrong with the answer?", text), el("button", { type: "submit" }, "Send report"));
  const button = el("button", { type: "button", className: "quiet", onclick: () => { form.hidden = !form.hidden; if (!form.hidden) text.focus(); } }, "Report wrong answer");
  form.onsubmit = async (event) => {
    event.preventDefault();
    try {
      await api(`/questions/${q.id}/report`, { reason: text.value });
      form.replaceWith(el("p", { role: "status" }, "Reported. This question will not appear in mock tests."));
      button.remove();
    } catch (error) { toast(error.message); }
  };
  return [button, form];
}

// The normal practice card
function questionCard(q, number) {
  const attempt = tryBox(q, "q" + q.id);
  const answerBox = el("div");
  const [report, reportForm] = reportButton(q);
  const viewButton = el("button", { type: "button" }, "View Answer");
  const explain = el("button", { type: "button", className: "quiet" }, "Explain");
  explain.onclick = () => openHelper({ question: q.id, title: `Q${number}: ${q.question}`, editor: attempt.context, ask: ["Explain this question step by step.", "steps"] });
  viewButton.onclick = async () => {
    viewButton.disabled = true;
    try {
      const solved = await api(`/questions/${q.id}/answer`, { given: attempt.value() });
      colourOptions(attempt.node, solved);
      if (solved.was_correct) { const at = (attempt.node.querySelector("input:checked") || viewButton).getBoundingClientRect(); Dots.pop(at.left + at.width / 2, at.top + at.height / 2); }
      answerBox.replaceChildren(el("div", { className: "answer" }, verdict(solved.was_correct), solvedAnswer(solved), markButtons(q, solved.was_correct)));
      viewButton.remove();
    } catch (error) {
      toast(error.message);
      viewButton.disabled = false;
    }
  };
  return el("article", { className: "sheet marks card" }, cardHeader(q, number), questionBody(q), attempt.node,
    el("div", { className: "actions" }, viewButton, typeof openHelper === "function" ? explain : null, bookmarkButton(q), report), reportForm, answerBox);
}

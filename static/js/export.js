const paper = document.getElementById("paper");
const pick = document.getElementById("pick");
const withAnswers = document.getElementById("with-answers");
let questions = [];

function draw() {
  const wanted = [...pick.querySelectorAll("input:checked")].map((input) => input.value);
  const parts = wanted.map((section) => [
    el("h2", {}, SECTION_NAMES[section]),
    ...questions.filter((q) => q.section === section).map((q, i) => el("article", { className: "printed" },
      el("h3", {}, `Question ${i + 1} (${q.difficulty})`), questionBody(q),
      q.public.options ? el("p", { className: "lines" }, q.public.options.map((o, n) => (q.section === "truefalse" ? "" : LETTERS[n] + ") ") + o).join("\n")) : null,
      withAnswers.checked ? el("div", { className: "answer" }, el("h4", {}, "Answer"), solvedAnswer(q)) : null)),
  ]).flat();
  paper.replaceChildren(...(parts.length ? parts : [stateBox("empty", "Choose at least one section that has questions.")]));
  paper.querySelectorAll("details").forEach((d) => { d.open = true; });    // so that you see what is in the PDF
}

document.getElementById("options").onchange = draw;
document.getElementById("options").onsubmit = (event) => { event.preventDefault(); downloadPdf(event.submitter, paper.dataset.name, paper); };

load(paper, async () => {
  questions = (await api(`/topics/${paper.dataset.id}?answers=1`)).questions;
  const used = Object.keys(SECTION_NAMES).filter((s) => questions.some((q) => q.section === s));
  pick.replaceChildren(...used.map((s) => el("label", { className: "bubble" }, el("input", { type: "checkbox", value: s, checked: true }), el("span", {}, SECTION_NAMES[s]))));
  draw();
  return [...paper.childNodes];
});

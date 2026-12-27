// Draws the full solved answer. Each section has its own layout.

const heading = (text) => el("h3", {}, text);
const para = (text) => el("p", { className: "lines" }, text);
const codeBlock = (text) => el("pre", {}, el("code", {}, text));
const NOT_VERIFIED = "Not verified: the AI worked this out, but the code was never run.";
const checkedTag = (a) => a.verified ? el("p", { className: "tag good" }, "This code was really run") : el("p", { className: "tag" }, NOT_VERIFIED);

const ANSWER_LAYOUTS = {
  mcq: (a, q) => [
    el("p", { className: "final" }, `${LETTERS[a.correct_index]}) ${q.public.options[a.correct_index]}`),
    heading("Why this is right"), para(a.option_reasons[a.correct_index]),
    heading("Why the others are wrong"),
    list(q.public.options.map((option, i) => `${LETTERS[i]}) ${option}: ${a.option_reasons[i]}`).filter((_, i) => i !== a.correct_index)),
  ],
  quantitative: (a) => [
    heading("Formula"), el("p", { className: "formula" }, a.formula),
    table(["Symbol", "Meaning"], a.symbols.map((s) => [s.symbol, s.meaning])),
    heading("Steps"), list(a.steps, "ol"),
    el("p", { className: "final" }, `Final answer: ${a.final_value} ${a.unit}`),
    el("p", { className: "muted" }, `Recalculated by our own calculator: ${a.expression}`),
  ],
  theory: (a) => [para(a.answer)],
  long: (a) => [a.parts.flatMap((p) => [heading(p.heading), para(p.text)]), heading("Example"), para(a.example)],
  interview: (a) => [
    para(a.answer), heading("Likely follow-up questions"),
    a.follow_ups.map((f) => el("details", {}, el("summary", {}, f.question), para(f.answer))),
  ],
  output: (a) => [
    heading("Output"), codeBlock(a.answer), checkedTag(a),
    heading("Explanation"), para(a.explanation), a.trace.length ? [heading("Trace table"),
      table(["Line", "Values after it", "What happens"], a.trace.map((t) => [codeBlock(t.line), codeBlock(t.values), t.note]))] : null,
  ],
  coding: (a) => [
    heading(`Solution (${a.language})`), codeBlock(a.solution), checkedTag(a),
    heading("How it works"), para(a.explanation),
    heading("Time complexity"), para(a.time_complexity), heading("Space complexity"), para(a.space_complexity),
    heading("Hints"), list(a.hints, "ol"),
  ],
  blanks: (a) => [el("p", { className: "final" }, a.answer), para(a.explanation)],
  truefalse: (a) => [el("p", { className: "final" }, a.correct ? "True" : "False"), heading("Reason"), para(a.explanation)],
  assertion: (a, q) => [
    el("p", { className: "final" }, `${LETTERS[a.correct_index]}) ${q.public.options[a.correct_index]}`),
    heading("Reason"), para(a.explanation),
  ],
};

function solvedAnswer(q) {
  return [
    ...ANSWER_LAYOUTS[q.section](q.answer, q).flat(),
    el("p", { className: "muted" }, "Source: ", !q.source_url ? q.source_title : sourceLink(q.source_title, q.source_url)),
  ];
}

// The question itself, without the options.
function questionBody(q) {
  const p = q.public;
  return [
    el("p", { className: "question lines" }, q.question),
    p.code ? codeBlock(p.code) : null,
    p.assertion ? el("p", {}, el("strong", {}, "Assertion: "), p.assertion) : null,
    p.reason ? el("p", {}, el("strong", {}, "Reason: "), p.reason) : null,
    p.examples ? table(["Input", "Output"], p.examples.map((x) => [codeBlock(x.input), codeBlock(x.output)])) : null,
  ];
}

// The mock interview: start it, answer the questions one by one, read the feedback.
const box = document.getElementById("interview"), smart = Boolean(box.dataset.smart);
let run, place = 0;

const setup = document.getElementById("setup-talk")?.elements;        // only on /ai-interview
// "type" is the page /interview. "hr" and "coach" are the two parts of /ai-interview.
for (const button of box.querySelectorAll("[data-mode]")) button.onclick = async () => {
  const { mode, kind } = button.dataset, trainer = mode === "coach", wish = setup ? { kind: setup.kind.value, level: setup.level.value, subject: setup.subject.value, count: Number(setup.count.value), resume: setup.kind.value === "resume" ? setup.resume.value : undefined } : { kind };
  button.disabled = true;
  try {
    const data = await api("/interviews", { ...wish, training: trainer });
    if (mode === "type") return openRun(data);
    run = data;
    history.replaceState(null, "", location.pathname + "?id=" + run.id);
    if (!ownVoice.live) await askOwnVoice();
    talkRoom({ trainer, level: wish.level, coached: trainer || setup.tips.checked, handsFree: setup.free.checked, onEnd: finish });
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
    f.improved ? [el("h4", {}, "Say it like this"), el("p", { className: "better-answer" }, f.improved),
      el("p", { className: "muted" }, "Made from your own words. Fill in the [gaps] with your own facts, and say only what is true."),
      typeof makeMouth === "function" ? el("button", { type: "button", className: "quiet", onclick: async ({ target }) => { target.disabled = true; const mouth = makeMouth("hr", () => {}); await mouth.speak(f.improved.replace(/[[\]]/g, ""), () => true); mouth.close(); target.disabled = false; } }, "Hear it") : null] : null,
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
    skillBars() || "",
    coachReport() || "",
    ...run.questions.map((q, i) => el("details", { className: "sheet" }, el("summary", {}, `${q.question} ${q.feedback ? `(${q.feedback.score} of 10)` : "(skipped)"}`),
      q.feedback ? [el("p", { className: "lines" }, q.answer), feedbackBox(q), q.more ? [el("h3", {}, q.more.question), el("p", { className: "lines" }, q.more.answer), feedbackBox(q.more)] : null] : null,
      el("div", { className: "actions" }, el("button", { type: "button", className: "quiet", onclick: () => { place = i; draw(); scrollTo(0, 0); } }, q.feedback ? "Answer again" : "Answer it now")))),
    el("div", { className: "actions" }, done.length ? el("button", { type: "button", onclick: ({ target }) => downloadPdf(target, run.title + " result", box) }, "Download PDF") : null,
      done.some((q) => q.feedback.score < 7) ? el("a", { className: "button", href: "/ai-interview?kind=weak" }, "Practice my weak answers") : null,
      el("a", { className: "button quiet", href: location.pathname }, "Back to all interviews")));
}

// How ready you are, and the four skills behind the points
const SKILL_NAMES = { content: ["Content", "Is it right and complete?"], order: ["Order", "Is it easy to follow?"], proof: ["Proof", "Is there a real example or number?"], language: ["Language", "Is it clear and confident?"] };
function skillBars() {
  const answers = run.questions.flatMap((q) => [q.feedback, q.more?.feedback]).filter((f) => f?.parts);
  if (!answers.length) return null;
  const rows = Object.entries(SKILL_NAMES).map(([key, names]) => [names, Math.round(answers.reduce((sum, f) => sum + f.parts[key], 0) / answers.length * 10) / 10]), lowest = rows.reduce((a, b) => (b[1] < a[1] ? b : a));
  const complete = run.questions.filter((q) => q.feedback).length * 2 >= run.questions.length;
  return el("section", { className: "sheet skills" }, el("h2", {}, !complete ? "Your skills" : run.score >= 7.5 ? "You are ready for an interview like this" : run.score >= 5.5 ? "Almost ready" : "Not ready yet, so keep training"),
    rows.map(([[name, words], value]) => el("div", { className: "skill" }, el("div", {}, el("strong", {}, name), el("span", { className: "muted" }, words)), el("meter", { min: 0, max: 10, value, "aria-label": name }), el("strong", {}, String(value)))),
    el("p", {}, `Work on this first: ${lowest[0][0].toLowerCase()}. ${lowest[0][1]}`));
}

const wanted = new URLSearchParams(location.search).get("id"), company = new URLSearchParams(location.search).get("company");
if (/^\d+$/.test(wanted || "")) load(box, async () => { openRun(await api("/interviews/" + wanted)); return [...box.childNodes]; });
else load(document.getElementById("old"), async () => {
  const old = await api("/interviews");
  if (!old.length) return stateBox("empty", "No interviews yet. Start one above.");
  return [setup ? voiceCharts(old) : null, el("ul", { className: "topics" }, old.map((r) => el("li", {}, el("a", { href: location.pathname + "?id=" + r.id }, el("span", {}, `${r.title}, ${dayText(r.created_at)}`), el("span", {}, [`${r.score} of 10`, r.speed && `${r.speed} words a minute`, r.speed && `${r.fillers} filler words a minute`].filter(Boolean).join(", "))))))].filter(Boolean);
});
if (company) box.querySelector(`[data-kind="${CSS.escape(company)}"]`)?.focus();

// The settings of the spoken interview. The browser remembers them, also the resume, which is never saved on the server.
if (setup && document.getElementById("setup-talk")) {       // an opened result has no settings
  const form = document.getElementById("setup-talk"), mine = "resume-" + document.body.dataset.user, voiceList = setup.voice, trial = document.getElementById("hear-voice");
  const saved = JSON.parse(localStorage.getItem("ai-interview") || "{}");
  for (const name of ["level", "count", "subject"]) if (saved[name]) setup[name].value = saved[name];
  if (saved.kind && !company && [...setup.kind.options].some((o) => o.value === saved.kind)) setup.kind.value = saved.kind;
  const asked = new URLSearchParams(location.search).get("kind");
  if (asked && [...setup.kind.options].some((o) => o.value === asked)) setup.kind.value = asked;
  for (const name of ["tips", "free"]) if (name in saved && setup[name]) setup[name].checked = saved[name];
  setup.resume.value = localStorage.getItem(mine) || "";
  setup.speed.value = localStorage.getItem("genie-speed") || 1;
  // Once: a choice from before the real conversation existed must not hide it. "On this computer" stays, because it is private.
  if (!localStorage.getItem("genie-phone")) { localStorage.setItem("genie-phone", "1"); if (localStorage.getItem("genie-ears") === "browser") localStorage.setItem("genie-ears", "auto"); }
  setup.ears.value = localStorage.getItem("genie-ears") || "auto";
  const show = () => { document.getElementById("resume-box").hidden = setup.kind.value !== "resume"; document.getElementById("subject-box").hidden = !["technical", "full"].includes(setup.kind.value); document.getElementById("speed-now").textContent = Number(setup.speed.value).toFixed(2).replace(/0$/, "") + " ×"; };
  const fill = () => { const now = localStorage.getItem("genie-voice") || "auto"; voiceList.replaceChildren(...voiceChoices().map(([value, name]) => el("option", { value }, name))); voiceList.value = now; if (!voiceList.value) voiceList.value = "auto"; };
  form.onsubmit = (event) => event.preventDefault();
  form.oninput = () => {
    localStorage.setItem("ai-interview", JSON.stringify({ kind: setup.kind.value, level: setup.level.value, count: setup.count.value, subject: setup.subject.value, tips: setup.tips.checked, free: setup.free.checked }));
    localStorage.setItem(mine, setup.resume.value);
    localStorage.setItem("genie-speed", setup.speed.value);
    localStorage.setItem("genie-ears", setup.ears.value);
    if (voiceList.value) localStorage.setItem("genie-voice", voiceList.value);
    show();
  };
  const testMouth = makeMouth("hr", () => {});
  trial.onclick = async () => { testMouth.stop(); trial.disabled = true; await askOwnVoice(); await testMouth.speak("Hello, I'm Genie. It's nice to meet you. Shall we start?", () => true); testMouth.close(); trial.disabled = false; };
  for (const button of box.querySelectorAll("[data-mode]")) button.addEventListener("click", () => testMouth.stop());
  window.speechSynthesis?.addEventListener("voiceschanged", fill);
  fill();
  show();
  // Genie HR waits on the line while you look at this page, so the interview starts at once
  const early = (mode) => { const strict = setup.level.value === "strict", role = mode === "coach" ? "coach" : setup.kind.value === "technical" ? "technical" : "hr"; if (ownVoice.live && document.getElementById("setup-talk")) callEarly(role, strict && mode !== "coach" ? "strict" : role); };
  form.addEventListener("change", () => early("hr"));
  for (const button of box.querySelectorAll("[data-mode]")) for (const name of ["pointerenter", "focus"]) button.addEventListener(name, () => early(button.dataset.mode));
  const known = localStorage.getItem("genie-live");           // it worked last time: call at once, without asking the server first
  if (known) { ownVoice = { ...ownVoice, live: true, live_voices: JSON.parse(known) }; early("hr"); }
  askOwnVoice().then(({ ready }) => { early("hr"); fill(); document.getElementById("ears-row").hidden = !ready; });
}

function voiceCharts(old) {
  const all = [...old].reverse(), spoken = all.filter((r) => r.speed);
  if (all.length < 2) return null;
  return el("section", { className: "sheet" }, el("h3", {}, "How you get better"), el("div", { className: "trends" },
    trendChart("Points", all.map((r) => [dayText(r.created_at), r.score]), { min: 0, max: 10, good: "More is better" }),
    spoken.length > 1 ? [trendChart("Words a minute", spoken.map((r) => [dayText(r.created_at), r.speed]), { min: 0, good: "110 to 160 is good" }), trendChart("Filler words a minute", spoken.map((r) => [dayText(r.created_at), r.fillers]), { min: 0, good: "Less is better" })] : null));
}

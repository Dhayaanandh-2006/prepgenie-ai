// Read a file or pasted text, show what was understood, and save it only after the student agrees.
const uploadForm = document.getElementById("upload");
const found = document.getElementById("found");

api("/topics").then((topics) => document.getElementById("saved-topics").append(...topics.map((t) => el("option", { value: t.name })))).catch(() => {});

uploadForm.file.onchange = async () => {
  const file = uploadForm.file.files[0];
  if (!file) return;
  if (file.size > 150000) { toast("This file is too large. Split it into files under 150 KB."); uploadForm.file.value = ""; return; }
  uploadForm.text.value = await file.text();
};
uploadForm.oninput = () => found.replaceChildren();          // changed text must be checked again

uploadForm.onsubmit = (event) => {
  event.preventDefault();
  const body = { topic: uploadForm.topic.value, text: uploadForm.text.value };
  load(found, async () => {
    const { questions, problems } = await api("/upload", body);
    const save = el("button", { type: "button" }, `Save ${questions.length} question${questions.length === 1 ? "" : "s"}`);
    save.onclick = async () => {
      save.disabled = true;
      try {
        const done = await api("/upload", { ...body, save: true });
        found.replaceChildren(el("div", { className: "sheet", role: "status" },
          el("p", { className: "verdict good" }, `Saved ${done.saved} question(s).` + (done.repeated ? ` ${done.repeated} were already there.` : "")),
          el("a", { className: "button", href: "/topic/" + done.topic_id }, "Open the topic")));
      } catch (error) { toast(error.message); save.disabled = false; }
    };
    return el("section", { className: "sheet" }, el("h2", {}, "What was found"),
      problems.length ? el("div", { className: "notice" }, el("strong", {}, `${problems.length} could not be read`), list(problems)) : null,
      questions.length ? [table(["Question", "Type", "Answer"], questions.map((q) => [el("span", { className: "lines" }, q.question), q.type, q.answer])), save]
        : el("p", {}, "No question could be read. See “How to write the questions” below."));
  });
};

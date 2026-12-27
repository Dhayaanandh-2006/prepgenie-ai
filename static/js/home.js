const form = document.getElementById("setup");
const jobBox = document.getElementById("job");
const submitButton = form.querySelector("button[type=submit]");
const SUGGESTED = ["Python lists", "Probability", "SQL joins", "Time and work", "Binary search"];

document.getElementById("suggestions").append(...SUGGESTED.map((name) =>
  el("button", { type: "button", className: "quiet", onclick: () => { selectTopic(name); } }, name)));

function choices() {
  const data = new FormData(form);
  return { topic: data.get("topic"), difficulty: data.get("difficulty"), sections: data.getAll("sections"), count: Number(data.get("count")) };
}

function showTotal() {
  const { sections, count } = choices();
  const total = sections.length * count, max = Number(form.dataset.max);
  document.getElementById("total").textContent = !total ? "Fill at least one question type."
    : `${total} questions` + (total > max ? `. The limit is ${max} at a time, so choose fewer.` : ` in total (limit ${max}). Types that don’t suit the topic are left out.`);
  submitButton.disabled = !total || total > max;
}
const allTypes = document.getElementById("all-types");
const typeBoxes = [...form.querySelectorAll("[name=sections]")];
function showAllTypes() { allTypes.textContent = typeBoxes.every((b) => b.checked) ? "Clear all" : "Select all"; }
allTypes.onclick = () => {
  const on = !typeBoxes.every((b) => b.checked);
  typeBoxes.forEach((b) => { b.checked = on; });
  form.onchange();
};
form.onchange = () => { showTotal(); showAllTypes(); };
form.onchange();

// The selected topic: marked in the browser, and shown in a bar at the bottom with the start button.
const picked = document.getElementById("picked");
function selectTopic(name) {
  form.topic.value = name;
  showSelected();
  picked.hidden = !name;
  picked.replaceChildren(el("span", {}, el("strong", {}, name), " selected"),
    el("button", { type: "button", onclick: () => form.requestSubmit() }, "Make questions"),
    el("button", { type: "button", className: "quiet", onclick: () => selectTopic("") }, "Clear"));
}
function showSelected() {
  for (const chip of document.querySelectorAll("#browse-topics button, #suggestions button"))
    chip.setAttribute("aria-pressed", chip.textContent.toLowerCase() === form.topic.value.trim().toLowerCase());
}
form.topic.oninput = () => { picked.hidden = true; showSelected(); };

form.onsubmit = async (event) => {
  event.preventDefault();
  submitButton.disabled = true;
  picked.hidden = true;
  try {
    const { topic_id, job_id } = await api("/generate", choices());
    if (topic_id) location.href = "/topic/" + topic_id;       // saved earlier: opens at once
    else follow(job_id);
  } catch (error) {
    jobBox.hidden = false;
    jobBox.replaceChildren(stateBox("error", error.message));
    jobBox.scrollIntoView({ block: "center" });
    submitButton.disabled = false;
  }
};

async function follow(jobId) {
  history.replaceState(null, "", "/?job=" + jobId);           // refresh keeps the progress
  submitButton.disabled = true;
  jobBox.hidden = false;
  jobBox.scrollIntoView({ block: "center" });
  await followJob(jobId, jobBox, (job) => {
    if (!job.topic_id) return false;
    location.replace(`/topic/${job.topic_id}?job=${jobId}`);  // questions appear there one type at a time
    return true;
  });
  showTotal();
}

const query = new URLSearchParams(location.search), runningJob = query.get("job");
if (runningJob) follow(runningJob);
else if (query.get("topic")) selectTopic(query.get("topic").slice(0, 100));   // from the study plan

load(document.getElementById("recent"), async () => {
  const topics = await api("/topics");
  if (!topics.length) return stateBox("empty", "No topics yet. Type one above and your questions will be saved here.");
  return el("ul", { className: "topics" }, topics.map((t) =>
    el("li", {}, el("a", { href: "/topic/" + t.id }, el("span", {}, t.name), el("span", {}, `${t.questions} questions`)))));
});

const form = document.getElementById("setup");
const jobBox = document.getElementById("job");
const submitButton = form.querySelector("button[type=submit]");
const SUGGESTED = ["Python lists", "Probability", "SQL joins", "Time and work", "Binary search"];

document.getElementById("suggestions").append(...SUGGESTED.map((name) =>
  el("button", { type: "button", className: "quiet", onclick: () => { selectTopic(name); } }, name)));

const kindBoxes = [...form.querySelectorAll("[name=sections]")], makeButton = document.getElementById("make");
let amount = 15;

function choices() {
  const data = new FormData(form);
  return { topic: data.get("topic"), difficulty: data.get("difficulty"), sections: data.getAll("sections"), total: amount };
}
const most = () => Math.min(Number(form.dataset.max), Number(form.dataset.each) * kindBoxes.filter((b) => b.checked).length);   // one kind: 8 at a time

function showAmount() {
  const max = most(), on = kindBoxes.filter((b) => b.checked), usual = kindBoxes.every((b) => b.checked === "usual" in b.dataset);
  amount = Math.max(1, Math.min(amount, max || amount));
  document.getElementById("amount").textContent = amount;
  document.getElementById("fewer").disabled = amount <= 5;
  document.getElementById("more").disabled = amount >= max;
  makeButton.textContent = `Make ${amount} questions`;
  document.getElementById("types-now").textContent = `${on.length} of ${kindBoxes.length} selected`;
  document.getElementById("usual").setAttribute("aria-pressed", usual);
  document.getElementById("all-types").setAttribute("aria-pressed", on.length === kindBoxes.length);
  const note = document.getElementById("total");
  note.textContent = !on.length ? "Select at least one question type." : max < Number(form.dataset.max) && amount === max ? `${max} is the most at a time for ${on.length === 1 ? "one type" : on.length + " types"}. Select more types to make more.` : "";
  note.hidden = !note.textContent;
  submitButton.disabled = makeButton.disabled = !on.length;
}
document.getElementById("fewer").onclick = () => { amount = Math.max(5, (Math.ceil(amount / 5) - 1) * 5); showAmount(); };
document.getElementById("more").onclick = () => { amount = (Math.floor(amount / 5) + 1) * 5; showAmount(); };
document.getElementById("usual").onclick = () => { kindBoxes.forEach((b) => { b.checked = "usual" in b.dataset; }); showAmount(); };
document.getElementById("all-types").onclick = () => { kindBoxes.forEach((b) => { b.checked = true; }); showAmount(); };
form.onchange = showAmount;
showAmount();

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
  submitButton.disabled = makeButton.disabled = true;
  picked.hidden = true;
  try {
    const { topic_id, job_id } = await api("/generate", choices());
    if (topic_id) location.href = "/topic/" + topic_id;       // saved earlier: opens at once
    else follow(job_id);
  } catch (error) {
    jobBox.hidden = false;
    jobBox.replaceChildren(stateBox("error", error.message));
    jobBox.scrollIntoView({ block: "center" });
    submitButton.disabled = makeButton.disabled = false;
  }
};

async function follow(jobId) {
  history.replaceState(null, "", "/?job=" + jobId);           // refresh keeps the progress
  submitButton.disabled = makeButton.disabled = true;
  jobBox.hidden = false;
  jobBox.scrollIntoView({ block: "center" });
  await followJob(jobId, jobBox, (job) => {
    if (!job.topic_id) return false;
    location.replace(`/topic/${job.topic_id}?job=${jobId}`);  // questions appear there one type at a time
    return true;
  });
  showAmount();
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

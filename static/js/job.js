// Live progress: asks the server every second how the job is going.

const STEPS = [["researching", "Researching"], ["writing", "Writing questions"], ["checking", "Checking answers"], ["ready", "Ready"]];

function drawJob(box, job) {
  const current = STEPS.findIndex(([stage]) => stage === job.stage);
  box.hidden = false;
  if (job.stage === "error") {
    box.replaceChildren(stateBox("error", job.message));
    return;
  }
  const finished = job.stage === "ready";
  box.replaceChildren(
    el("ol", { className: "steps" }, STEPS.map(([, name], i) =>
      el("li", { className: i < current || finished ? "done" : i === current ? "now" : "" }, name))),
    el("p", { role: "status" }, job.message + (job.stage === "writing" || job.stage === "checking" ? ` (type ${job.done + 1} of ${job.total})` : "")),
    finished ? "" : el("progress", { max: job.total, value: job.done, "aria-label": "Question types finished" }),
    job.notes.length ? list(job.notes) : "",
  );
}

// onUpdate gets the job each time. Return true from it to stop asking.
async function followJob(jobId, box, onUpdate) {
  let failures = 0;
  while (true) {
    try {
      const job = await api("/jobs/" + jobId);
      failures = 0;
      drawJob(box, job);
      if (await onUpdate(job) || job.stage === "ready" || job.stage === "error") return;
    } catch (error) {
      failures += 1;                              // allow a few short network problems
      if (failures >= 4) {
        drawJob(box, { stage: "error", message: error.message });
        return;
      }
    }
    await new Promise((done) => setTimeout(done, 1000));
  }
}

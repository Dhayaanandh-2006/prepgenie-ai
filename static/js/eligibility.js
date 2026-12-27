// Compares your marks with cutoffs. Everything stays in this browser.
const CUTOFFS = [["TCS", 6, 1], ["Infosys", 6, 0], ["Wipro", 6, 1], ["Accenture", 6.5, 0], ["Cognizant", 6, 0], ["Capgemini", 6, 0]]
  .map(([name, cgpa, backlogs]) => ({ name, cgpa, backlogs, school: 60, branches: "any", batch: "" }));
const BRANCHES = { computer: "Computer (CSE, IT, AI, MCA)", electronics: "Electronics or electrical (ECE, EEE, EIE)", other: "Another branch" };
const ALLOWED = { any: "Every branch", computer: "Only computer", circuit: "Computer and electronics" };

(function () {
  const box = document.getElementById("eligibility");
  const limit = Number(box.dataset.limit) || Infinity;          // the home page shows only a few
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem("eligibility")) || {}; } catch { /* damaged data: start again */ }
  const me = { cgpa: "", backlogs: 0, tenth: "", twelfth: "", branch: "", batch: "", ...saved.me };
  let companies = (saved.companies || CUTOFFS).map((c) => ({ school: "", branches: "any", batch: "", ...c }));      // older lists have no school marks
  const save = () => localStorage.setItem("eligibility", JSON.stringify({ me, companies }));

  function numberBox(object, key, label, max, step) {
    return el("input", { type: "number", min: 0, max, step, value: object[key], "aria-label": label,
      oninput: (event) => { object[key] = event.target.value === "" ? "" : Number(event.target.value); save(); showResults(); } });
  }

  function choice(object, key, label, options) {
    return el("select", { "aria-label": label, onchange: (event) => { object[key] = event.target.value; save(); showResults(); } },
      Object.entries(options).map(([value, text]) => el("option", { value, selected: object[key] === value }, text)));
  }

  // Everything that is not enough for this company. An empty box is not checked.
  function problems(c) {
    const below = (mine, wanted) => mine !== "" && wanted !== "" && mine < wanted, found = [];
    if (below(me.cgpa, c.cgpa)) found.push("CGPA too low");
    if (Number(me.backlogs) > Number(c.backlogs)) found.push("Too many backlogs");
    if (below(me.tenth, c.school)) found.push("10th marks too low");
    if (below(me.twelfth, c.school)) found.push("12th marks too low");
    if (me.branch && (c.branches === "computer" ? me.branch !== "computer" : c.branches === "circuit" && me.branch === "other")) found.push("Not for your branch");
    if (me.batch !== "" && c.batch !== "" && me.batch !== c.batch) found.push("Another batch");
    return found;
  }

  const marks = [];                                             // [company, result element]
  function showResults() {
    for (const [c, node] of marks) {
      const ready = me.cgpa !== "" && c.cgpa !== "";
      const found = problems(c);
      node.className = "result " + (found.length ? "no" : ready ? "yes" : "");
      node.textContent = found.length ? found.join(", ") : ready ? "Meets cutoff" : "Enter CGPA";
    }
  }

  function draw() {
    marks.length = 0;
    const result = (c) => { const node = el("span"); marks.push([c, node]); return node; };
    const you = el("div", { className: "fields" },
      el("label", {}, "Your CGPA (out of 10)", numberBox(me, "cgpa", "Your CGPA out of 10", 10, 0.01)),
      el("label", {}, "Active backlogs", numberBox(me, "backlogs", "Active backlogs", 50, 1)),
      limit < Infinity ? null : [
        el("label", {}, "10th marks (%)", numberBox(me, "tenth", "10th marks in percent", 100, 0.1)),
        el("label", {}, "12th or diploma (%)", numberBox(me, "twelfth", "12th or diploma marks in percent", 100, 0.1)),
        el("label", {}, "Year you finish", numberBox(me, "batch", "Year you finish college", 2040, 1)),
        el("label", {}, "Your branch", choice(me, "branch", "Your branch", { "": "Choose…", ...BRANCHES }))]);
    if (limit < Infinity) {
      box.replaceChildren(el("div", { className: "sheet" }, you,
        companies.slice(0, limit).map((c) => el("p", { className: "company" }, el("strong", {}, c.name), result(c))),
        el("p", { className: "muted" }, "Rough cutoffs, not official. Check your college’s notice.")));
    } else {
      const name = el("input", { required: true, maxLength: 40, "aria-label": "Company name" });
      const add = el("form", { className: "more", onsubmit: (event) => {
        event.preventDefault();
        companies.push({ name: name.value.trim() || "Company", cgpa: 6, backlogs: 0, school: "", branches: "any", batch: "" }); save(); draw();
      } }, el("label", {}, "Add a company", name), el("button", { type: "submit" }, "Add"),
        el("button", { type: "button", className: "quiet", onclick: () => {
          if (confirm("Go back to the starting list? Your own companies and cutoffs will be removed.")) { companies = CUTOFFS.map((c) => ({ ...c })); save(); draw(); }
        } }, "Reset list"));
      box.replaceChildren(el("div", { className: "sheet" }, you,
        table(["Company", "Minimum CGPA", "Backlogs allowed", "10th and 12th (%)", "Branches", "Batch", "Result", ""], companies.map((c) => [
          c.name, numberBox(c, "cgpa", c.name + " minimum CGPA", 10, 0.1), numberBox(c, "backlogs", c.name + " backlogs allowed", 50, 1), numberBox(c, "school", c.name + " minimum marks in 10th and 12th", 100, 1),
          choice(c, "branches", c.name + " branches", ALLOWED), numberBox(c, "batch", c.name + " batch, empty for every year", 2040, 1), result(c),
          el("button", { type: "button", className: "quiet", "aria-label": "Remove " + c.name, onclick: () => { companies = companies.filter((x) => x !== c); save(); draw(); } }, "Remove")])),
        add));
    }
    showResults();
  }
  draw();
})();

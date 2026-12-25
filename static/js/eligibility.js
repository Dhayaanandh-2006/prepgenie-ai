// Compares your marks with cutoffs. Everything stays in this browser.
const CUTOFFS = [["TCS", 6, 1], ["Infosys", 6, 0], ["Wipro", 6, 1], ["Accenture", 6.5, 0], ["Cognizant", 6, 0], ["Capgemini", 6, 0]]
  .map(([name, cgpa, backlogs]) => ({ name, cgpa, backlogs }));

(function () {
  const box = document.getElementById("eligibility");
  const limit = Number(box.dataset.limit) || Infinity;          // the home page shows only a few
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem("eligibility")) || {}; } catch { /* damaged data: start again */ }
  const me = saved.me || { cgpa: "", backlogs: 0 };
  let companies = saved.companies || CUTOFFS.map((c) => ({ ...c }));
  const save = () => localStorage.setItem("eligibility", JSON.stringify({ me, companies }));

  function numberBox(object, key, label, max, step) {
    return el("input", { type: "number", min: 0, max, step, value: object[key], "aria-label": label,
      oninput: (event) => { object[key] = event.target.value === "" ? "" : Number(event.target.value); save(); showResults(); } });
  }

  const marks = [];                                             // [company, result element]
  function showResults() {
    for (const [c, node] of marks) {
      const ready = me.cgpa !== "" && c.cgpa !== "";
      const low = me.cgpa < c.cgpa, many = Number(me.backlogs) > Number(c.backlogs);
      node.className = "result " + (!ready ? "" : low || many ? "no" : "yes");
      node.textContent = !ready ? "Enter CGPA" : low ? "CGPA too low" : many ? "Too many backlogs" : "Meets cutoff";
    }
  }

  function draw() {
    marks.length = 0;
    const result = (c) => { const node = el("span"); marks.push([c, node]); return node; };
    const you = el("div", { className: "fields" },
      el("label", {}, "Your CGPA (out of 10)", numberBox(me, "cgpa", "Your CGPA out of 10", 10, 0.01)),
      el("label", {}, "Active backlogs", numberBox(me, "backlogs", "Active backlogs", 50, 1)));
    if (limit < Infinity) {
      box.replaceChildren(el("div", { className: "sheet" }, you,
        companies.slice(0, limit).map((c) => el("p", { className: "company" }, el("strong", {}, c.name), result(c))),
        el("p", { className: "muted" }, "Rough cutoffs, not official. Check your college’s notice.")));
    } else {
      const name = el("input", { required: true, maxLength: 40, "aria-label": "Company name" });
      const add = el("form", { className: "more", onsubmit: (event) => {
        event.preventDefault();
        companies.push({ name: name.value.trim() || "Company", cgpa: 6, backlogs: 0 }); save(); draw();
      } }, el("label", {}, "Add a company", name), el("button", { type: "submit" }, "Add"),
        el("button", { type: "button", className: "quiet", onclick: () => {
          if (confirm("Go back to the starting list? Your own companies and cutoffs will be removed.")) { companies = CUTOFFS.map((c) => ({ ...c })); save(); draw(); }
        } }, "Reset list"));
      box.replaceChildren(el("div", { className: "sheet" }, you,
        table(["Company", "Minimum CGPA", "Backlogs allowed", "Result", ""], companies.map((c) => [
          c.name, numberBox(c, "cgpa", c.name + " minimum CGPA", 10, 0.1), numberBox(c, "backlogs", c.name + " backlogs allowed", 50, 1), result(c),
          el("button", { type: "button", className: "quiet", "aria-label": "Remove " + c.name, onclick: () => { companies = companies.filter((x) => x !== c); save(); draw(); } }, "Remove")])),
        add));
    }
    showResults();
  }
  draw();
})();

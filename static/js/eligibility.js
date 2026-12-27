// Compares your marks with cutoffs. Everything stays in this browser.
// "" = no number was found. sure: notice = from the company's or a university's notice, reported = students and guides say so.
const CHECKED = "December 2026";
const CUTOFFS = [
  { name: "Soliton", cgpa: 7.5, tenth: 75, twelfth: 75, backlogs: 0, sure: "reported", note: "Students reported 75% everywhere and no history of arrears in 2023 and 2024. One earlier report says 70%.", link: "https://www.geeksforgeeks.org/soliton-technologies-interview-experience-for-software-engineer-on-campus-2024/" },
  { name: "Zoho", cgpa: "", tenth: "", twelfth: "", backlogs: 1, sure: "reported", note: "Zoho does not publish a marks cutoff. The coding rounds decide. Some guides still name 60%.", link: "https://faceprep.in/article/zoho-off-campus-hiring-2026-eligibility-and-process/" },
  { name: "Amazon", cgpa: 6.5, tenth: 60, twelfth: 60, backlogs: 0, sure: "reported", note: "Amazon does not publish a cutoff. Colleges often ask for 6.5 to 7.0.", link: "https://placementpapers.app/amazon/cgpa-criteria/" },
  { name: "TCS", cgpa: 6, tenth: 60, twelfth: 60, backlogs: 0, sure: "notice", note: "NQT rule: 60% in each of 10th, 12th, diploma and degree. Study gap of 24 months at most.", link: "https://www.careerride.com/article/career-ahead/tcs-nqt/tcs-nqt-eligibility-backlogs-gaps-60-percent-rule.aspx" },
  { name: "Microsoft", cgpa: 6.5, tenth: 65, twelfth: 65, backlogs: 0, sure: "reported", note: "Microsoft does not publish a cutoff. Many colleges ask for 7.0 or more.", link: "https://placementpapers.app/microsoft/cgpa-criteria/" },
  { name: "Infosys", cgpa: 6, tenth: 60, twelfth: 60, backlogs: 0, sure: "reported", note: "A university notice of December 2025 asks for 60% in 10th and 12th and 65% in the degree for the specialist jobs. For the Systems Engineer job, 6.0 is reported.", link: "https://ptu.ac.in/wp-content/uploads/2025/12/Letter-Infosys-Off-Campus-Recruitment-Drive.pdf" },
  { name: "Wipro", cgpa: 6, tenth: 60, twelfth: 60, backlogs: 0, sure: "notice", note: "From the Elite notice of an earlier year. That notice allowed 1 open backlog at the test. Newer guides say none.", link: "https://app.joinsuperset.com/company/wipro/nth.html" },
  { name: "Accenture", cgpa: 6.5, tenth: "", twelfth: "", backlogs: 0, sure: "reported", note: "Accenture names no fixed marks for 10th and 12th on its job pages. Some guides say 60% or 65%.", link: "https://unstop.com/blog/eligibility-criteria-for-accenture" },
  { name: "Cognizant", cgpa: 6, tenth: 60, twelfth: 60, backlogs: 0, sure: "notice", note: "From the Cognizant brochure for engineers of the 2025 batch: 60% in 10th, 12th and degree. 59.9% is not enough.", link: "https://ptu.ac.in/wp-content/uploads/2025/03/Letter-regarding-Cognizant-Cybersecurity-Campus-Hiring.pdf" },
  { name: "Capgemini", cgpa: 6, tenth: 60, twelfth: 60, backlogs: 0, sure: "reported", note: "Most guides say 60% everywhere. One says that 1 open backlog is fine when you apply.", link: "https://www.placementpreparation.io/capgemini/eligibility-criteria/" },
].map((c) => ({ branches: "any", batch: "", ...c }));
const VERSION = 2;                                              // a higher number brings the new cutoffs to people with a saved list
const BRANCHES = { computer: "Computer (CSE, IT, AI, MCA)", electronics: "Electronics or electrical (ECE, EEE, EIE)", other: "Another branch" };
const ALLOWED = { any: "Every branch", computer: "Only computer", circuit: "Computer and electronics" };

(function () {
  const box = document.getElementById("eligibility");
  const short = "short" in box.dataset;                         // the home page: only the results
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem("eligibility")) || {}; } catch { /* damaged data: start again */ }
  const me = { cgpa: "", backlogs: 0, tenth: "", twelfth: "", branch: "", batch: "", ...saved.me };
  const known = new Set(CUTOFFS.map((c) => c.name.toLowerCase()));
  let companies = !saved.companies ? CUTOFFS.map((c) => ({ ...c }))
    : saved.version === VERSION ? saved.companies
    : [...CUTOFFS.map((c) => ({ ...c })), ...saved.companies.filter((c) => !known.has(c.name.toLowerCase())).map(({ school = "", ...c }) => ({ branches: "any", batch: "", tenth: school, twelfth: school, ...c }))];
  const save = () => localStorage.setItem("eligibility", JSON.stringify({ version: VERSION, me, companies }));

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
    if (below(me.tenth, c.tenth)) found.push("10th marks too low");
    if (below(me.twelfth, c.twelfth)) found.push("12th marks too low");
    if (me.branch && (c.branches === "computer" ? me.branch !== "computer" : c.branches === "circuit" && me.branch === "other")) found.push("Not for your branch");
    if (me.batch !== "" && c.batch !== "" && me.batch !== c.batch) found.push("Another batch");
    return found;
  }

  // Which marks this company asks for: "CGPA 6.0 · 10th 60% · 12th 60%"
  function needs(c) {
    const cgpa = c.cgpa === "" ? "No CGPA published" : `CGPA ${Number(c.cgpa).toFixed(1)}`;
    const school = c.tenth === "" && c.twelfth === "" ? ["no fixed 10th or 12th marks"] : [c.tenth !== "" && `10th ${c.tenth}%`, c.twelfth !== "" && `12th ${c.twelfth}%`].filter(Boolean);
    return [cgpa, ...school].join(" · ");
  }

  const marks = [];                                             // [company, result element]
  function showResults() {
    for (const [c, node] of marks) {
      const open = [["cgpa", "cgpa", "CGPA"], ["tenth", "tenth", "10th marks"], ["twelfth", "twelfth", "12th marks"]].filter(([mine, wanted]) => me[mine] === "" && c[wanted] !== "").map(([, , words]) => words);
      const found = problems(c), typed = me.cgpa !== "" || me.tenth !== "" || me.twelfth !== "";
      const free = [c.cgpa, c.tenth, c.twelfth].every((wanted) => wanted === "");
      node.className = "result " + (found.length ? "no" : !free && (open.length || !typed) ? "" : "yes");
      node.textContent = found.length ? found.join(", ") : free ? "No marks cutoff" : !typed ? "Enter your marks" : open.length ? "Add your " + open.join(" and ") : "Marks are enough";
    }
  }

  function draw() {
    marks.length = 0;
    const result = (c) => { const node = el("span"); marks.push([c, node]); return node; };
    const you = el("div", { className: "fields" },
      el("label", {}, "Your CGPA (out of 10)", numberBox(me, "cgpa", "Your CGPA out of 10", 10, 0.01)),
      el("label", {}, "Active backlogs", numberBox(me, "backlogs", "Active backlogs", 50, 1)),
      el("label", {}, "10th marks (%)", numberBox(me, "tenth", "10th marks in percent", 100, 0.1)),
      el("label", {}, "12th or diploma (%)", numberBox(me, "twelfth", "12th or diploma marks in percent", 100, 0.1)),
      short ? null : [
        el("label", {}, "Year you finish", numberBox(me, "batch", "Year you finish college", 2040, 1)),
        el("label", {}, "Your branch", choice(me, "branch", "Your branch", { "": "Choose…", ...BRANCHES }))]);
    if (short) {
      box.replaceChildren(el("div", { className: "sheet" }, you,
        el("ul", { className: "firms" }, companies.map((c) => el("li", {}, el("div", {}, el("strong", {}, c.name), el("span", { className: "muted" }, needs(c))), result(c)))),
        el("p", { className: "muted" }, "Cutoffs change with the job and the year. Your college’s notice decides.")));
    } else {
      const name = el("input", { required: true, maxLength: 40, "aria-label": "Company name" });
      const add = el("form", { className: "more", onsubmit: (event) => {
        event.preventDefault();
        companies.push({ name: name.value.trim() || "Company", cgpa: 6, backlogs: 0, tenth: "", twelfth: "", branches: "any", batch: "" }); save(); draw();
      } }, el("label", {}, "Add a company", name), el("button", { type: "submit" }, "Add"),
        el("button", { type: "button", className: "quiet", onclick: () => {
          if (confirm("Go back to the starting list? Your own companies and cutoffs will be removed.")) { companies = CUTOFFS.map((c) => ({ ...c })); save(); draw(); }
        } }, "Reset list"));
      box.replaceChildren(el("div", { className: "sheet" }, you,
        table(["Company", "Minimum CGPA", "10th (%)", "12th (%)", "Backlogs allowed", "Branches", "Batch", "Result", ""], companies.map((c) => [
          c.name, numberBox(c, "cgpa", c.name + " minimum CGPA", 10, 0.1), numberBox(c, "tenth", c.name + " minimum marks in 10th", 100, 1), numberBox(c, "twelfth", c.name + " minimum marks in 12th", 100, 1), numberBox(c, "backlogs", c.name + " backlogs allowed", 50, 1),
          choice(c, "branches", c.name + " branches", ALLOWED), numberBox(c, "batch", c.name + " batch, empty for every year", 2040, 1), result(c),
          el("button", { type: "button", className: "quiet", "aria-label": "Remove " + c.name, onclick: () => { companies = companies.filter((x) => x !== c); save(); draw(); } }, "Remove")])),
        add),
        el("h2", {}, "Where the cutoffs come from"),
        el("p", { className: "muted" }, `Checked in ${CHECKED}. Only the notice for your own drive is final.`),
        el("ul", { className: "sheet firms" }, CUTOFFS.map((c) => el("li", {}, el("div", {}, el("strong", {}, c.name), el("span", {}, needs(c)), el("span", { className: "muted" }, c.note), el("a", { href: c.link, target: "_blank", rel: "noopener" }, "Open the page")),
          el("span", { className: "result" + (c.sure === "notice" ? " yes" : "") }, c.sure === "notice" ? "From a notice" : "Reported")))));
    }
    showResults();
  }
  draw();
})();

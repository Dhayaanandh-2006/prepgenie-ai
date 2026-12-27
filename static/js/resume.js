// Checks a resume with fixed rules. Everything happens in this browser: nothing is sent to the server.
const ACTIONS = "built made created developed designed wrote implemented led managed organised organized improved reduced increased tested fixed automated analysed analyzed deployed trained solved launched planned taught won achieved integrated optimised optimized published presented".split(" ");
const SKILLS = ["python", "java", "javascript", "typescript", "c++", "c#", "sql", "mysql", "postgresql", "mongodb", "html", "css", "react", "angular", "node", "express", "django", "flask", "spring", "git", "github", "docker", "kubernetes", "linux", "aws", "azure", "gcp",
  "excel", "power bi", "tableau", "machine learning", "deep learning", "data structures", "algorithms", "rest", "api", "testing", "selenium", "junit", "agile", "scrum", "matlab", "arduino", "embedded", "vlsi", "verilog", "autocad", "solidworks", "networking", "cloud", "devops", "oops", "communication", "teamwork", "leadership"];
const has = (text, word) => new RegExp(`(^|[^a-z0-9+#])${word.replace(/[+.#]/g, "\\$&")}($|[^a-z0-9+#])`, "i").test(text);

function checkResume(text, job) {
  const lines = text.split("\n").map((l) => l.trim()).filter(Boolean), words = text.split(/\s+/).filter(Boolean).length, found = [];
  const add = (name, points, most, tips) => found.push({ name, points: Math.round(Math.max(0, Math.min(points, most))), most, tips: tips.filter(Boolean) });

  const mail = /[^\s@]+@[^\s@]+\.\w+/.test(text), phone = /(\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}/.test(text), link = /(github|linkedin)\.com\/|gitlab\.com\//i.test(text);
  add("Contact", (mail ? 5 : 0) + (phone ? 5 : 0) + (link ? 5 : 0), 15, [!mail && "Add your email address.", !phone && "Add a mobile number with 10 digits.", !link && "Add the full address of your LinkedIn or GitHub page."]);

  const sections = { Education: /^\W*(education|academic|qualification)/i, Skills: /^\W*(technical |key |core )?skills/i, Projects: /^\W*(academic |personal |key )?projects?\b/i, "Experience or internship": /^\W*(work |professional )?(experience|internships?|training)/i, "Achievements or certificates": /^\W*(achievements?|awards?|certifi|activities)/i };
  const missing = Object.entries(sections).filter(([, rule]) => !lines.some((l) => l.length < 60 && rule.test(l))).map(([name]) => name);
  add("Sections", 25 - missing.length * 5, 25, missing.map((name) => `Add a section with the heading “${name}”.` + (name.startsWith("Experience") ? " No internship yet? Then put more into Projects." : "")));

  const actions = new Set(ACTIONS.filter((w) => has(text, w)));
  add("Strong verbs", actions.size * 2.5, 15, [actions.size < 6 && `You use ${actions.size} different action verbs. Start your points with words such as built, tested, improved, led or automated.`, /responsible for|worked on|helped (in|with)/i.test(text) && "Replace “responsible for” and “worked on” with what you really did."]);

  const results = lines.filter((l) => /\d+\s*(%|\+|users?|students?|people|hours?|days?|members?|times|x\b|ms|seconds?|lakhs?|k\b)|₹\s*\d|top \d|rank/i.test(l) && !/cgpa|gpa|percentage|class|sslc|hsc/i.test(l)).length;
  add("Results with numbers", results * 5, 15, [results < 3 && `${results} of your lines show a result with a number. Show what changed, for example “used by 200 students” or “cut the time from 5 minutes to 1”.`]);

  const long = lines.filter((l) => l.split(/\s+/).length > 35).length;
  add("Length", (words >= 200 && words <= 650 ? 7 : words >= 120 && words <= 900 ? 4 : 0) + (long ? 0 : 3), 10, [words < 200 && `Only ${words} words. Describe your projects in two or three points each.`, words > 650 && `${words} words are a lot for a student. Keep it to one page.`, long && `${long} ${long === 1 ? "line has" : "lines have"} more than 35 words. Split them into short points.`]);

  const known = SKILLS.filter((s) => has(text, s)), wanted = job.trim() ? SKILLS.filter((s) => has(job, s)) : null;
  if (wanted?.length) {
    const lost = wanted.filter((s) => !known.includes(s));
    add("Words of the job", 20 * (wanted.length - lost.length) / wanted.length, 20, [lost.length && `The job asks for these, and your resume does not name them: ${lost.join(", ")}. Add only those that you really know.`]);
  } else {
    add("Skills", known.length * 2.5, 20, [known.length < 8 && `Only ${known.length} known skills were found. Name your languages, tools and databases one by one.`, wanted && "No known skill words were found in the job description, so it was not compared."]);
  }
  if (/\b(date of birth|dob|father'?s name|marital|religion|aadhaar)\b/i.test(text)) found.push({ name: "Private details", points: 0, most: 0, tips: ["Remove private details such as date of birth, father’s name, religion or Aadhaar. Companies do not need them on a resume."] });
  return { score: found.reduce((sum, f) => sum + f.points, 0), found };
}

document.getElementById("resume").onsubmit = (event) => {
  event.preventDefault();
  const { text, job } = event.target.elements, box = document.getElementById("result");
  if (text.value.trim().split(/\s+/).length < 30) return toast("Paste the whole text of your resume first.");
  const { score, found } = checkResume(text.value, job.value);
  box.replaceChildren(
    el("section", { className: "sheet" }, el("h2", {}, `${score} of 100 points`), el("progress", { max: 100, value: score, "aria-label": "Points" }),
      el("p", {}, score >= 80 ? "Strong. Fix the last points and let a friend read it for mistakes." : score >= 55 ? "A good start. The tips below bring the most points." : "There is a lot to win. Start with the first tip."),
      el("p", { className: "muted" }, "These are fixed rules, not the program of a company. They cannot see the design, spelling mistakes or wrong facts.")),
    el("div", { className: "cards" }, found.map((f) => el("section", { className: "sheet" }, el("div", { className: "title-row" }, el("h3", {}, f.name), f.most ? el("span", { className: "tag " + (f.points >= f.most * 0.7 ? "good" : "") }, `${f.points} of ${f.most}`) : null),
      f.tips.length ? list(f.tips) : el("p", { className: "muted" }, "Nothing to change here.")))));
  box.focus({ preventScroll: true });
  box.scrollIntoView({ block: "start" });
};

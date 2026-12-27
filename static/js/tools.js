// The small tools. What you type here stays in the browser.
const tool = document.getElementById("tool").dataset.tool, maker = document.getElementById("maker"), made = document.getElementById("made");
const wordsIn = (text) => text.split(/\s+/).filter(Boolean).length;
const values = (form) => Object.fromEntries([...new FormData(form)].map(([k, v]) => [k, v.trim()]));
async function copy(text) {
  try { await navigator.clipboard.writeText(text); toast("Copied."); } catch { toast("Your browser does not allow copying. Select the text and press Ctrl + C."); }
}
const sentence = (text) => { const t = text.trim(); return t && !/[.!?]$/.test(t) ? t + "." : t; };
function showText(text, tips) {
  made.replaceChildren(el("section", { className: "sheet" }, el("div", { className: "title-row" }, el("h2", {}, "Your text"), el("button", { type: "button", className: "quiet", onclick: () => copy(text) }, "Copy")),
    el("p", { className: "lines" }, text), el("p", { className: "muted" }, `${wordsIn(text)} words, about ${Math.max(5, Math.round(wordsIn(text) / 2.3 / 5) * 5)} seconds.`), tips.length ? [el("h3", {}, "Make it better"), list(tips)] : null));
  made.scrollIntoView({ block: "nearest" });
}

const start = {
  gd() {
    const links = [...document.querySelectorAll("#gd-all a")], points = document.getElementById("gd-points"), clock = document.getElementById("gd-clock");
    let now = 0, timer;
    const stop = () => { clearInterval(timer); clock.textContent = "2:00"; };
    function open(n) {
      now = (n + links.length) % links.length;
      const { pro, con } = links[now].dataset;
      document.getElementById("gd-topic").textContent = links[now].textContent;
      points.hidden = true;
      points.replaceChildren(el("div", {}, el("h3", {}, "For"), list(JSON.parse(pro))), el("div", {}, el("h3", {}, "Against"), list(JSON.parse(con))));
      stop();
    }
    links.forEach((a, i) => { a.onclick = (event) => { event.preventDefault(); open(i); scrollTo(0, 0); }; });
    document.getElementById("gd-next").onclick = () => open(now + 1 + Math.floor(Math.random() * (links.length - 1)));
    document.getElementById("gd-show").onclick = () => { points.hidden = !points.hidden; };
    for (const button of document.querySelectorAll("[data-clock]")) button.onclick = () => {
      const end = Date.now() + 120000;
      clearInterval(timer);
      const show = () => { const left = Math.max(0, Math.round((end - Date.now()) / 1000)); clock.textContent = left ? `${button.dataset.clock}: ${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}` : "Time is over"; if (!left) clearInterval(timer); };
      timer = setInterval(show, 500);
      show();
    };
    open(Math.floor(Math.random() * links.length));
  },
  intro() {
    maker.onsubmit = (event) => {
      event.preventDefault();
      const v = values(maker), i = (text) => text.replace(/^i\s+/i, "");
      if (!v.name || !v.course || !v.project) return toast("Fill in your name, your studies and your project.");
      const text = [`Good morning. My name is ${v.name}, and I study ${sentence(v.course)}`, v.skill && `I am best at ${sentence(v.skill)}`, `In my best project I ${sentence(i(v.project))}`, v.result && sentence(v.result[0].toUpperCase() + v.result.slice(1)), v.why && `I would like to work here because ${sentence(/^i(\s|')/i.test(v.why) ? "I" + v.why.slice(1) : v.why[0].toLowerCase() + v.why.slice(1))}`, "Thank you."].filter(Boolean).join(" ");
      showText(text, [!v.skill && "Name one thing that you are good at.", !v.result && "Say what came out of your project.", v.result && !/\d/.test(v.result) && "Add a number to the result.", !v.why && "Say why you want this job.", wordsIn(text) < 60 && "It is short. Add one sentence about the hardest part of your project.", "Say it aloud three times. Do not learn it word for word."].filter(Boolean));
    };
  },
  star() {
    maker.onsubmit = (event) => {
      event.preventDefault();
      const v = values(maker);
      if (!v.s || !v.t || !v.a || !v.r) return toast("Fill in all four parts.");
      const we = (v.a.match(/\bwe\b/gi) || []).length, me = (v.a.match(/\bI\b/g) || []).length;
      showText([v.s, v.t, v.a, v.r].map(sentence).join(" "), [we >= me && "The action says “we” more often than “I”. Say what you did yourself.", wordsIn(v.a) < wordsIn(v.s) && "The situation is longer than the action. The action is the most important part.", !/\d/.test(v.r) && "The result has no number. Add one: time, marks, users or money.", wordsIn(v.a) < 25 && "Describe two or three steps in the action."].filter(Boolean));
    };
  },
  cgpa() {
    const terms = document.getElementById("terms"), need = document.getElementById("need");
    let sum = 0, credits = 0, count = 0;
    function add() {
      const n = terms.children.length + 1;
      terms.append(el("div", { className: "fields" }, el("label", {}, `SGPA, semester ${n}`, el("input", { type: "number", min: 0, max: 10, step: 0.01, className: "sgpa" })), el("label", {}, "Credits", el("input", { type: "number", min: 1, max: 60, value: 20, className: "credits" }))));
    }
    function show() {
      sum = credits = count = 0;
      for (const row of terms.children) { const g = row.querySelector(".sgpa").value, c = Number(row.querySelector(".credits").value); if (g !== "" && c > 0 && g >= 0 && g <= 10) { sum += g * c; credits += c; count++; } }
      document.getElementById("cgpa-now").textContent = count ? `CGPA ${(sum / credits).toFixed(2)} after ${count} ${count === 1 ? "semester" : "semesters"}` : "";
      const goal = Number(need.elements.goal.value), left = Number(need.elements.left.value), text = document.getElementById("need-text");
      if (!count || !(left > 0) || need.elements.goal.value === "") { text.textContent = count ? "" : "First fill in your semesters above."; return; }
      const more = left * credits / count, wanted = (goal * (credits + more) - sum) / more;             // later semesters count like the average one
      text.textContent = wanted > 10 ? `Not possible any more. With 10 in every semester you reach ${((sum + 10 * more) / (credits + more)).toFixed(2)}.` : wanted <= 0 ? "You have already reached it." : `You need ${(Math.ceil(wanted * 100 - 1e-6) / 100).toFixed(2)} on average in the next ${left === 1 ? "semester" : left + " semesters"}.`;
    }
    for (let i = 0; i < 4; i++) add();
    document.getElementById("term-add").onclick = () => { if (terms.children.length < 12) add(); };
    document.getElementById("tool").oninput = show;
    document.getElementById("cgpa").onsubmit = need.onsubmit = (event) => event.preventDefault();
    show();
  },
  words() {
    const rows = [...document.querySelectorAll("#words > div")];
    maker.onsubmit = (event) => {
      event.preventDefault();
      const job = maker.elements.job.value.toLowerCase();
      if (!job.trim()) { for (const row of rows) row.hidden = false; document.getElementById("words-found").textContent = ""; return; }
      let found = 0;
      for (const row of rows) { const word = row.dataset.word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); row.hidden = !new RegExp(`(^|[^a-z0-9])${word}s?($|[^a-z0-9])`).test(job); found += !row.hidden; }
      document.getElementById("words").hidden = !found;
      document.getElementById("words-found").textContent = found ? `${found} words of our list are in this text. Ask Genie about the others.` : "None of our words is in this text. Ask Genie about a word.";
    };
  },
  emails() {
    const names = { name: "your name", phone: "your number", company: "the company", role: "the role", course: "your course", college: "your college", project: "your project" };
    const show = () => {
      const v = values(maker), fill = (text) => text.replace(/\{(\w+)\}/g, (_, key) => (key === "project" ? v[key].replace(/^i\s+/i, "").replace(/\.$/, "") : v[key]) || `[${names[key]}]`);
      for (const box of document.querySelectorAll(".email")) {
        const subject = fill(box.dataset.subject), text = fill(box.dataset.text);
        box.querySelector("strong").textContent = subject;
        box.querySelector(".lines").textContent = text;
        box.querySelector("button").onclick = () => copy(`${subject}\n\n${text}`);
      }
    };
    maker.oninput = show;
    maker.onsubmit = (event) => event.preventDefault();
    show();
  },
};
start[tool]?.();

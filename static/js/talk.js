// The spoken interview. Genie HR asks aloud and replies like an interviewer. Genie Coach trains one question at a time, as often as you like.
// The browser does the listening and the speaking. Our server only gets the written words. Used by interview.js.
const Listener = window.SpeechRecognition || window.webkitSpeechRecognition;
const FILLERS = /\b(um+|uh+|hm+|er+|basically|actually|you know|i mean|kind of|sort of)\b/gi;
const EXAMPLE = /\d|for example|for instance|such as|project|when i |when we |once /i;
const wordsIn = (text) => text.trim() ? text.trim().split(/\s+/).length : 0;

function talkRoom({ trainer, coached, onEnd }) {
  const first = (document.body.dataset.name || "").split(" ")[0];
  const isTechnical = run.title.startsWith("Technical"), who = trainer ? "Genie Coach" : isTechnical ? "Genie Technical HR" : "Genie HR";
  let place = Math.max(0, run.questions.findIndex((q) => !q.feedback)), follow = false, turn = 0, over = false;
  let ear = null, wanted = false, kept = "", spoken = 0, lastWord = 0, listenedSince = 0, badStarts = 0;

  /* ---------- the page ---------- */
  const genie = () => document.getElementById("genie").content.firstElementChild.cloneNode(true);
  const count = el("p", { className: "muted" }), mood = el("p", { className: "hr-mood", role: "status" }), line = el("p", { className: "hr-line", "aria-live": "polite" });
  const text = el("textarea", { rows: 5, maxLength: 4000, "aria-label": "Your answer", placeholder: "Your words appear here. You can also type." });
  const mic = el("button", { type: "button", className: "mic", onclick: () => { if (wanted) { stopListening(); state("waiting", "Paused"); } else listen(); } });
  const send = el("button", { type: "button", onclick: sendAnswer }, "I have finished");
  const again = el("button", { type: "button", className: "quiet", onclick: () => ask() }, "Say it again");
  const skip = el("button", { type: "button", className: "quiet", onclick: () => { if (place + 1 >= run.questions.length) goodbye(); else next(); } }, "Skip");
  const voices = el("select", { "aria-label": "Voice of Genie", onchange: () => localStorage.setItem("genie-voice", voices.value) });
  const problem = el("p", { className: "verdict bad", role: "alert", hidden: true });
  const retry = el("button", { type: "button", onclick: () => { fresh(); review.replaceChildren(); ask("Let us try it again."); } }, "Try again");
  const onward = el("button", { type: "button", className: "quiet", onclick: () => { review.replaceChildren(); if (place + 1 >= run.questions.length) goodbye(); else next(); } }, "Next question →");
  const review = el("div", { className: "review" });
  const stage = el("section", { className: "sheet hr-stage" + (trainer ? " trainer" : "") }, count, el("div", { className: "hr-face" }, genie()), el("strong", {}, who), mood, line, text, problem,
    el("div", { className: "talk-buttons" }, mic, send, again, skip, retry, onward), review, el("label", { className: "voice" }, "Voice ", voices));
  const now = el("p", { className: "coach-now", role: "status" }), steps = el("div"), meters = el("dl", { className: "coach-meters" }), notes = el("div", { className: "coach-notes" });
  const coach = el("aside", { className: "sheet coach", "aria-label": "Genie Coach" }, el("header", {}, genie(), el("div", {}, el("strong", {}, trainer ? "Live tips" : "Genie Coach"), el("span", { className: "muted" }, trainer ? "While you speak" : "Only you can see this"))), now, meters, steps, notes);
  box.replaceChildren(el("div", { className: "talk-room" + (coached ? "" : " alone") }, stage, coached ? coach : null),
    el("div", { className: "actions" }, el("button", { type: "button", className: "quiet", onclick: () => { leave(); onEnd(); } }, trainer ? "End the training" : "End the interview")));
  document.body.classList.add("talking");

  function state(name, words) {
    stage.dataset.state = name;
    mood.textContent = words;
    mic.textContent = wanted ? "Pause" : "Speak";
    mic.disabled = !Listener || name === "talking" || name === "thinking";
    send.disabled = again.disabled = skip.disabled = name === "talking" || name === "thinking";
    mic.hidden = send.hidden = again.hidden = skip.hidden = name === "review";
    retry.hidden = onward.hidden = name !== "review";
    text.readOnly = wanted || name === "review" || name === "thinking";
  }
  function trouble(words) { problem.textContent = words; problem.hidden = !words; }

  /* ---------- Genie speaks ---------- */
  const english = () => (window.speechSynthesis?.getVoices() || []).filter((v) => v.lang.startsWith("en"));
  function fillVoices() {
    const rank = (v) => (v.localService ? 0 : 10) + (v.lang.replace("_", "-") === "en-IN" ? 0 : v.lang.includes("GB") ? 1 : 2);        // a voice of this computer first, and an Indian one first
    const all = english().sort((a, b) => rank(a) - rank(b));
    voices.replaceChildren(...all.map((v) => el("option", { value: v.voiceURI }, `${v.name.replace(/ - English.*/, "")}${v.localService ? "" : " (online)"}`)));
    const saved = localStorage.getItem("genie-voice");
    if (all.some((v) => v.voiceURI === saved)) voices.value = saved;
    voices.parentElement.hidden = all.length < 2;
  }
  fillVoices();
  window.speechSynthesis?.addEventListener("voiceschanged", fillVoices);

  async function say(words, mine, before = "") {                  // true if nothing else started in the meantime
    line.textContent = words = before + words;
    for (const sentence of words.match(/[^.!?]+[.!?]*/g) || []) {       // long texts stop in the middle in some browsers
      if (turn !== mine) return false;
      await new Promise((done) => {
        if (!window.speechSynthesis || !english().length) return setTimeout(done, 300 + sentence.length * 12);        // no voice: only the text
        const speech = new SpeechSynthesisUtterance(sentence);
        speech.voice = english().find((v) => v.voiceURI === voices.value) || null;
        speech.lang = speech.voice?.lang || "en-IN";
        speech.rate = .95;
        const late = setTimeout(done, 4000 + sentence.length * 130);        // some browsers never say that they have finished
        speech.onend = speech.onerror = () => { clearTimeout(late); done(); };
        say.now = speech;                            // keeps it alive until the end
        speechSynthesis.speak(speech);
      });
    }
    return turn === mine;
  }

  async function ask(before = "") {
    const mine = ++turn, q = run.questions[place];
    stopListening();
    window.speechSynthesis?.cancel();
    trouble("");
    count.textContent = `${run.title}: question ${place + 1} of ${run.questions.length}${follow ? ", second question" : ""}`;
    state("talking", "is speaking");
    showSteps(q);
    if (before && !await say(before, mine)) return;
    if (await say(follow ? q.feedback.next : q.question, mine) && (!trainer || await say(q.coach.slice(0, 2).join(" "), mine, "My tip: "))) { line.textContent = q.question; listen(); }
  }

  /* ---------- the student speaks ---------- */
  function listen() {
    window.speechSynthesis?.cancel();
    trouble("");
    if (!Listener) { state("waiting", "is waiting for your answer"); trouble("This browser cannot listen. Type your answer, or open the page in Chrome or Edge."); text.focus(); return; }
    wanted = true;
    badStarts = 0;
    listenedSince = lastWord = Date.now();
    startEar();
    state("listening", "is listening. Speak now");
  }
  function startEar() {
    const mine = turn, began = Date.now();
    let heard = "";
    kept = text.value.trim();
    ear = new Listener();
    Object.assign(ear, { lang: "en-IN", continuous: true, interimResults: true });
    ear.onresult = (event) => {
      if (turn !== mine || !wanted) return;
      heard = [...event.results].map((r) => r[0].transcript.trim()).join(" ").trim();
      text.value = `${kept} ${heard}`.trim().slice(0, 4000);
      text.scrollTop = text.scrollHeight;
      const time = Date.now();
      spoken += Math.min(time - lastWord, 3000);     // long pauses do not count as speaking
      lastWord = time;
    };
    ear.onerror = ({ error }) => {
      if (error === "no-speech" || error === "aborted") return;
      stopListening();
      state("waiting", "is waiting for your answer");
      trouble({ "not-allowed": "The microphone is blocked. Click the sign beside the web address, allow the microphone, and press Speak.", "service-not-allowed": "This browser does not allow voice recognition. Use Chrome or Edge, or type your answer.",
        "audio-capture": "No microphone was found. Connect one and press Speak, or type your answer.", network: "Voice recognition needs the internet, and it did not answer. Try again, or type your answer." }[error] || "Voice recognition stopped. Press Speak, or type your answer.");
    };
    ear.onend = () => {                              // browsers stop listening after a while, so it starts again
      if (turn !== mine || !wanted) return;
      badStarts = !heard && Date.now() - began < 1000 ? badStarts + 1 : 0;
      if (badStarts > 4) { stopListening(); state("waiting", "is waiting for your answer"); trouble("Voice recognition does not start. Use Chrome or Edge, or type your answer."); return; }
      setTimeout(() => { if (turn === mine && wanted) startEar(); }, 250);
    };
    try { ear.start(); } catch { ear.onerror({ error: "start" }); }
  }
  function stopListening() {
    wanted = false;
    if (ear) { ear.onresult = ear.onend = ear.onerror = null; ear.abort(); ear = null; }
  }

  async function sendAnswer() {
    if (!text.value.trim()) return trouble(Listener ? "I did not hear anything yet. Press Speak and answer the question." : "Type your answer first.");
    const mine = ++turn, answer = text.value.trim(), seconds = Math.min(3600, Math.round(spoken / 1000));
    stopListening();
    state("thinking", "is thinking about your answer");
    trouble("");
    const body = { place, answer, follow, speech: { seconds, fillers: (answer.match(FILLERS) || []).length } };
    try {
      const data = await api(`/interviews/${run.id}/answer`, body);
      if (turn !== mine) return;
      run = data;
    } catch (error) {
      if (turn !== mine) return;
      state("waiting", "is waiting for your answer");
      return trouble(error.message + " Your words are still here. Press “I have finished” again.");
    }
    const q = run.questions[place], feedback = follow ? q.more.feedback : q.feedback;
    if (trainer) return teach(q, feedback, mine);
    showNotes(feedback);
    fresh();
    if (!follow && feedback.next) { follow = true; return ask(feedback.say); }
    if (place + 1 >= run.questions.length) return goodbye(feedback.say);
    next(feedback.say);
  }
  // The coach says what to change and waits: again, or the next question
  async function teach(q, feedback, mine) {
    state("talking", "is speaking");
    review.replaceChildren(feedbackBox(q));
    const done = await say(`${feedback.score} of 10 points. ${feedback.good[0] || ""} ${feedback.better[0] ? "Now change this: " + feedback.better[0] : "I have nothing to change."}`, mine);
    if (done) { line.textContent = q.question; state("review", feedback.score >= 8 ? "Very good. Go on to the next question" : "Try it again, or go on"); }
  }
  function fresh() { text.value = kept = ""; spoken = 0; }
  function next(before) { place++; follow = false; fresh(); ask(before); }

  async function goodbye(before = "") {
    const mine = ++turn;
    stopListening();
    state("talking", "is speaking");
    const done = await say(`${before} ${trainer ? "That was the last question of this training. Well done" : "That was my last question. Thank you for your time"}${first ? ", " + first : ""}. Here is your result.`.trim(), mine);
    if (done) { leave(); onEnd(); }
  }
  function leave() {
    over = true;
    turn++;
    stopListening();
    window.speechSynthesis?.cancel();
    window.speechSynthesis?.removeEventListener("voiceschanged", fillVoices);
    clearInterval(clock);
    document.body.classList.remove("talking");
  }
  addEventListener("pagehide", () => { if (!over) leave(); });
  document.addEventListener("visibilitychange", () => { if (document.hidden && wanted) { stopListening(); state("waiting", "Paused, because you left this page"); } });       // never listens in the background

  /* ---------- Genie Coach ---------- */
  let tipSince = 0;
  function showSteps(q) {
    steps.replaceChildren(el("h3", {}, "What to do"), list(follow ? ["This question is about your last answer.", "Answer it directly in your first sentence.", "Add one detail that you have not said yet."] : q.coach, "ol"));
  }
  function showNotes(f) {
    notes.replaceChildren(el("h3", {}, `Your last answer: ${f.score} of 10`), list([f.good[0] && "Good: " + f.good[0], f.better[0] && "Change this: " + f.better[0]].filter(Boolean)));
  }
  function tip() {
    const said = text.value, words = wordsIn(said), seconds = spoken / 1000, speed = seconds >= 12 ? words / seconds * 60 : 0, silent = (Date.now() - lastWord) / 1000;
    const bad = (said.match(FILLERS) || []).map((w) => w.toLowerCase()), most = bad.sort((a, b) => bad.filter((w) => w === a).length - bad.filter((w) => w === b).length).at(-1);
    meters.replaceChildren(...[["Time", `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`], ["Words a minute", speed ? Math.round(speed) : "–"], ["Filler words", bad.length]].map(([name, value]) => el("div", {}, el("dt", {}, name), el("dd", {}, value))));
    const mode = stage.dataset.state;
    if (mode === "talking") return "Listen to Genie. Look at the screen and sit straight.";
    if (mode === "thinking") return "Well done. Take a breath.";
    if (mode === "review") return "Read what to change. Then say the answer again, better than before.";
    if (mode === "waiting") return words ? "Press Speak to go on, or “I have finished” to send your answer." : "Press Speak when you are ready.";
    if (!words) return silent < 7 ? "Think for a moment, then start with one short, clear sentence." : "No hurry. Start with the first point of the list below.";
    if (seconds > 100) return "This is long enough. Say one last sentence and press “I have finished”.";
    if (silent > 5) return words < 40 ? "Go on. Tell more, or give an example." : "Have you said everything? Then press “I have finished”.";
    if (speed > 175) return "You speak fast. Slow down and pause after each sentence.";
    if (bad.length > 2) return `You often say “${most}”. Take a short, silent pause instead.`;
    if (words > 50 && !EXAMPLE.test(said)) return "Now add a real example, if possible with a number.";
    if (speed && speed < 85) return "Speak a little faster, and with a clear voice.";
    return words < 50 ? "Good start. Go on." : "Very good. Finish with the result, or with what you learned.";
  }
  const clock = setInterval(() => {
    if (!coached) return;
    const words = tip();
    if (words !== now.textContent && (Date.now() - tipSince > 3500 || stage.dataset.state !== "listening")) { now.textContent = words; tipSince = Date.now(); }       // a tip stays long enough to be read
  }, 500);

  const hour = new Date().getHours();
  ask(`Good ${hour < 12 ? "morning" : hour < 17 ? "afternoon" : "evening"}${first ? ", " + first : ""}. I am Genie, your ${trainer ? "coach" : isTechnical ? "technical interviewer" : "interviewer"} today. Let us start.`);
}

// The advice at the end, from all spoken answers
function coachReport() {
  const answers = run.questions.flatMap((q) => [q, q.more]).filter((a) => a?.feedback), voice = answers.filter((a) => a.speech?.seconds >= 5);
  if (!voice.length) return null;
  const sum = (get) => voice.reduce((total, a) => total + get(a), 0), seconds = sum((a) => a.speech.seconds), speed = Math.round(sum((a) => wordsIn(a.answer)) / seconds * 60), fillers = sum((a) => a.speech.fillers), long = seconds / voice.length;
  const weakest = [...answers].sort((a, b) => a.feedback.score - b.feedback.score)[0];
  return el("section", { className: "sheet" }, el("h2", {}, "What Genie Coach says"), list([
    speed > 175 ? `You speak fast: about ${speed} words a minute. Aim for 110 to 160 and pause after each sentence.` : speed < 85 ? `You speak slowly: about ${speed} words a minute. Aim for 110 to 160.` : `Your speed is good: about ${speed} words a minute.`,
    fillers > voice.length ? `You used ${fillers} filler words, such as “basically” or “actually”. Take a silent pause instead.` : "You used very few filler words. Well done.",
    long < 25 ? `Your answers are short: about ${Math.round(long)} seconds. Aim for 45 to 90 seconds and add an example.` : long > 100 ? `Your answers are long: about ${Math.round(long)} seconds. Stop after 90 seconds.` : `The length is good: about ${Math.round(long)} seconds for each answer.`,
    `Practice this one first: “${weakest.question}”${weakest.feedback.better[0] ? " " + weakest.feedback.better[0] : ""}`]));
}

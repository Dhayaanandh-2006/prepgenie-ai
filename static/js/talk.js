// The spoken interview. Genie HR asks aloud and replies like an interviewer. Genie Coach trains one question at a time, as often as you like.
// voice.js speaks and listens. Used by interview.js.
const FILLERS = /\b(um+|uh+|hm+|er+|basically|actually|you know|i mean|kind of|sort of)\b/gi;
const EXAMPLE = /\d|for example|for instance|such as|project|when i |when we |once /i;
const wordsIn = (text) => text.trim() ? text.trim().split(/\s+/).length : 0;
// Short sentences that are meant for Genie and are no answer
const WISHES = { again: /\b(repeat|say (that|it) again|once more|pardon|come again|did not (hear|understand)|didn.t (hear|understand|get))\b/i, wait: /\b(one (moment|second|minute)|let me think|give me (a|some)|wait a)\b/i, skip: /\b(skip|next question|pass this|(don.t|do not) know( the answer| this)?\W*$)/i };
const PATIENCE = { easy: 4500, medium: 3500, strict: 2800 };       // so many milliseconds of silence mean: the answer is complete
const oneOf = (list) => list[Math.floor(Math.random() * list.length)];

function talkRoom({ trainer, coached, level, handsFree, onEnd }) {
  const first = (document.body.dataset.name || "").split(" ")[0], isTechnical = run.title.startsWith("Technical");
  const who = trainer ? "Genie Coach" : isTechnical ? "Genie Technical HR" : "Genie HR";
  let place = Math.max(0, run.questions.findIndex((q) => !q.feedback)), follow = false, turn = 0, over = false, listening = false, helped = false, asking = "";       // asking: the question, while Genie speaks it

  /* ---------- the page ---------- */
  const genie = () => document.getElementById("genie").content.firstElementChild.cloneNode(true);
  const count = el("p", { className: "muted" }), mood = el("p", { className: "hr-mood", role: "status" }), line = el("p", { className: "hr-line", "aria-live": "polite" });
  const text = el("textarea", { rows: 3, maxLength: 4000, "aria-label": "Your answer", placeholder: "Your words appear here. You can also type." });
  const mic = el("button", { type: "button", className: "mic", onclick: () => { if (listening) return pause("Paused"); if (asking) line.textContent = asking; listen(); } });
  const send = el("button", { type: "button", onclick: sendAnswer }, "I have finished");
  const again = el("button", { type: "button", className: "quiet", onclick: () => ask() }, "Say it again");
  const skip = el("button", { type: "button", className: "quiet", onclick: () => skipOne() }, "Skip");
  const retry = el("button", { type: "button", onclick: () => { fresh(); review.replaceChildren(); ask("Let's try it again."); } }, "Try again");
  const onward = el("button", { type: "button", className: "quiet", onclick: () => { review.replaceChildren(); skipOne(); } }, "Next question →");
  const review = el("div", { className: "review" }), problem = el("p", { className: "verdict bad", role: "alert", hidden: true });
  const waves = el("div", { className: "waves", "aria-hidden": "true" }, [.45, .75, 1, .6, .9, .5, .8, .4].map((part) => { const bar = el("i"); bar.style.setProperty("--part", part); return bar; }));
  const talkLog = el("div", { className: "talk-log" }), talkBox = el("details", { className: "sheet talk-history", hidden: true }, el("summary", {}, "What you both said"), talkLog);
  const stage = el("section", { className: "sheet hr-stage" + (trainer ? " trainer" : "") },
    el("div", { className: "call" }, count, el("div", { className: "hr-face" }, genie()), el("strong", { className: "call-name" }, who), mood, waves),
    line, text, problem, el("div", { className: "talk-buttons" }, mic, send, again, skip, retry, onward), review);
  const now = el("p", { className: "coach-now", role: "status" }), steps = el("div"), meters = el("dl", { className: "coach-meters" }), notes = el("div", { className: "coach-notes" });
  const coach = el("aside", { className: "sheet coach", "aria-label": "Genie Coach" }, el("header", {}, genie(), el("div", {}, el("strong", {}, trainer ? "Live tips" : "Genie Coach"), el("span", { className: "muted" }, trainer ? "While you speak" : "Only you can see this"))), now, meters, steps, notes);
  box.replaceChildren(el("div", { className: "talk-room" + (coached ? "" : " alone") }, stage, coached ? coach : null), talkBox,
    el("div", { className: "actions" }, el("button", { type: "button", className: "quiet", onclick: () => { leave(); onEnd(); } }, trainer ? "End the training" : "End the interview")));
  document.body.classList.add("talking");

  function state(name, words) {
    const busy = name === "talking" || name === "thinking";
    stage.dataset.state = name;
    mood.textContent = words;
    mic.textContent = listening ? "Pause" : name === "talking" && asking ? "Answer now" : "Speak";
    mic.disabled = busy && !(name === "talking" && asking);          // you may interrupt the question, like in real life
    send.disabled = again.disabled = skip.disabled = busy;
    mic.hidden = send.hidden = again.hidden = skip.hidden = name === "review";
    retry.hidden = onward.hidden = name !== "review";
    text.readOnly = listening || name === "review" || name === "thinking";
  }
  function trouble(words) { problem.textContent = words; problem.hidden = !words; }
  function note(mine, words) {
    if (!words) return;
    talkLog.append(el("p", { className: mine ? "bubble-me" : "bubble-helper" }, words));
    talkBox.hidden = false;
    talkLog.scrollTop = talkLog.scrollHeight;
  }

  /* ---------- Genie speaks ---------- */
  const mouth = makeMouth(trainer ? "coach" : isTechnical ? "technical" : "hr", (level) => { stage.style.setProperty("--mouth", level.toFixed(2)); stage.style.setProperty("--level", level.toFixed(2)); });
  async function say(words, mine, shown = words) {      // true if nothing else started in the meantime
    if (!words) return turn === mine;
    line.textContent = shown;
    note(false, words);
    return mouth.speak(words, () => turn === mine);
  }
  async function ask(before = "") {
    const mine = ++turn, q = run.questions[place], question = follow ? q.feedback.next : q.question, tip = trainer ? `Here's my tip. ${q.coach.slice(0, 2).join(" ")}` : "";
    stopEars();
    mouth.stop();
    trouble("");
    helped = false;
    asking = question;
    count.textContent = `${run.title}: question ${place + 1} of ${run.questions.length}${follow ? ", second question" : ""}`;
    state("talking", "is speaking");
    showSteps(q);
    mouth.prepare(`${question} ${tip}`);                // made while the first sentence is spoken
    if (await say(before, mine) && await say(question, mine) && await say(tip, mine)) { line.textContent = question; listen(); }
  }

  /* ---------- the student speaks ---------- */
  const events = {
    onText: (words) => { text.value = words.slice(0, 4000); text.scrollTop = text.scrollHeight; },
    onLevel: (level) => stage.style.setProperty("--level", level.toFixed(2)),
    onError: (words) => { listening = false; ears.stop(); state("waiting", "is waiting for your answer"); trouble(words); },
    address: () => `/api/voice/listen/${run.id}/${place}`,
  };
  const ears = usesOwnEars() ? ownEars(events) : browserEars(events);
  function listen() {
    turn++;
    asking = "";
    mouth.stop();
    trouble("");
    listening = true;
    state("listening", "is listening. Speak now");
    ears.start(text.value.trim());
  }
  function stopEars() { asking = ""; listening = false; ears.stop(); }
  function pause(words) { listening = false; ears.stop(true); state("waiting", words); }

  // Like a real person: Genie notices the end of your answer, and waits longer after "and", "because" or a comma.
  function notice() {
    if (!listening || !handsFree || ears.waiting) return;
    const said = text.value.trim(), words = wordsIn(said), silent = Date.now() - ears.lastVoice;
    const wish = words && words < 13 && silent > 1500 && Object.keys(WISHES).find((name) => WISHES[name].test(said));
    if (wish) return grant(wish);
    if (words >= 6) {
      const limit = PATIENCE[level] + (words < 15 ? 1500 : 0) + (/(\b(and|so|but|because|the|a|an|to|of|with|for|um+|uh+|like|basically|then|or|is|was|my)|,|…)\W*$/i.test(said) ? 3000 : 0);
      if (silent > limit) sendAnswer();
      else mood.textContent = silent > limit - 1800 ? "will answer now. Go on if you want to say more" : "is listening";
    } else if (silent > 11000 && !helped) {
      helped = true;
      comfort(level === "strict" ? "I'm waiting for your answer." : oneOf(["Take your time. Just start with the first thing that comes to your mind.", "No hurry. You can begin whenever you're ready."]));
    }
  }
  async function comfort(words) {
    const mine = ++turn, question = line.textContent;
    stopEars();
    state("talking", "is speaking");
    if (await say(words, mine)) { line.textContent = question; listen(); }
  }
  function grant(wish) {
    note(true, text.value);
    fresh();
    if (wish === "again") return ask(oneOf(["Of course.", "Sure, no problem."]));
    if (wish === "wait") return comfort("Sure, take your time.");
    skipOne(level === "strict" ? "All right. Let's move on." : "That's okay. Nobody knows everything. Let's move on.");
  }

  async function sendAnswer() {
    const mine = ++turn;
    state("thinking", "is thinking about your answer");
    trouble("");
    listening = false;
    await ears.stop(true);                              // the last words are still being read
    if (turn !== mine) return;
    const answer = text.value.trim(), seconds = Math.min(3600, Math.round(ears.spoken / 1000));
    if (!answer) { state("waiting", "is waiting for your answer"); return trouble("I did not hear anything yet. Press Speak and answer the question, or type your answer."); }
    note(true, answer);
    const sound = mouth.speak(level === "strict" ? "Okay." : oneOf(["Mm, okay.", "I see.", "Right.", "Okay, thank you."]), () => turn === mine);       // people react at once, and think then
    try {
      const data = await api(`/interviews/${run.id}/answer`, { place, answer, follow, speech: { seconds, fillers: (answer.match(FILLERS) || []).length } });
      if (turn !== mine) return;
      run = data;
    } catch (error) {
      if (turn !== mine) return;
      state("waiting", "is waiting for your answer");
      return trouble(error.message + " Your words are still here. Press “I have finished” again.");
    }
    const q = run.questions[place], feedback = follow ? q.more.feedback : q.feedback;
    if (trainer) { await sound; return teach(q, feedback, mine); }
    mouth.prepare(feedback.say);
    await sound;
    if (turn !== mine) return;
    showNotes(feedback);
    fresh();
    if (!follow && feedback.next) { follow = true; return ask(feedback.say); }
    skipOne(feedback.say);
  }
  // The coach says what to change and waits: again, or the next question
  async function teach(q, feedback, mine) {
    state("talking", "is speaking");
    review.replaceChildren(feedbackBox(q));
    const done = await say(`${feedback.score >= 8 ? "Very good!" : feedback.score >= 5 ? "Not bad." : "We can do better."} That's ${feedback.score} out of 10. ${feedback.good[0] || ""} ${feedback.better[0] ? "Now change this. " + feedback.better[0] : ""}`, mine);
    if (done) { line.textContent = q.question; state("review", feedback.score >= 8 ? "Go on to the next question" : "Try it again, or go on"); }
  }
  function fresh() { text.value = ""; ears.spoken = 0; }
  function skipOne(before = "") {                       // to the next question, or to the end
    if (place + 1 >= run.questions.length) return goodbye(before);
    place++;
    follow = false;
    fresh();
    ask(before || oneOf(["Next question.", "Let's go on.", ""]));
  }
  async function goodbye(before = "") {
    const mine = ++turn;
    stopEars();
    mouth.stop();
    state("talking", "is speaking");
    const name = first ? ", " + first : "", done = await say(`${before} ${trainer ? `That was the last question for today. Well done${name}.` : `That was my last question. Thank you for your time${name}. It was nice talking to you.`} Here's your result.`.trim(), mine);
    if (done) { leave(); onEnd(); }
  }
  function leave() {
    over = true;
    turn++;
    stopEars();
    mouth.close();
    clearInterval(clock);
    document.body.classList.remove("talking");
  }
  addEventListener("pagehide", () => { if (!over) leave(); });
  document.addEventListener("visibilitychange", () => { if (document.hidden && listening) pause("Paused, because you left this page"); });       // never listens in the background

  /* ---------- Genie Coach ---------- */
  let tipSince = 0;
  function showSteps(q) {
    steps.replaceChildren(el("h3", {}, "What to do"), list(follow ? ["This question is about your last answer.", "Answer it directly in your first sentence.", "Add one detail that you have not said yet."] : q.coach, "ol"));
  }
  function showNotes(f) {
    notes.replaceChildren(el("h3", {}, `Your last answer: ${f.score} of 10`), list([f.good[0] && "Good: " + f.good[0], f.better[0] && "Change this: " + f.better[0]].filter(Boolean)));
  }
  function tip() {
    const said = text.value, words = wordsIn(said), seconds = ears.spoken / 1000, speed = seconds >= 12 ? words / seconds * 60 : 0, silent = (Date.now() - ears.lastVoice) / 1000;
    const bad = (said.match(FILLERS) || []).map((w) => w.toLowerCase()), most = bad.sort((a, b) => bad.filter((w) => w === a).length - bad.filter((w) => w === b).length).at(-1);
    meters.replaceChildren(...[["Time", `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`], ["Words a minute", speed ? Math.round(speed) : "–"], ["Filler words", bad.length]].map(([name, value]) => el("div", {}, el("dt", {}, name), el("dd", {}, value))));
    const mode = stage.dataset.state;
    if (mode === "talking") return "Listen to Genie. Look at the screen and sit straight.";
    if (mode === "thinking") return "Well done. Take a breath.";
    if (mode === "review") return "Read what to change. Then say the answer again, better than before.";
    if (mode === "waiting") return words ? "Press Speak to go on, or “I have finished” to send your answer." : "Press Speak when you are ready.";
    if (!words) return silent < 7 ? "Think for a moment, then start with one short, clear sentence." : "No hurry. Start with the first point of the list below.";
    if (seconds > 100) return "This is long enough. Say one last sentence and press “I have finished”.";
    if (silent > 3 && !handsFree) return words < 40 ? "Go on. Tell more, or give an example." : "Have you said everything? Then press “I have finished”.";
    if (speed > 175) return "You speak fast. Slow down and pause after each sentence.";
    if (bad.length > 2) return `You often say “${most}”. Take a short, silent pause instead.`;
    if (words > 50 && !EXAMPLE.test(said)) return "Now add a real example, if possible with a number.";
    if (speed && speed < 85) return "Speak a little faster, and with a clear voice.";
    return words < 50 ? "Good start. Go on." : "Very good. Finish with the result, or with what you learned.";
  }
  const clock = setInterval(() => {
    notice();
    if (!coached || over) return;
    const words = tip();
    if (words !== now.textContent && (Date.now() - tipSince > 3500 || stage.dataset.state !== "listening")) { now.textContent = words; tipSince = Date.now(); }       // a tip stays long enough to be read
  }, 300);

  const hour = new Date().getHours(), hello = `Good ${hour < 12 ? "morning" : hour < 17 ? "afternoon" : "evening"}${first ? ", " + first : ""}.`;
  ask(trainer ? `${hello} I'm Genie, your coach. We'll go through this together, one question at a time.`
    : level === "strict" ? `${hello} I'm Genie, and I'm your interviewer today. We don't have much time, so please be exact.`
      : `${hello} I'm Genie, and I'm your ${isTechnical ? "technical interviewer" : "interviewer"} today. It's nice to meet you. Relax, and just talk to me.`);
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

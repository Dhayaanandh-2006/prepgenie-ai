// The live dots at the top of the home page, and the row of tutorial videos.
const mixedQuotes = QUOTES.map((quote) => [Math.random(), quote]).sort((a, b) => a[0] - b[0]).map(([, quote]) => quote);      // another order on each visit
Dots.hero(document.querySelector(".hero"), document.getElementById("dot-word"),
  ["PrepGenie", Dots.PICTURES.cap, "Practice", ...mixedQuotes, "Get placed"]);

(function () {
  const row = document.getElementById("slides"), slides = [...row.children], calmed = matchMedia("(prefers-reduced-motion: reduce)");
  const marks = slides.map((slide, i) => el("button", { type: "button", "aria-label": `Video ${i + 1}: ${slide.querySelector("strong").textContent}`, onclick: () => show(i) }));
  document.getElementById("slide-dots").append(...marks);
  let now = -1, onScreen = false;

  function show(i) {
    i = (i + slides.length) % slides.length;                 // after the last video comes the first
    row.scrollTo({ left: slides[i].offsetLeft - row.offsetLeft - (row.clientWidth - slides[i].clientWidth) / 2 });
  }
  function play() {                                          // only the video in the middle plays
    slides.forEach((slide, i) => {
      const video = slide.querySelector("video");
      if (i === now && onScreen && !calmed.matches) video.play().catch(() => {});
      else video.pause();
    });
  }
  function find() {
    const middle = row.scrollLeft + row.clientWidth / 2;
    const gap = (slide) => Math.abs(slide.offsetLeft - row.offsetLeft + slide.clientWidth / 2 - middle);
    const near = slides.reduce((best, slide, i) => (gap(slide) < gap(slides[best]) ? i : best), 0);
    if (near === now) return;
    now = near;
    slides.forEach((slide, i) => {
      slide.classList.toggle("now", i === now);
      marks[i].setAttribute("aria-current", i === now);
      if (i === now) slide.querySelector("video").currentTime = 0;     // each tutorial starts from its beginning
    });
    play();
  }
  document.getElementById("slide-back").onclick = () => show(now - 1);
  document.getElementById("slide-next").onclick = () => show(now + 1);
  row.addEventListener("keydown", (event) => {
    const move = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (move && event.target === row) { event.preventDefault(); show(now + move); }
  });
  row.addEventListener("scroll", () => requestAnimationFrame(find), { passive: true });
  new IntersectionObserver(([entry]) => { onScreen = entry.isIntersecting; play(); }, { threshold: 0.35 }).observe(row);
  find();
})();

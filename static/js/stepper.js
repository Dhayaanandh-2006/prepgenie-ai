// One question at a time, with a row of numbers to jump to any question. Used by the mock test and the practice pages.
// items: the questions. draw(item, number) gives the card; it is made once and then kept, so nothing that was typed is lost.
// look(item) gives the class names of its number. onShow(item, before) runs when another question opens.
function stepper({ items, draw, look = () => "", onShow, start = 0, label = "Questions" }) {
  const cards = new Map(), place = el("div");
  const numbers = el("div", { className: "numbers", role: "group", "aria-label": label },
    items.map((item, i) => el("button", { type: "button", onclick: () => show(i) }, String(i + 1))));
  let at = -1;

  function show(i) {
    if (i < 0 || i >= items.length || i === at) return;
    const before = items[at];
    at = i;
    if (!cards.has(items[i])) cards.set(items[i], draw(items[i], i + 1));
    place.replaceChildren(cards.get(items[i]));
    refresh();
    const button = numbers.children[i];                                // keep the number in view, without moving the page
    if (numbers.scrollHeight > numbers.clientHeight) numbers.scrollTop = button.offsetTop - numbers.clientHeight / 2;
    if (numbers.scrollWidth > numbers.clientWidth) numbers.scrollLeft = button.offsetLeft - numbers.clientWidth / 2;
    onShow?.(items[i], before);
  }

  function refresh() {
    items.forEach((item, i) => {
      const button = numbers.children[i], words = look(item);
      button.className = words;
      button.setAttribute("aria-label", `Question ${i + 1}${words ? ", " + words : ""}`);
      if (i === at) button.setAttribute("aria-current", "true"); else button.removeAttribute("aria-current");
    });
  }

  if (items.length) show(Math.min(start, items.length - 1));
  return { numbers, place, show, refresh, next: () => show(at + 1), back: () => show(at - 1), at: () => at, item: () => items[at], card: (item) => cards.get(item) };
}

const clockText = (seconds) => `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;

// Search in the formula sheets, and print them.
const find = document.getElementById("find"), parts = [...document.querySelectorAll(".sheet-part")];
document.getElementById("print").onclick = () => print();
find.oninput = () => {
  const word = find.value.trim().toLowerCase();
  for (const part of parts) {
    const cards = [...part.querySelectorAll("article")];
    for (const card of cards) card.hidden = !card.textContent.toLowerCase().includes(word);
    part.hidden = cards.every((card) => card.hidden);
  }
  document.getElementById("nothing").hidden = parts.some((part) => !part.hidden);
};

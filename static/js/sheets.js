// Search in the formula sheets, and download them as a PDF. After a search, the PDF has only the found sheets.
const find = document.getElementById("find"), parts = [...document.querySelectorAll(".sheet-part")];
document.getElementById("download").onclick = ({ target }) => downloadPdf(target, "Formula sheets", document.getElementById("sheets"));
find.oninput = () => {
  const word = find.value.trim().toLowerCase();
  for (const part of parts) {
    const cards = [...part.querySelectorAll("article")];
    for (const card of cards) card.hidden = !card.textContent.toLowerCase().includes(word);
    part.hidden = cards.every((card) => card.hidden);
  }
  document.getElementById("nothing").hidden = parts.some((part) => !part.hidden);
};

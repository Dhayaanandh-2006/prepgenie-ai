// Search in the list of students.
const find = document.getElementById("find"), rows = [...document.querySelectorAll("#rows tr")];
if (find && rows.length) find.oninput = () => {
  const words = find.value.toLowerCase().split(/\s+/).filter(Boolean);
  for (const row of rows) row.hidden = !words.every((word) => row.textContent.toLowerCase().includes(word));
  document.getElementById("nothing").hidden = rows.some((row) => !row.hidden);
};

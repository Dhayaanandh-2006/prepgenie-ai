// "Download PDF": turns a part of the page into simple blocks (headings, lines, lists, code, tables). The server makes the file.
function pdfBlocks(node, out = []) {
  const add = (kind, text) => { if (text.trim()) out.push([kind, text]); };
  for (const child of node.childNodes) {
    if (child.nodeType === Node.TEXT_NODE) { add("p", child.textContent.replace(/\s+/g, " ")); continue; }
    if (child.nodeType !== Node.ELEMENT_NODE || child.hidden || child.matches("button, input, select, textarea, label, svg, canvas, script, .no-print, .actions")) continue;
    const lines = child.matches(".lines, pre") ? child.textContent : child.textContent.replace(/\s+/g, " ").trim();
    if (/^H[1-4]$/.test(child.tagName)) add(child.tagName.toLowerCase(), lines);
    else if (child.tagName === "SUMMARY") add("h3", lines);
    else if (child.tagName === "TABLE") out.push(["table", [...child.rows].map((row) => [...row.cells].map((cell) => cell.textContent.trim()))]);
    else if (child.tagName === "PRE") add("pre", lines);
    else if (child.tagName === "LI" && !child.querySelector("p, ul, ol, pre, table")) add("li", lines);
    else if (child.tagName === "DIV" && child.firstElementChild?.tagName === "DT") add("li", [...child.children].map((part) => part.textContent.trim()).join(": "));
    else if (!child.querySelector("p, li, dt, dl, pre, table, div, section, article, h1, h2, h3, h4, summary")) add("p", lines);
    else pdfBlocks(child, out);
  }
  return out;
}

async function downloadPdf(button, title, node) {
  const words = button.textContent;
  button.disabled = true;
  button.textContent = "Making the PDF…";
  try {
    const reply = await fetch("/api/pdf", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ title, blocks: pdfBlocks(node) }) });
    if (!reply.ok) throw new Error((await reply.json().catch(() => ({}))).error || "The PDF could not be made. Try again.");
    const link = el("a", { href: URL.createObjectURL(await reply.blob()), download: title.replace(/[^\w -]+/g, "").trim() + ".pdf" });
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
  } catch (error) { toast(error instanceof TypeError ? "The server is not running. Start it with: python app.py" : error.message); }
  button.disabled = false;
  button.textContent = words;
}

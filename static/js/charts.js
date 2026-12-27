// A horizontal bar chart from 0% to 100%. One colour, because there is only one kind of data.
// The same numbers are always shown in a table too, for screen readers.

function percentChart(rows, label) {             // rows: [{name, value, detail}]
  const canvas = el("canvas", { role: "img", "aria-label": label + ". The table below has the same numbers." });
  const holder = el("div", { className: "chart" }, canvas);
  holder.style.height = rows.length * 38 + 50 + "px";
  let chart;

  function draw() {
    const css = getComputedStyle(document.documentElement);
    const colour = (name) => css.getPropertyValue(name).trim();
    chart?.destroy();
    chart = new Chart(canvas, {
      type: "bar",
      data: { labels: rows.map((r) => r.name), datasets: [{ data: rows.map((r) => r.value * 100), backgroundColor: colour("--pen"), borderRadius: 4, maxBarThickness: 18 }] },
      options: {
        indexAxis: "y", maintainAspectRatio: false,
        plugins: { legend: { display: false }, tooltip: { displayColors: false, callbacks: { label: (item) => `${Math.round(item.raw)}% (${rows[item.dataIndex].detail})` } } },
        scales: {
          x: { min: 0, max: 100, ticks: { stepSize: 25, color: colour("--muted"), callback: (v) => v + "%" }, grid: { color: colour("--form-soft") }, border: { display: false } },
          y: { ticks: { color: colour("--ink"), font: { family: "Segoe UI, sans-serif", size: 14 }, callback(v) { const name = this.getLabelForValue(v); return name.length > 22 ? name.slice(0, 21) + "…" : name; } }, grid: { display: false } },
        },
      },
    });
  }
  requestAnimationFrame(draw);                    // wait until the canvas is on the page
  document.addEventListener("themechange", draw);
  return holder;
}

// One value over time. points: [[day, value]], oldest first. One line, so it needs no legend. The list below has the same numbers.
function trendChart(title, points, { min, max, good }) {
  const canvas = el("canvas", { role: "img", "aria-label": `${title}: from ${points[0][1]} to ${points.at(-1)[1]}. The list below has the same numbers.` }), last = points.length - 1;
  let chart;
  function draw() {
    const css = getComputedStyle(document.documentElement), colour = (name) => css.getPropertyValue(name).trim();
    chart?.destroy();
    chart = new Chart(canvas, {
      type: "line",
      data: { labels: points.map(([day]) => day), datasets: [{ data: points.map(([, value]) => value), borderColor: colour("--pen"), backgroundColor: colour("--pen"), borderWidth: 2, tension: 0, pointRadius: (c) => (c.dataIndex === last ? 5 : 3), pointHoverRadius: 6, pointHitRadius: 18 }] },
      options: {
        maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
        plugins: { legend: { display: false }, tooltip: { displayColors: false } },
        scales: { x: { display: false }, y: { min, max, ticks: { maxTicksLimit: 4, color: colour("--muted") }, grid: { color: colour("--form-soft") }, border: { display: false } } },
      },
    });
  }
  requestAnimationFrame(draw);
  document.addEventListener("themechange", draw);
  return el("figure", { className: "trend" }, el("figcaption", {}, el("span", {}, title), el("strong", {}, String(points[last][1])), el("small", { className: "muted" }, good)), el("div", {}, canvas));
}

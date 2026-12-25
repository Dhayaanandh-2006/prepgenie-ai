const dollars = (value) => "$" + value.toFixed(value && value < 0.01 ? 4 : 2);
const amount = (value) => value.toLocaleString("en-IN");

load(document.getElementById("usage"), async () => {
  const data = await api("/usage");
  const free = data.provider === "free";
  return [
    el("section", { className: "sheet marks" }, el("p", {}, `Using ${data.model}`),
      free ? el("p", {}, "The free option runs on your laptop, so it costs nothing.")
        : [el("p", { className: "big" }, `${dollars(data.today)} today`),
          el("progress", { max: data.limit || 1, value: data.today, "aria-label": "Part of today's limit used" }),
          el("p", {}, `New questions stop at ${dollars(data.limit)} a day. The day starts at midnight UTC (5:30 am in India).`)]),
    data.total.calls ? el("section", { className: "sheet" }, el("h2", {}, "All calls so far"),
      table(["Step", "Calls", "Tokens in", "Tokens out", "Searches", "Cost"],
        [...data.purposes, { purpose: "Total", ...data.total }].map((p) => [p.purpose, amount(p.calls), amount(p.input_tokens), amount(p.output_tokens), amount(p.searches), dollars(p.cost)]), [1, 2, 3, 4, 5]),
      el("p", { className: "muted" }, "Costs are estimates. Your Claude Console shows the exact bill."))
      : stateBox("empty", "No API calls yet."),
  ];
});

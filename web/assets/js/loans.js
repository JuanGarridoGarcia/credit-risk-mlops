// The loans: a map of the 300 loans (expected against real return) and one card per loan.
"use strict";

site.start("The loans", ({ demo, about }) => {
  const { h, pct, month, LABELS } = site;
  const loans = demo.loans;
  const order = { missed_opportunity: 0, good_skip: 1, good_buy: 2, bad_buy: 3 };
  const fill = { good_buy: "#0b7a57", bad_buy: "#bf4526", good_skip: "#7fcfab", missed_opportunity: "#b9cdc5" };

  const W = 820, H = 560, l = 64, r = 20, t = 20, b = 56;
  const xs = loans.map((x) => x.at_the_time.expected_return);
  const ys = loans.map((x) => x.decision.annual_return);
  const X0 = Math.floor(Math.min(...xs) * 20) / 20, X1 = Math.ceil(Math.max(...xs) * 20) / 20;
  const Y0 = Math.floor(Math.min(...ys) * 4) / 4, Y1 = Math.ceil(Math.max(...ys) * 10) / 10;
  const sx = (v) => l + ((v - X0) / (X1 - X0)) * (W - l - r);
  const sy = (v) => t + ((Y1 - v) / (Y1 - Y0)) * (H - t - b);
  const grid = [];
  for (let v = X0; v <= X1 + 1e-9; v += 0.05) grid.push(
    h("line", { x1: sx(v), x2: sx(v), y1: t, y2: H - b, stroke: "#e3efe9" }),
    h("text", { x: sx(v), y: H - b + 22, "font-size": 13, "text-anchor": "middle", fill: "#3c5a52" }, `${Math.round(v * 100)}%`));
  for (let v = Y0; v <= Y1 + 1e-9; v += 0.25) grid.push(
    h("line", { x1: l, x2: W - r, y1: sy(v), y2: sy(v), stroke: Math.abs(v) < 1e-9 ? "#9fbdb3" : "#e3efe9" }),
    h("text", { x: l - 10, y: sy(v) + 4, "font-size": 13, "text-anchor": "end", fill: "#3c5a52" }, `${Math.round(v * 100)}%`));
  // Where the system and the grade disagreed, the dot has a blue ring, apart from it by a
  // thin white line, and is drawn on top.
  const apart = (x) => x.decision.versus_grade !== "same";
  const dots = [...loans].sort((a, c) => apart(a) - apart(c) || order[a.decision.label] - order[c.decision.label]).map((x) =>
    h("svg:a", { href: `loan.html?id=${x.id}`, "aria-label": `Loan ${x.id}, ${LABELS[x.decision.label].short}${apart(x) ? ", the system and the grade disagreed" : ""}`, "data-loan": x.id, "data-label": x.decision.label, "data-apart": apart(x) ? "" : null },
      h("circle", { cx: sx(x.at_the_time.expected_return), cy: sy(x.decision.annual_return), r: x.decision.model_buys ? 6.5 : 4.5, fill: fill[x.decision.label], stroke: "#ffffff", "stroke-width": apart(x) ? 3 : 1 }),
      apart(x) ? h("circle", { class: "ring", cx: sx(x.at_the_time.expected_return), cy: sy(x.decision.annual_return), r: (x.decision.model_buys ? 6.5 : 4.5) + 2.75, fill: "none", stroke: "var(--blue)", "stroke-width": 2.5 }) : null));
  const axes = [
    h("text", { x: (l + W - r) / 2, y: H - 8, "font-size": 14, "text-anchor": "middle", fill: "#0b2b26" }, "What the system expected to earn, a year"),
    h("text", { x: 16, y: (t + H - b) / 2, "font-size": 14, "text-anchor": "middle", fill: "#0b2b26", transform: `rotate(-90 16 ${(t + H - b) / 2})` }, "What the loan really paid, a year"),
  ];
  const svg = h("svg", { width: "100%", viewBox: `0 0 ${W} ${H}`, role: "group", "aria-label": `Expected against real return for ${loans.length} loans` }, grid, dots, axes);

  const legend = Object.keys(LABELS).map((k) => h("div", { class: "row", style: { gap: "10px" } }, h("span", { class: `chip ${k}` }, LABELS[k].short), h("span", { class: "small muted" }, LABELS[k].key)));
  const map = h("section", { class: "map-wrap", "data-reveal": "" },
    h("figure", { class: "map" }, h("div", { class: "card wide-figure", style: { padding: "16px 16px 8px" } }, svg),
      h("figcaption", {}, h("b", {}, "Fig. 3. "), `${loans.length} loans from ${month(demo.window[0])} to ${month(demo.window[1])}, chosen by a fixed rule so that every kind of case appears. The real mix is in Fig. 2 on the first page.`)),
    h("div", { class: "stack", style: { gap: "16px" } },
      h("div", { class: "hand", style: { fontSize: "34px" } }, "Defaults fall to the floor: they lose almost everything"),
      h("div", { class: "hand dark", style: { fontSize: "34px" } }, "The further right, the more it expected to earn"),
      h("div", { class: "legend" }, legend,
        h("div", { class: "row", style: { gap: "10px", flexWrap: "nowrap" } }, h("span", { class: "chip apart" }, "Disagreed"), h("span", { class: "small muted" }, "the system and the grade made different calls"))),
      h("p", { class: "small muted" }, `${loans.filter(apart).length} loans have a blue ring: there the system and the grade disagreed. Each side wins some of them by chance; the clean test, on every loan of the period, says who wins overall.`),
      h("p", { class: "small muted" }, "Bigger dots were bought by the system. Open any dot or card to see the loan.")));

  const card = (x) => {
    const d = x.decision;
    return h("a", { class: `loan-card${apart(x) ? " apart" : ""}`, href: `loan.html?id=${x.id}`, "data-loan": x.id, "data-label": d.label, "data-apart": apart(x) ? "" : null },
      h("div", { class: "top" }, h("span", { class: "big", style: { fontSize: "22px" } }, x.loan.sub_grade), h("span", { class: `chip ${d.label}` }, LABELS[d.label].short)),
      h("div", { class: "small muted" }, `${Math.round(x.loan.loan_amnt).toLocaleString("en-US")} $ at ${x.loan.int_rate.toFixed(2)}% · ${month(x.listed)}`),
      h("div", { class: "small" }, h("b", {}, "System: "), d.model_buys ? "bought" : "skipped", h("span", { class: "muted" }, " · "), h("b", {}, "Grade: "), d.grade_buys ? "bought" : "skipped"),
      h("div", { class: "nums" },
        h("div", {}, h("div", { class: "big" }, pct(x.at_the_time.pd)), h("div", { class: "label" }, "chance of default")),
        h("div", { style: { textAlign: "right" } }, h("div", { class: "big", style: { color: d.annual_return >= 0 ? "var(--green)" : "var(--red)" } }, pct(d.annual_return)), h("div", { class: "label" }, "real return a year"))));
  };
  const cards = [...loans].sort((a, c) => a.listed.localeCompare(c.listed) || a.id - c.id).map(card);
  const grid4 = h("div", { class: "grid4" }, cards);
  const shown = h("p", { class: "small muted", "aria-live": "polite" });
  const buttons = [["all", "All"], ...Object.keys(LABELS).map((k) => [k, LABELS[k].short]), ["apart", "Disagreed"]].map(([k, t]) =>
    h("button", { type: "button", "aria-pressed": k === "all" ? "true" : "false", "data-filter": k }, t));
  // Cards come 24 at a time; all of them are on the page, the rest wait hidden.
  const STEP = 24;
  let filter = "all";
  let limit = STEP;
  const more = h("button", { type: "button", class: "button dark", style: { alignSelf: "center", border: 0, font: "inherit", cursor: "pointer" } }, "Show more loans");
  const show = () => {
    // "Disagreed" cuts across the four verdicts: it keeps the loans with a blue ring.
    const matching = cards.filter((c) => filter === "all" || c.dataset.label === filter || (filter === "apart" && c.hasAttribute("data-apart")));
    cards.forEach((c) => { c.hidden = true; });
    matching.slice(0, limit).forEach((c) => { c.hidden = false; });
    buttons.forEach((bt) => bt.setAttribute("aria-pressed", String(bt.dataset.filter === filter)));
    shown.textContent = `Showing ${Math.min(limit, matching.length)} of ${matching.length} loans.`;
    more.hidden = limit >= matching.length;
  };
  buttons.forEach((bt) => bt.addEventListener("click", () => { filter = bt.dataset.filter; limit = STEP; show(); }));
  more.addEventListener("click", () => { limit += STEP; show(); });
  show();

  return [
    h("div", {}, h("h1", {}, `${loans.length} real loans, every decision on show`),
      h("p", { class: "sub" }, "Each loan was judged when it was listed, by the models of that month. The good calls and the bad ones are all here, next to what the grade rule would have done.")),
    map,
    h("section", { class: "stack" }, h("div", { class: "row", style: { justifyContent: "space-between" } }, h("h2", {}, "Every loan"), h("div", { class: "filters" }, buttons)), shown, grid4, more),
    site.next(about, 3),
  ];
});

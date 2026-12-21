// How it works: the monthly loop, what the minimum return is, why the comparison is fair, and the clean test.
"use strict";

site.start("How it works", ({ demo, result, about }) => {
  const { h, pct, count, month } = site;
  const sys = result.investors.model, grade = result.investors.grade;
  const [from, to] = demo.window;
  const K = result.k[from];
  const note = site.dollars(result.loans.note);
  const aim = String(result.aim.measured);

  // The loop: five steps on a ring, with what passes between them written on the arrows.
  const loop = () => {
    const w = 640, ht = 600, cx = w / 2, cy = ht / 2 + 10, R = 190;
    const steps = ["Loans arrive", "Two models|judge them", "A rule decides", "Everything|is watched", "Challengers|compete"];
    const links = ["the borrower's file", "PD and LGD", "notes bought", "drift and returns", "new champions"];
    const n = steps.length, ang = steps.map((_, i) => -90 + (i * 360) / n);
    const P = (a, r = R) => [cx + r * Math.cos((a * Math.PI) / 180), cy + r * Math.sin((a * Math.PI) / 180)];
    const parts = [h("defs", {}, h("marker", { id: "lp", markerWidth: 12, markerHeight: 12, refX: 8, refY: 6, orient: "auto", markerUnits: "userSpaceOnUse" }, h("path", { d: "M0,0 L12,6 L0,12 z", fill: "#0b7a57" })))];
    steps.forEach((_, i) => {
      const [x1, y1] = P(ang[i] + 13), [x2, y2] = P(ang[i] + 360 / n - 15);
      parts.push(h("path", { d: `M${x1},${y1} A${R},${R} 0 0 1 ${x2},${y2}`, fill: "none", stroke: "#0b7a57", "stroke-width": 3, "marker-end": "url(#lp)", "data-draw": "" }));
      const key = links[i] === "PD and LGD";
      const [lx, ly] = P(ang[i] + 180 / n);
      const tw = key ? 9.4 * links[i].length + 24 : 7.2 * links[i].length + 18;
      parts.push(h("rect", { x: lx - tw / 2, y: ly - (key ? 17 : 14), width: tw, height: key ? 34 : 28, rx: 17, fill: key ? "#bf4526" : "#ffffff", stroke: key ? "#bf4526" : "#a9c4bb" }),
        h("text", { x: lx, y: ly + 5, "font-size": key ? 17 : 13, "font-weight": key ? 700 : 500, "text-anchor": "middle", fill: key ? "#ffffff" : "#3c5a52" }, links[i]));
    });
    steps.forEach((t, i) => {
      const [x, y] = P(ang[i]); const dark = i === 1 || i === 2;
      parts.push(h("circle", { cx: x, cy: y, r: 28, fill: dark ? "#0b2b26" : "#ffffff", stroke: "#0b2b26", "stroke-width": 2 }),
        h("text", { x, y: y + 9, "font-size": 26, "font-weight": 700, "text-anchor": "middle", fill: dark ? "#7be0b0" : "#0b7a57", style: { fontFamily: "var(--serif)" } }, String(i + 1)));
      const c = Math.cos((ang[i] * Math.PI) / 180), s = Math.sin((ang[i] * Math.PI) / 180);
      const anchor = c > 0.3 ? "start" : c < -0.3 ? "end" : "middle";
      const lines = t.split("|");
      let tx = x, ty = anchor === "middle" ? (s < 0 ? y - 40 : y + 52) : y + 6;
      if (anchor !== "middle") tx = x + (c > 0 ? 40 : -40);
      ty -= 10 * (lines.length - 1);
      parts.push(h("text", { x: tx, y: ty, "font-size": 17, "font-weight": 700, "text-anchor": anchor, fill: "#0b2b26" },
        lines.map((q, j) => h("tspan", { x: tx, dy: j === 0 ? 0 : 21 }, q))));
    });
    parts.push(h("text", { x: cx, y: cy - 2, "font-size": 34, "font-weight": 700, "text-anchor": "middle", fill: "#bf4526", style: { fontFamily: "var(--hand)" } }, "every month,"),
      h("text", { x: cx, y: cy + 32, "font-size": 34, "font-weight": 700, "text-anchor": "middle", fill: "#bf4526", style: { fontFamily: "var(--hand)" } }, "round again"));
    return h("svg", { width: "100%", viewBox: `0 0 ${w} ${ht}`, role: "img", "aria-label": "The monthly loop of the system, in five steps", style: { overflow: "visible" } }, parts);
  };
  const LOOP = [
    ["Loans arrive", "Each new loan on the platform, with the borrower's file."],
    ["Two models judge them", "One estimates the chance of default (PD), the other how much is lost if it happens (LGD)."],
    ["A rule decides", "Within the budget: interest minus expected losses, against the month's minimum return."],
    ["Everything is watched", "Data drift, model quality and the money made, on dashboards with alerts."],
    ["Challengers compete", "New models are trained and replace the champions only if they win on months they have not seen."],
  ];

  // The minimum return, in three drawn panels. The drawings are schematic; the numbers are the real ones.
  const wallet = h("svg", { width: "100%", viewBox: "0 0 300 250", role: "img", "aria-label": "Ten squares of a hundred: the budget is 10% of last month's loans" },
    Array.from({ length: 100 }, (_, i) => h("rect", { x: 30 + (i % 10) * 24.5, y: 8 + Math.floor(i / 10) * 15, width: 20, height: 11, rx: 2, fill: i < 10 ? "#0b7a57" : "#dbe9e2" })),
    h("text", { x: 150, y: 204, "font-size": 40, "font-weight": 700, "text-anchor": "middle", fill: "#0b2b26", style: { fontFamily: "var(--serif)" } }, `${count(K)} notes`),
    h("text", { x: 150, y: 232, "font-size": 16, "text-anchor": "middle", fill: "#3c5a52" }, `of ${note} each, in ${month(from)}`));
  const ranked = () => {
    const w = 560, ht = 300, L = 30, T = 40, bw = 9, gap = 3, n = 40, aim = 9;
    const last = Array.from({ length: n }, (_, i) => 0.18 * Math.pow(1 - i / n, 1.6) + 0.01);
    const Y = (v) => T + ((0.2 - v) / 0.2) * (ht - T - 70);
    const base = Y(0), xa = L + aim * (bw + gap) - gap / 2, cut = last[aim - 1];
    return h("svg", { width: "100%", viewBox: `0 0 ${w} ${ht}`, role: "img", "aria-label": `Last month's loans ranked by expected return; the minimum return lets ${aim} times the budget through` },
      h("text", { x: L, y: T - 12, "font-size": 20, fill: "#3c5a52" }, "Ranked by expected return, best first"),
      last.map((v, i) => h("rect", { x: L + i * (bw + gap), y: Y(v), width: bw, height: base - Y(v), fill: i < aim ? "#0b7a57" : "#cfe0d8" })),
      h("line", { x1: L - 10, x2: L + n * (bw + gap), y1: Y(cut), y2: Y(cut), stroke: "#0b2b26", "stroke-width": 2, "stroke-dasharray": "6 4" }),
      h("text", { x: L + n * (bw + gap), y: Y(cut) - 10, "font-size": 20, "font-weight": 700, "text-anchor": "end", fill: "#0b2b26" }, "next month's minimum return"),
      h("path", { d: `M${L},${base + 14} L${L},${base + 22} L${xa},${base + 22} L${xa},${base + 14}`, fill: "none", stroke: "#0b7a57", "stroke-width": 2 }),
      h("text", { x: (L + xa) / 2, y: base + 46, "font-size": 20, "font-weight": 600, "text-anchor": "middle", fill: "#0b7a57" }, `${aim} × the budget`));
  };
  const arrivals = () => {
    const seq = "bnbbnnbbnbbsnsnsnn".split(""), L = 20, cw = 28, full = L + 11 * (cw + 2) - 1;
    const style = { b: ["#0b7a57", "#0b7a57"], n: ["#ffffff", "#a9c4bb"], s: ["#f6d6c8", "#bf4526"] };
    const key = [["#0b7a57", "#0b7a57", "above the minimum: bought"], ["#ffffff", "#a9c4bb", "below the minimum: skipped"], ["#f6d6c8", "#bf4526", "above, but no money left"]];
    return h("svg", { width: "100%", viewBox: "0 0 560 290", role: "img", "aria-label": "This month, loans above the minimum return are bought in order of arrival until the money runs out" },
      h("defs", {}, h("marker", { id: "ar", markerWidth: 8, markerHeight: 8, refX: 6, refY: 4, orient: "auto" }, h("path", { d: "M0,0 L8,4 L0,8 z", fill: "#3c5a52" }))),
      seq.map((c, i) => h("rect", { x: L + i * (cw + 2), y: 60, width: cw, height: 40, rx: 5, fill: style[c][0], stroke: style[c][1], "stroke-width": 1.5 })),
      h("line", { x1: full, x2: full, y1: 44, y2: 116, stroke: "#bf4526", "stroke-width": 2.5 }),
      h("text", { x: full, y: 36, "font-size": 20, "font-weight": 700, "text-anchor": "middle", fill: "#bf4526" }, "budget spent"),
      h("path", { d: `M${L},124 L${L + seq.length * (cw + 2)},124`, stroke: "#3c5a52", "stroke-width": 1.5, "marker-end": "url(#ar)" }),
      h("text", { x: L + seq.length * (cw + 2), y: 144, "font-size": 18, "text-anchor": "end", fill: "#3c5a52" }, "time"),
      key.map(([f, s, t], i) => [h("rect", { x: 20, y: 172 + i * 34, width: 20, height: 20, rx: 4, fill: f, stroke: s }), h("text", { x: 50, y: 189 + i * 34, "font-size": 19, fill: "#3c5a52" }, t)]).flat());
  };
  const panel = (n, t, cap, fig) => h("div", { class: "stack", style: { gap: "8px" } },
    h("div", { class: "panel-head" }, h("span", { class: "n" }, n), h("span", { class: "t" }, t)),
    h("div", { class: "muted", style: { fontSize: "15px", minHeight: "40px" } }, cap), fig);

  const fair = h("table", { class: "fair" },
    h("thead", {}, h("tr", {}, h("th", {}), h("th", {}, "The system"), h("th", {}, "The grade rule ", h("span", { class: "small muted", style: { fontWeight: 400 } }, "the rival to beat")))),
    h("tbody", {},
      [["Money each month", `${count(K)} notes of ${note} in ${month(from)}`, "the same"],
        ["Loans on offer", "every loan listed that month", "the same"],
        ["How a loan is scored", "interest it pays minus expected losses", "the same formula"],
        ["The minimum return", "its own, set from last month", "its own, set the same way"],
        ["Order of buying", "as loans arrive, until the money runs out", "the same"]].map(([a, b, c]) => h("tr", {}, h("td", {}, a), h("td", {}, b), h("td", { class: "same" }, c))),
      h("tr", { class: "differs" }, h("td", {}, "Risk estimate"), h("td", {}, "the PD and LGD models, from the borrower's whole file"), h("td", {}, "the default rate and losses of the loan's grade letter")),
      h("tr", { class: "result" }, h("td", {}, "Clean test, a year"), h("td", { class: "big", style: { color: "var(--green)" } }, pct(sys.annual_return, 2)), h("td", { class: "big", style: { color: "var(--muted)" } }, pct(grade.annual_return, 2)))));

  const card = (q, wide, ...body) => h("section", { class: `card stack ${wide ? "span2" : ""}`, style: { padding: "26px" }, "data-reveal": "" }, h("h2", { class: "q" }, q), ...body);
  return [
    h("div", {}, h("h1", {}, "How it works"), h("p", { class: "sub" }, "The questions a careful reader asks, answered with the numbers of the system.")),
    h("div", { class: "grid2" },
      card("What does the system do each month?", true, h("div", { class: "loop" }, loop(),
        h("div", {}, LOOP.map(([t, s], i) => h("div", { class: "loop-step" }, h("span", { class: "n" }, i + 1), h("div", {}, h("div", { style: { fontWeight: 600 } }, t), h("div", { class: "small muted" }, s))))))),
      card("What is the minimum return?", true,
        h("div", { class: "bar-panels" },
          panel(1, "A budget", "Count last month's loans: the budget is 10% of them.", wallet),
          panel(2, "A minimum", h("span", {}, "Rank last month's loans by ", h("b", { style: { color: "var(--ink)" } }, "expected return, best first"), `. The minimum return lets ${aim} × the budget through.`), ranked()),
          panel(3, "Buy as they come", "Above the minimum return, in order, until the money runs out.", arrivals())),
        h("div", { class: "hand", style: { fontSize: "28px" } }, "so a loan above the minimum can still be skipped: it arrived after the money was spent")),
      card("Is the comparison fair?", true,
        h("p", { class: "muted", style: { fontSize: "15px" } }, "The grade rule, buying by the letter, was simulated next to the system with the same money, the same loans and the same formula."),
        fair, h("div", { class: "hand", style: { fontSize: "26px" } }, "same conditions for both: only the risk estimate changes, and that is the model")),
      card("Why trust the number?", false,
        h("div", { class: "timeline" }, h("div", { class: "learn" }, "2007 learning"), h("div", { class: "test" }, "the test"), h("div", { class: "live" }, "to 2018")),
        h("p", { class: "muted", style: { fontSize: "15px" } }, `Loans from ${month(from).slice(0, 3)} to ${month(to)} were kept apart and measured once, when all of them had ended. ${count(sys.notes)} notes were bought by the system, ${count(grade.notes)} by the grade rule. Nothing was tuned after looking at them.`)),
      card("What is this page?", false,
        h("p", { class: "muted", style: { fontSize: "15px" } }, `This page is precomputed. Every number on it was produced by the real system, from its official saved state, and checked against its API. It shows ${demo.loans.length} real loans out of ${count(demo.sample.population)}, picked by a fixed rule so that every kind of outcome appears, good and bad. What borrowers wrote in free text is never shown.`))),
    site.cta(about),
    site.next(about, 2),
  ];
});

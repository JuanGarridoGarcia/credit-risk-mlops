// Home: the question, the result of the clean test and what happened to every loan.
"use strict";

site.start(null, ({ demo, result, about }) => {
  const { h, pct, dollars, count, month } = site;
  const sys = result.investors.model;
  const grade = result.investors.grade;
  const head = result.headline;
  const [from, to] = demo.window;
  const shares = demo.proportions.period.label;
  const bought = shares.good_buy + shares.bad_buy;

  // The timeline: learning, deciding month by month, and the clean test inside it.
  const year = (iso) => Number(iso.slice(0, 4)) + (Number(iso.slice(5, 7)) - 1) / 12;
  const start = 2007;
  const live = 2014;
  const end = year(demo.photo.month) + 1 / 12;
  const at = (y) => `${((y - start) / (end - start)) * 100}%`;
  const timeline = h("div", { class: "stack tl", style: { gap: "6px" }, "data-reveal": "" },
    h("div", { style: { position: "relative", height: "44px", borderRadius: "8px", overflow: "hidden" } },
      h("div", { style: { position: "absolute", left: 0, width: at(live), top: 0, bottom: 0, background: "var(--dark)", color: "#e8f3ef", display: "flex", alignItems: "center", padding: "0 14px", fontWeight: 600, fontSize: "14px" } }, "learning from history"),
      h("div", { style: { position: "absolute", left: at(live), right: 0, top: 0, bottom: 0, background: "var(--line)", display: "flex", alignItems: "center", justifyContent: "flex-end", padding: "0 14px", fontWeight: 600, fontSize: "14px", whiteSpace: "nowrap" } }, "deciding", h("span", { class: "long" }, "\u00a0month by month")),
      h("div", { style: { position: "absolute", left: at(year(from)), width: `calc(${at(year(to) + 1 / 12)} - ${at(year(from))})`, top: 0, bottom: 0, background: "var(--coral)" } })),
    h("div", { style: { position: "relative", height: "40px", fontSize: "14px", color: "var(--muted)" } },
      h("span", { style: { position: "absolute", left: 0 } }, String(start)),
      h("span", { style: { position: "absolute", left: at(live), transform: "translateX(-50%)" } }, String(live)),
      h("span", { style: { position: "absolute", top: "20px", right: `calc(100% - ${at(year(to) + 1 / 12)})`, color: "var(--red)", fontWeight: 700, whiteSpace: "nowrap" } }, `the test: ${month(from).slice(0, 3)} to ${month(to)}`),
      h("span", { style: { position: "absolute", right: 0 } }, demo.photo.month.slice(0, 4))));

  const hero = h("section", { class: "hero" },
    h("div", { class: "stack", style: { gap: "18px" } },
      h("h1", {}, "A credit system that learned from seven years of loans. ", h("span", { style: { color: "var(--green)" } }, "Then it had to bet on the future.")),
      h("p", { class: "sub" }, `A credit system that trains, tests and replaces its own models. On its clean test it earned ${pct(sys.annual_return, 2)} a year, against ${pct(grade.annual_return, 2)} for Lending Club's own grades.`),
      h("div", { class: "row" }, h("a", { class: "button dark", href: "loans.html" }, "See the loans"), h("a", { href: `try.html?id=${about.example}` }, "Try changing a borrower"))),
    h("div", { class: "byline card" },
      h("div", { class: "monogram", "aria-hidden": "true" }, "JG"),
      h("div", { class: "small" }, h("b", {}, "Juan Garrido García"), ", data scientist, PhD. Designed the system, made every decision and orchestrated the AI agents that wrote the code.")));

  const steps = [
    ["Loans arrive", "Every month, new loans are listed for investors."],
    ["Two models judge each one", "One estimates the chance of default, the other how much would be lost."],
    ["A rule decides", "Each loan is bought or skipped by its expected return, within a fixed budget."],
    ["Everything is watched", "Data drift, model accuracy and money earned are checked as outcomes come in."],
    ["Challengers compete", "New models are trained; one replaces the champion only if it wins on fresh data."],
  ];
  const loop = h("section", { class: "stack", "data-reveal": "" },
    h("h2", {}, "It learns, competes and replaces its own models. Then it beats the grade."),
    h("div", { class: "grid5" }, steps.map(([t, s], i) => h("div", { class: "step" }, h("div", { class: "n" }, i + 1), h("b", {}, t), h("span", { class: "small muted" }, s)))),
    h("div", { class: "row", style: { justifyContent: "flex-end", gap: "10px" } },
      h("svg", { width: "120", height: "40", viewBox: "0 0 120 40", "aria-hidden": "true" },
        h("path", { d: "M115,8 C90,38 40,36 8,18", fill: "none", stroke: "var(--red)", "stroke-width": "3", "data-draw": "" }),
        h("path", { d: "M8,18 L20,14 M8,18 L16,28", fill: "none", stroke: "var(--red)", "stroke-width": "3" })),
      h("span", { class: "hand", style: { fontSize: "40px" } }, "and back to step 1, every month!")));

  const widest = Math.max(sys.annual_return, grade.annual_return);
  const bar = (who, v, colour, label, ink = "#ffffff") => h("div", { class: "stack", style: { gap: "4px" } },
    h("div", { class: "small", style: { fontWeight: 600 } }, who),
    h("div", { class: "bar", style: { width: `${(v / widest) * 100}%`, background: colour, color: ink } }, h("span", {}, label), h("span", { class: "v" }, pct(v, 2))));
  const fig1 = h("section", { class: "grid3", "data-reveal": "" },
    h("figure", { class: "span2" },
      h("div", { class: "card versus" },
        bar("The system's picks", sys.annual_return, "var(--green)", "a year"),
        bar("Buying by Lending Club grade", grade.annual_return, "var(--sage)", "a year", "var(--ink)"),
        h("div", { class: "hand", style: { fontSize: "32px" } }, `+${dollars(head.dollars)} a year on ${dollars(head.reference)}, and it won ${head.months_won === head.months ? "all" : head.months_won + " of"} ${head.months} months`)),
      h("figcaption", {}, h("b", {}, "Fig. 1. "), `Yearly return on the same money and the same number of loans, ${month(from).slice(0, 3)} to ${month(to)}. The system's lead is ${(head.difference * 100).toFixed(2)} points, with a 95% interval of ${(head.low * 100).toFixed(2)} to ${(head.high * 100).toFixed(2)}.`)),
    h("div", { class: "stack" },
      h("div", {}, h("div", { class: "hand dark", style: { fontSize: "34px" } }, "Why only once?"),
        h("p", { class: "small muted" }, "Every rule was frozen before looking. Measuring twice is how people fool themselves, so the test was fixed in advance and run a single time.")),
      h("div", {}, h("div", { class: "hand dark", style: { fontSize: "34px" } }, "Why grade?"),
        h("p", { class: "small muted" }, "Lending Club's own grade is what a careful investor would use without any model. Beating it is the honest bar."))));

  const tone = { good_buy: ["var(--green)", "#ffffff"], bad_buy: ["var(--red)", "#ffffff"], good_skip: ["#cdeee0", "#0b5d43"], missed_opportunity: ["#e3ebe7", "var(--muted)"] };
  const fig2 = h("section", { class: "grid3", "data-reveal": "" },
    h("figure", { class: "span2" },
      h("div", { class: "grid4" }, Object.keys(site.LABELS).map((k) => h("div", { class: "share", style: { background: tone[k][0], color: tone[k][1] } },
        h("div", { class: "v" }, pct(shares[k])), h("div", { class: "small" }, `${site.LABELS[k].short.toLowerCase()}: ${site.LABELS[k].key}`)))),
      h("figcaption", {}, h("b", {}, "Fig. 2. "), `What happened to all ${count(demo.sample.population)} loans listed in those ${head.months} months.`)),
    h("div", {}, h("div", { class: "hand dark", style: { fontSize: "34px" } }, `${pct(shares.missed_opportunity, 0)} missed is not a failure`),
      h("p", { class: "small muted" }, `The budget buys about 1 loan in ${Math.round(1 / bought)}. Most good loans are left on the table by design; what matters is what it picks.`)));

  const counts = about.counts;
  const written = h("section", { class: "band stack", "data-reveal": "" },
    h("h2", {}, `${counts.decisions} decisions, ${counts.errors} errors, ${counts.tests} tests. All written down.`),
    h("p", { style: { color: "var(--soft)" } }, "Every choice is recorded with its reason, and every bug with how it was found and fixed. Two of them:"),
    h("div", { class: "grid2" },
      h("div", {}, h("div", { class: "hand light", style: { fontSize: "32px" } }, "A decision"),
        h("p", {}, "Higher income can never raise the risk, and neither can a higher credit score. Every model it trains is forced to respect that, so nobody is penalised for earning more.")),
      h("div", {}, h("div", { class: "hand light", style: { fontSize: "32px" } }, "An error"),
        h("p", {}, "The file behind this page refused to be written on its first real run: the list of allowed fields had forgotten one. A guard test caught it before anything was published."))));

  return [hero, timeline, loop, fig1, fig2, written, site.cta(about)];
});

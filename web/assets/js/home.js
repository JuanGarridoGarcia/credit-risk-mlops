// Home: the question, the result of the clean test and what happened to every loan.
"use strict";

site.start("Home", ({ demo, result, about }) => {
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
      h("p", { class: "sub" }, "A credit system that trains, tests and replaces its own models. It invested in real loans from ", h("b", { style: { color: "var(--ink)" } }, "Lending Club"), `, a US website where anyone could lend money to other people, loan by loan. On its clean test it earned ${pct(sys.annual_return, 2)} a year, against ${pct(grade.annual_return, 2)} for Lending Club's own grades.`)),
    h("div", { class: "byline card" },
      h("div", { class: "monogram", "aria-hidden": "true" }, "JG"),
      h("div", { class: "small" }, h("b", {}, "Juan Garrido García"), ", Data Scientist, PhD. Designed the system, made every decision and orchestrated the AI agents that wrote the code.")));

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
    // The hand-drawn way back: from under step 5 to step 1 (on a phone the steps stack, and a
    // short arrow points up to them instead).
    h("div", { class: "loop-back" },
      h("svg", { class: "wide", viewBox: "0 0 1000 104", "aria-hidden": "true" },
        h("path", { d: "M900 2 C 906 82, 850 88, 500 88 S 94 82, 100 8", fill: "none", stroke: "var(--red)", "stroke-width": "4", "stroke-linecap": "round", "data-draw": "" }),
        h("path", { d: "M86 26 L100 6 L114 26", fill: "none", stroke: "var(--red)", "stroke-width": "4", "stroke-linecap": "round", "stroke-linejoin": "round" })),
      h("svg", { class: "head", viewBox: "0 0 32 24", "aria-hidden": "true" },
        h("path", { d: "M2 22 L16 4 L30 22", fill: "none", stroke: "var(--red)", "stroke-width": "4", "stroke-linecap": "round", "stroke-linejoin": "round" })),
      h("span", { class: "hand" }, "and back to step 1, every month!")));

  const widest = Math.max(sys.annual_return, grade.annual_return);
  const bar = (who, v, colour, label, ink = "#ffffff") => h("div", { class: "stack", style: { gap: "4px" } },
    h("div", { class: "small", style: { fontWeight: 600 } }, who),
    h("div", { class: "bar", style: { width: `${(v / widest) * 100}%`, background: colour, color: ink } }, h("span", {}, label), h("span", { class: "v" }, pct(v, 2))));
  const fig1 = h("section", { class: "grid3", "data-reveal": "" },
    h("figure", { class: "span2" },
      h("div", { class: "card versus" },
        bar("The system's picks", sys.annual_return, "var(--green)", "a year"),
        bar("Buying by Lending Club grade", grade.annual_return, "var(--sage)", "a year", "var(--ink)"),
        // The note points at the gap between the ends of the two bars: the system's lead.
        h("div", { class: "gap-note" },
          h("div", { class: "hand" }, `+${dollars(head.dollars)} a year on ${dollars(head.reference)}, and it won ${head.months_won === head.months ? "all" : head.months_won + " of"} ${head.months} months`),
          h("svg", { width: "110", height: "84", viewBox: "0 0 110 84", "aria-hidden": "true", style: { marginRight: `calc(${(1 - (sys.annual_return + grade.annual_return) / 2 / widest) * 100}% - 14px)` } },
            h("path", { d: "M6 74 C 50 76, 86 52, 96 12", fill: "none", stroke: "var(--red)", "stroke-width": "2.5", "stroke-linecap": "round", "data-draw": "" }),
            h("path", { d: "M86 22 L96 10 L104 24", fill: "none", stroke: "var(--red)", "stroke-width": "2.5", "stroke-linecap": "round", "stroke-linejoin": "round" })))),
      h("figcaption", {}, h("b", {}, "Fig. 1. "), `Yearly return on the same money and the same number of loans, ${month(from).slice(0, 3)} to ${month(to)}. The system's lead is ${(head.difference * 100).toFixed(2)} points, with a 95% interval of ${(head.low * 100).toFixed(2)} to ${(head.high * 100).toFixed(2)}.`)),
    h("div", { class: "stack" },
      h("div", {}, h("div", { class: "hand dark", style: { fontSize: "34px" } }, "Why only once?"),
        h("p", { class: "small muted" }, "Every rule was frozen before looking. Measuring twice is how people fool themselves, so the test was fixed in advance and run a single time.")),
      h("div", {}, h("div", { class: "hand dark", style: { fontSize: "34px" } }, "Why grade?"),
        h("p", { class: "small muted" }, "Lending Club's own grade is what a careful investor would use without any model. Beating it is the honest test."))));

  const tone = { good_buy: ["var(--green)", "#ffffff"], bad_buy: ["var(--red)", "#ffffff"], good_skip: ["#cdeee0", "#0b5d43"], missed_opportunity: ["#e3ebe7", "var(--muted)"] };
  const fig2 = h("section", { class: "grid3", "data-reveal": "" },
    h("figure", { class: "span2" },
      h("div", { class: "grid4" }, Object.keys(site.LABELS).map((k) => h("div", { class: "share", style: { background: tone[k][0], color: tone[k][1] } },
        h("div", { class: "v" }, pct(shares[k])), h("div", { class: "small" }, `${site.LABELS[k].short.toLowerCase()}: ${site.LABELS[k].key}`)))),
      h("figcaption", {}, h("b", {}, "Fig. 2. "), `What happened to all ${count(demo.sample.population)} loans listed in those ${head.months} months.`)),
    h("div", {}, h("div", { class: "hand", style: { fontSize: "34px" } }, `${pct(shares.missed_opportunity, 0)} missed is not a failure`),
      h("p", { class: "small muted" }, `The budget buys about 1 loan in ${Math.round(1 / bought)}. Most good loans are left on the table by design; what matters is what it picks.`)));

  // The one place where the author speaks, signed with his name.
  const pillars = [
    ["I decide", "Every design choice, every test and every merge."],
    ["AI agents build", "They write the code, under review at every step."],
    ["Tests guard", "Every bug found becomes a test, so it cannot come back."],
  ];
  const signed = h("section", { class: "band stack signed", "data-author": "", "data-reveal": "" },
    h("h2", {}, "I made the decisions. I orchestrated the AI agents that wrote the code. Nothing taken on trust."),
    h("p", { style: { color: "var(--soft)" } }, "I designed this system and made every call, from what to measure to which test proves it, and wrote each one down with its reason. AI agents wrote the code under my rules: no test without my approval, no change without my review. Every error was written down with its cause and its fix. Rebuilt from scratch, the system gives the same numbers, to the last digit."),
    h("div", { class: "grid3" }, pillars.map(([t, s]) => h("div", {}, h("div", { class: "hand light", style: { fontSize: "32px" } }, t), h("p", {}, s)))));

  return [hero, timeline, signed, loop, fig1, fig2, site.cta(about), site.next(about, 1)];
});

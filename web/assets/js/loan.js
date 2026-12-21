// One loan: its journey, the system against the grade at the time, and today's champion as a note.
"use strict";

site.start("The loans", ({ demo, byId, about }) => {
  const { h, pct, dollars, month, LABELS, PURPOSE, FEATURES } = site;
  const x = byId.get(site.param("id") || String(about.example));
  if (!x) return [h("div", { class: "card stack" }, h("h1", {}, "This loan is not in the demo"), h("a", { href: "loans.html" }, "See the 300 loans"))];
  const a = x.at_the_time, d = x.decision, R = x.rivals, L = x.loan;
  const repaid = d.outcome === "paid";
  const big = (v, label, colour, size, field) => h("div", {}, h("div", { class: "big", "data-field": field || null, style: { color: colour || null, fontSize: size ? `${size}px` : null } }, v), h("div", { class: "label" }, label));
  const WHY = { bought: "above its minimum return, with money left", below_bar: "below its minimum return", budget_spent: "above its minimum return, but the month's money was spent" };

  const head = h("section", { class: "row", style: { justifyContent: "space-between", alignItems: "flex-end", gap: "24px" } },
    h("div", {},
      h("div", { class: "crumb" }, h("a", { href: "loans.html" }, "All loans"), ` / ${month(x.listed)}`),
      h("h1", {}, `Loan ${x.id}`),
      h("div", { class: "muted", style: { marginTop: "6px" } }, `${dollars(L.loan_amnt)} at ${L.int_rate.toFixed(2)}% · ${L.term} months · ${PURPOSE[L.purpose] || L.purpose.replace(/_/g, " ")}`),
      h("span", { class: `pill chip ${d.label}`, "data-field": "label", style: { marginTop: "12px", fontSize: "15px", padding: "6px 14px" } }, LABELS[d.label].long)),
    h("div", { class: `grade-chip${d.versus_grade !== "same" ? " apart" : ""}`, "data-field": "grade", "data-apart": d.versus_grade !== "same" ? "" : null }, h("div", { class: "letter" }, L.sub_grade), h("div", { class: "what" }, h("b", {}, "Lending Club grade"), h("br"), "the rival to beat")));

  // White only on the system's green: on the grade's sage, dark ink reads better.
  const ink = (bought, mine) => (bought && mine ? "#ffffff" : "var(--ink)");
  const side = (who, bought, mine) => h("div", { class: "side", style: { background: bought ? (mine ? "var(--green)" : "var(--sage)") : "#e4eeea", color: bought && mine ? "#ffffff" : "var(--muted)" } },
    h("span", { class: "small", style: { color: ink(bought, mine) } }, who), h("span", { class: "w", style: { color: ink(bought, mine) } }, bought ? "Bought" : "Skipped"));
  const NOTE = {
    model_better: d.label === "good_buy" ? "a point for the system, the grade missed it" : "a point for the system, the grade bought a default",
    grade_better: d.label === "bad_buy" ? "a point for the grade, it stayed away" : "a point for the grade, it bought and was repaid",
    same: "both made the same call",
  };
  const steps = [
    ["Listed", month(x.listed), h("div", { class: "mini" },
      h("div", { class: "span2" }, big(dollars(L.annual_inc), "income a year", null, 26)), big(String(Math.round(L.fico)), "credit score", null, 26),
      big(`${L.dti.toFixed(1)}%`, "of income on debts", null, 26), h("div", { class: "span2" }, big(String(L.inq_last_6mths), "credit applications in 6 months", null, 26)))],
    ["Judged", "by the models of that month", h("div", { class: "mini" },
      big(pct(a.pd), "chance of default", null, 26, "pd"), big(pct(a.lgd, 0), "lost if it defaults", null, 26, "lgd"),
      big(dollars(a.expected_loss), "expected loss", null, 26, "expected-loss"), big(pct(a.expected_return), "expected return", null, 26, "expected-return"))],
    ["Decided", "system against grade", h("div", { class: "stack", style: { gap: "8px" } },
      side("The system", d.model_buys, true), side("The grade", d.grade_buys, false),
      h("div", { class: "label" }, "each judged against its own minimum return of the month, with the same money"))],
    ["Outcome", `when the ${L.term} months were over`, h("div", { class: "stack", style: { gap: "8px" } },
      big(repaid ? "Repaid" : "Defaulted", repaid ? "every payment made" : "payments stopped", repaid ? null : "var(--red)", null, "outcome"),
      big(pct(d.annual_return), "real return a year", d.annual_return >= 0 ? "var(--green)" : "var(--red)", null, "real-return"),
      h("div", { class: "hand", style: { fontSize: "28px" }, "data-field": "versus" }, NOTE[d.versus_grade]))],
  ];
  const journey = h("section", { class: "journey", "data-reveal": "" }, steps.map(([t, s, body], i) => h("div", { class: "card stack", style: { padding: "20px" } },
    h("div", { class: "row", style: { gap: "10px", alignItems: "baseline" } }, h("span", { class: "n" }, i + 1), h("span", { class: "t" }, t)),
    h("div", { class: "label", style: { marginTop: "-10px" } }, s), body)));

  // The system's numbers are the API's answers; the measurement keeps the same score rounded to
  // five decimals, which never changes a decision but could change the last digit shown.
  const scale = Math.max(0.2, a.expected_return, R.grade.expected_return, R.model.bar, R.grade.bar) * 1.05;
  const gauge = (er, bar, colour) => h("div", { class: "stack", style: { gap: "6px" } },
    h("div", { class: "gauge" }, h("div", { class: "fill", style: { width: `${Math.max(0, er / scale) * 100}%`, background: colour } }), h("div", { class: "mark", style: { left: `${(bar / scale) * 100}%` } })),
    h("div", { class: "row label", style: { justifyContent: "space-between" } }, h("span", {}, "expected return"), h("span", {}, "black line: the month's minimum return")));
  const right = (bought) => {
    if (bought) return repaid ? `right: repaid, ${pct(d.annual_return)} a year` : `wrong: it defaulted, ${pct(d.annual_return)} a year`;
    return repaid ? `missed: it paid ${pct(d.annual_return)} a year` : "right: it defaulted";
  };
  const verdict = (bought, mine) => h("div", { "data-field": `${mine ? "system" : "grade"}-decision`, class: "side", style: { background: bought ? (mine ? "var(--green)" : "var(--sage)") : "#e4eeea", padding: "10px 14px", gap: "12px", flexWrap: "wrap" } },
    h("span", { class: "w", style: { color: ink(bought, mine) } }, bought ? "Bought" : "Skipped"),
    h("span", { style: { fontWeight: 600, color: bought && mine ? "#ffffff" : "var(--ink)" } }, right(bought)));
  const top = Math.max(...a.reasons.map((r) => Math.abs(r.contribution)));
  const weighed = h("div", { class: "stack", style: { gap: "8px" } }, a.reasons.map((r) => {
    const up = r.contribution > 0;
    const w = (Math.abs(r.contribution) / top) * 50;
    return h("div", { class: "weigh" }, h("span", {}, FEATURES[r.feature] || r.feature),
      h("div", { class: "track" }, h("span", { style: { left: up ? "50%" : `${50 - w}%`, width: `${w}%`, background: up ? "var(--red)" : "var(--green)" } }),
        h("span", { style: { left: "50%", width: "1px", background: "var(--sage)", top: "-4px", bottom: "-4px" } })));
  }), h("div", { class: "row label", style: { justifyContent: "space-between" } }, h("span", {}, "lowered the risk"), h("span", {}, "raised the risk")));
  const col = (title, sub, system, numbers, g, v, looked, why) => h("div", { class: `card stack rival ${system ? "system" : ""}` },
    h("div", {}, h("div", { class: "q", style: { fontSize: "26px" } }, title), h("div", { class: "small muted" }, sub)),
    h("div", { class: "grid3", style: { gap: "14px" } }, numbers), g, v, h("div", { class: "small muted", "data-field": `${system ? "system" : "grade"}-why` }, `Why: ${why}.`),
    h("div", { class: "stack", style: { gap: "8px" } }, h("div", { class: "caps" }, "What it looked at"), looked));
  const sysCol = col("The system", `its models of ${month(x.listed)}, which had never seen this loan`, true,
    [big(pct(a.pd), "chance of default", null, null, "system-pd"), big(pct(a.expected_return), "expected return", null, null, "system-return"), big(pct(R.model.bar), "the month's minimum return", null, null, "system-bar")],
    gauge(a.expected_return, R.model.bar, "var(--green)"), verdict(d.model_buys, true), weighed, WHY[R.model.reason]);
  const gradeCol = col("The grade rule", `the default rate and losses of grade ${L.grade} loans, same training data`, false,
    [big(pct(R.grade.pd), `chance of default for a ${L.grade}`, "var(--muted)", null, "grade-pd"), big(pct(R.grade.expected_return), "expected return", "var(--muted)", null, "grade-return"), big(pct(R.grade.bar), "the month's minimum return", "var(--muted)", null, "grade-bar")],
    gauge(R.grade.expected_return, R.grade.bar, "var(--sage)"), verdict(d.grade_buys, false),
    h("div", { class: "small" }, "Only the letter: ", h("b", {}, L.grade), ". Everything else about the borrower is ignored."), WHY[R.grade.reason]);

  const c = x.champion;
  const seen = c.seen_in_training && (c.seen_in_training.pd || c.seen_in_training.lgd);
  const champion = h("div", { class: "champion small", "data-field": "champion" },
    h("b", {}, "Today's champion, for reference. "),
    `The models in charge at the end would say a ${pct(c.pd)} chance of default and a ${pct(c.expected_return)} expected return. `,
    seen ? "They were trained later, on data that included this loan, so they are not a fair judge of it." : "They had not seen this loan in training.");

  return [head, journey,
    h("section", { class: "grid2", "data-reveal": "" }, sysCol, gradeCol),
    champion,
    h("div", { class: "row" }, h("a", { href: "loans.html" }, "Back to all loans")),
    site.cta(about),
    site.next(about, 3, x.id)];
});

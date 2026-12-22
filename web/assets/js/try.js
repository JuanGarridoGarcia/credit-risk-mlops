// What if: move one thing about a real loan and read what the models of that month answered.
// The answers are the ones the real system gave for each step of each slider (in the data file).
// Served by the system itself (`live` in site.json), it asks the models instead: any value,
// several changes at once.
"use strict";

site.start("Try it yourself", ({ demo, byId, about }) => {
  const { h, pct, dollars, month } = site;
  const x = byId.get(site.param("id") || String(about.example));
  if (!x) return [h("div", { class: "card stack" }, h("h1", {}, "This loan is not in the demo"), h("a", { href: "loans.html" }, "See the 300 loans"))];
  const BAR = x.rivals.model.bar;
  const NAME = { annual_inc: "Yearly income", dti: "Debt payments as % of income", fico: "Credit score", inq_last_6mths: "Credit applications, last 6 months", loan_amnt: "Loan amount" };
  const EXPLAIN = {
    annual_inc: "What the borrower earns in a year, as declared.",
    dti: "Share of monthly income already spent on other debts.",
    fico: "A number from 300 to 850 that sums up how a person has paid past debts.",
    inq_last_6mths: "How many times lenders checked the borrower's credit, usually because they asked for credit.",
    loan_amnt: "How much the borrower asks for.",
  };
  const RULE = {
    annual_inc: "Less income never lowers the risk", fico: "A higher score never raises the risk",
    inq_last_6mths: "More applications never lower the risk", dti: "More debt never lowers the risk",
    loan_amnt: "No promised direction: shown as the model sees it",
  };
  const fmt = (k, v) => ({ annual_inc: dollars(v), loan_amnt: dollars(v), fico: String(Math.round(v)), inq_last_6mths: String(Math.round(v)), dti: `${v.toFixed(1)}%` }[k]);
  const short = (k, v) => (k === "annual_inc" || k === "loan_amnt" ? `${Math.round(v / 1000)}k` : k === "dti" ? `${Number(v.toFixed(1))}%` : String(Math.round(v)));
  const TAG = {
    inq_last_6mths: (v) => `${Math.round(v)} applications`, annual_inc: (v) => `${Math.round(v / 1000)}k income`,
    fico: (v) => `score ${Math.round(v)}`, dti: (v) => `${Math.round(v)}% to debts`, loan_amnt: (v) => `${Math.round(v / 1000)}k asked`,
  };
  const guaranteed = new Map(demo.variables.map((v) => [v.name, v.direction !== 0]));
  const verdict = (er) => h("span", { class: `pill ${er >= BAR ? "yes" : "no"}`, "data-verdict": er >= BAR ? "clears" : "below" }, er >= BAR ? "Clears the month's minimum return" : "Below the month's minimum return");
  const apart = x.decision.versus_grade !== "same";
  const header = (line) => h("div", { class: "row", style: { justifyContent: "space-between", alignItems: "flex-end", gap: "24px" } },
    h("div", {}, h("div", { class: "crumb" }, h("a", { href: `loan.html?id=${x.id}` }, `Loan ${x.id}`), " / Try it yourself"),
      h("h1", {}, "What if the borrower were different?"), h("p", { class: "sub" }, line)),
    h("div", { class: `grade-chip${apart ? " apart" : ""}`, "data-apart": apart ? "" : null }, h("div", { class: "letter" }, x.loan.sub_grade), h("div", { class: "what" }, h("b", {}, `Grade stays ${x.loan.sub_grade}`), h("br"), "the grade rule does not move")));
  const TEXT = { pd: (v) => pct(v), lgd: (v) => pct(v, 0), expected_loss: dollars, expected_return: (v) => pct(v) };
  const outcome = (before, after) => (before >= BAR && after < BAR ? "the system walks away" : after >= BAR && before < BAR ? "now the system buys" : "same decision");
  if (about.live) return live();
  const real = (k) => x.what_if[k].find((q) => q.value === x.inputs[k]);

  const r0 = real("annual_inc");
  const top = h("div", { class: "band row", style: { gap: "24px", padding: "18px 24px" } },
    h("span", { style: { color: "var(--soft)" } }, "The real loan:"),
    h("span", { class: "big", style: { fontSize: "26px" } }, pct(r0.pd), h("span", { class: "small", style: { color: "var(--soft)", fontFamily: "var(--sans)", fontWeight: 400 } }, " PD")),
    h("span", { class: "big", style: { fontSize: "26px" } }, pct(r0.lgd, 0), h("span", { class: "small", style: { color: "var(--soft)", fontFamily: "var(--sans)", fontWeight: 400 } }, " LGD")),
    h("span", { class: "big", style: { fontSize: "26px" } }, pct(r0.expected_return), h("span", { class: "small", style: { color: "var(--soft)", fontFamily: "var(--sans)", fontWeight: 400 } }, " expected return")),
    verdict(r0.expected_return), h("span", { style: { color: "var(--soft)" } }, `minimum return ${pct(BAR)}`));

  const rows = [];
  const readout = (label, key) => {
    const now = h("div", { class: "big", "data-now": key });
    const was = h("div", { class: "was", "data-was": key });
    return { el: h("div", {}, h("div", { class: "label" }, label), now, was), now, was };
  };
  const row = (k) => {
    const steps = x.what_if[k];
    const own = steps.findIndex((q) => q.value === x.inputs[k]);
    const n = steps.length - 1;
    const input = h("input", { type: "range", min: 0, max: n, step: 1, value: own, "aria-label": NAME[k], "data-var": k });
    const done = h("div", { class: "done" });
    const knob = h("div", { class: "knob" });
    const bubble = h("div", { class: "bubble" });
    const ticks = steps.map((q, i) => h("div", { class: `tick ${i === own ? "real" : ""} ${i === 0 || i === n ? "end" : ""}`, style: { left: `${(i / n) * 100}%` } }, h("span", {}, short(k, q.value))));
    const slider = h("div", { class: "slider" }, input, h("div", { class: "rail" }), done, ...ticks, bubble, knob);
    const outs = [readout("Chance of default (PD)", "pd"), readout("Loss if it defaults (LGD)", "lgd"), readout("Expected loss", "expected_loss"), readout("Expected return", "expected_return")];
    const decision = h("div", { class: "row", style: { gap: "12px" } });
    const note = h("div", { class: "hand", style: { fontSize: "30px" }, "data-note": "" });
    const sure = guaranteed.get(k);
    const el = h("div", { class: "wi-row", "data-row": k },
      h("div", { class: "stack", style: { gap: "10px" } }, h("div", { class: "wi-name" }, NAME[k]), h("div", { class: `wi-rule ${sure ? "" : "plain"}` }, RULE[k]),
        h("div", { class: "small muted" }, EXPLAIN[k]), h("span", { class: `tag ${sure ? "" : "plain"}`, style: { alignSelf: "flex-start" } }, sure ? "guaranteed for the chance of default" : "no promise")),
      h("div", { class: "stack", style: { gap: "18px" } }, slider, h("div", { class: "readouts" }, outs.map((o) => o.el)), decision, note));
    const show = (i) => {
      const q = steps[i], r = steps[own], moved = i !== own;
      const at = `${(i / n) * 100}%`;
      knob.style.left = at; bubble.style.left = at; done.style.width = at;
      bubble.textContent = fmt(k, q.value);
      slider.classList.toggle("moved", moved);
      el.classList.toggle("moved", moved);
      const text = TEXT;
      const worse = { pd: q.pd > r.pd, lgd: q.lgd > r.lgd, expected_loss: q.expected_loss > r.expected_loss, expected_return: q.expected_return < r.expected_return };
      for (const o of outs) {
        const key = o.now.dataset.now;
        o.now.textContent = text[key](q[key]);
        o.now.className = `big ${moved && text[key](q[key]) !== text[key](r[key]) ? (worse[key] ? "worse" : "better") : ""}`;
        o.was.textContent = moved && text[key](q[key]) !== text[key](r[key]) ? `was ${text[key](r[key])}` : "";
        o.was.className = `was ${worse[key] ? "worse" : "better"}`;
      }
      decision.replaceChildren(verdict(q.expected_return), h("span", { class: "against" }, "against the month's minimum return of ", h("b", {}, pct(BAR))));
      if (moved) {
        note.textContent = `${TAG[k](q.value)}: default ${pct(r.pd)} to ${pct(q.pd)}, ${outcome(r.expected_return, q.expected_return)}`;
      } else note.textContent = "";
      input.setAttribute("aria-valuetext", fmt(k, q.value));
    };
    // One change at a time: moving a slider puts the others back on the real loan.
    input.addEventListener("input", () => {
      rows.forEach((o) => { if (o.k !== k) o.reset(); });
      show(Number(input.value));
    });
    show(own);
    return { k, el, reset: () => { input.value = own; show(own); } };
  };
  demo.variables.forEach((v) => rows.push(row(v.name)));

  const key = h("div", { class: "grid3 small muted", style: { padding: "18px 0" } },
    h("div", {}, h("b", { style: { color: "var(--ink)" } }, "Move a slider: "), `the models of ${month(x.listed)} answer again. Chance of default, loss if it defaults, expected loss in dollars and expected return update, and the decision with them.`),
    h("div", {}, h("b", { style: { color: "var(--ink)" } }, "The minimum return: "), "the lowest expected return the system would buy that month. Above it the loan is a candidate, below it the system lets it go."),
    h("div", {}, h("b", { style: { color: "var(--ink)" } }, "The green line under each name: "), "the direction the model of the chance of default is built to respect. Try it: that number always moves that way."));

  return [
    header(`Change one thing about this real loan and see what the models of ${month(x.listed)} would have said. Nothing else moves.`),
    top,
    h("div", { class: "card", style: { padding: "8px 28px", overflow: "hidden" } }, key, rows.map((o) => o.el)),
    h("p", { class: "small muted" }, "The page holds the answers of the real system for each step of each slider: the values in between are not computed. On request, the live system answers any value and several changes at once."),
    site.cta(about),
  ];

  // ---------------------------------------------------------------- the live system

  function live() {
    // The step of each slider. The real value is always one of its stops, so it can be reached.
    const STEP = { annual_inc: 1000, dti: 0.5, fico: 1, inq_last_6mths: 1, loan_amnt: 500 };
    const keys = demo.variables.map((v) => v.name);
    const base = x.at_the_time;
    const state = {};

    const slider = (k) => {
      const own = x.inputs[k], lo = x.what_if[k][0].value, hi = x.what_if[k].at(-1).value;
      const inside = [];
      for (let v = Math.ceil(lo / STEP[k]) * STEP[k]; v <= hi; v += STEP[k]) inside.push(v);
      const stops = [...new Set([lo, own, hi, ...inside])].sort((a, b) => a - b);
      const at = (v) => `${((v - lo) / (hi - lo)) * 100}%`;
      const place = (own - lo) / (hi - lo);
      const input = h("input", { type: "range", min: 0, max: stops.length - 1, step: 1, value: stops.indexOf(own), "aria-label": NAME[k], "data-var": k });
      const done = h("div", { class: "done" }), knob = h("div", { class: "knob" }), bubble = h("div", { class: "bubble" });
      const el = h("div", { class: "slider" }, input, h("div", { class: "rail" }), done,
        place < 0.15 ? null : h("div", { class: "tick end", style: { left: "0%" } }, h("span", {}, short(k, lo))),
        h("div", { class: "tick real", style: { left: at(own) } }, h("span", {}, `real: ${short(k, own)}`)),
        place > 0.85 ? null : h("div", { class: "tick end", style: { left: "100%" } }, h("span", {}, short(k, hi))), bubble, knob);
      const sure = guaranteed.get(k);
      const line = h("div", { class: "wi-row lv-row", "data-row": k },
        h("div", { class: "stack", style: { gap: "6px" } }, h("div", { class: "wi-name" }, NAME[k]), h("div", { class: `wi-rule ${sure ? "" : "plain"}` }, RULE[k]), h("div", { class: "small muted" }, EXPLAIN[k])),
        el);
      const show = () => {
        const v = stops[Number(input.value)], moved = v !== own;
        state[k] = v;
        knob.style.left = bubble.style.left = done.style.width = at(v);
        bubble.textContent = fmt(k, v);
        [el, line].forEach((e) => e.classList.toggle("moved", moved));
        input.setAttribute("aria-valuetext", fmt(k, v));
      };
      input.addEventListener("input", () => { show(); ask(); });
      show();
      return { line, reset: () => { input.value = stops.indexOf(own); show(); } };
    };
    const sliders = keys.map(slider);

    const outs = [["Chance of default (PD)", "pd"], ["Loss if it defaults (LGD)", "lgd"], ["Expected loss", "expected_loss"], ["Expected return", "expected_return"]].map(([label, key]) => {
      const now = h("div", { class: "big", "data-now": key }), was = h("div", { class: "lv-was", "data-was": key });
      return { key, now, was, el: h("div", {}, h("div", { class: "lv-label" }, label), now, was) };
    });
    const decision = h("div", { class: "lv-verdict" });
    const said = h("div", { class: "lv-said", role: "status" });
    const note = h("div", { class: "hand light lv-note", "data-note": "" });
    const again = h("button", { class: "button", type: "button", "data-again": "", onclick: () => ask() }, "Ask again");
    const reset = h("button", { class: "button", type: "button", "data-reset": "", onclick: () => { sliders.forEach((s) => s.reset()); ask(); } }, "Back to the real loan");
    const panel = h("div", { class: "band lv-top", "data-panel": "" },
      h("div", { class: "lv-nums" }, outs.map((o) => o.el),
        h("div", { class: "stack", style: { gap: "6px" } }, decision, h("div", { class: "lv-label" }, `minimum return of the month: ${pct(BAR)}`))),
      h("div", { class: "row", style: { justifyContent: "space-between", gap: "12px" } }, said, note, h("div", { class: "row", style: { gap: "10px" } }, again, reset)));

    const changes = () => Object.fromEntries(keys.filter((k) => state[k] !== x.inputs[k]).map((k) => [k, state[k]]));
    const paint = (q, moved) => {
      for (const { key, now, was } of outs) {
        const text = q ? TEXT[key](q[key]) : "n/a", before = TEXT[key](base[key]);
        now.textContent = text;
        was.textContent = q && moved && text !== before ? `was ${before}` : "";
      }
      decision.replaceChildren(...(q ? [verdict(q.expected_return)] : []));
      note.textContent = q && moved ? outcome(base.expected_return, q.expected_return) : "";
    };
    const say = (to, text) => { panel.dataset.state = to; said.textContent = text; again.hidden = to !== "failed"; };

    // One question at a time, and the last position of the sliders always wins: what moves
    // while the models answer is asked as soon as they do.
    let asking = false, stale = false;
    async function ask() {
      if (asking) { stale = true; say("asking", "Asking the models"); return; }
      asking = true;
      do {
        stale = false;
        const asked = changes(), started = performance.now();
        say("asking", "Asking the models");
        try {
          const answer = await fetch("demo/what-if", {
            method: "POST", headers: { "content-type": "application/json" },
            body: JSON.stringify({ loan_id: x.id, changes: asked }), signal: AbortSignal.timeout(20000),
          });
          if (!answer.ok) throw new Error(`the system answered ${answer.status}`);
          const { at_the_time: q } = await answer.json();
          if (!stale) {
            paint(q, Object.keys(asked).length > 0);
            say("answered", `Live: answered by the models in ${Math.round(performance.now() - started)} ms`);
          }
        } catch (err) {
          console.warn(err);
          if (!stale) {
            paint(null);
            say("failed", "The live system did not answer. The session may have ended.");
          }
        }
      } while (stale);
      asking = false;
    }
    // The first question loads the models of that month, so the first move is already quick.
    paint(base, false);
    ask();

    return [
      header(`Change anything about this real loan, all at once if you like. The models of ${month(x.listed)} answer as you move.`),
      panel,
      h("div", { class: "card", style: { padding: "8px 28px", overflow: "hidden" } }, sliders.map((s) => s.line)),
      h("p", { class: "small muted" }, "Every move is a question to the running system: it rebuilds the borrower and asks the models of that month again. Nothing you change is saved in the loan."),
      site.cta(about, true),
    ];
  }
});

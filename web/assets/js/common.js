// Shared code of the demo pages: data loading, formatting, the page frame and the motion.
// Every number on the site is read from data/: nothing about the result is written in the code.
"use strict";

const site = (() => {
  const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const LABELS = {
    good_buy: { short: "Good buy", long: "Good buy: bought, and it was repaid", key: "bought, repaid" },
    bad_buy: { short: "Bad buy", long: "Bad buy: bought, and it defaulted", key: "bought, defaulted" },
    good_skip: { short: "Good skip", long: "Good skip: skipped, and it defaulted", key: "skipped, it defaulted" },
    missed_opportunity: { short: "Missed", long: "Missed: skipped, and it was repaid", key: "skipped, it repaid" },
  };
  const PURPOSE = {
    debt_consolidation: "to pay off other debts", credit_card: "to pay off credit cards", other: "for something else",
    home_improvement: "to improve a home", small_business: "for a small business", house: "to buy a house",
    major_purchase: "for a large purchase", medical: "for medical bills", car: "to buy a car", moving: "to move house",
    vacation: "for a holiday", wedding: "for a wedding", renewable_energy: "for renewable energy", educational: "for studies",
  };
  const FEATURES = {
    annual_inc: "Yearly income", int_rate: "Interest rate", sub_grade: "Sub-grade", grade: "Grade letter",
    loan_amnt: "Loan amount", inq_last_6mths: "Credit applications", purpose: "Purpose", dti: "Debts / income",
    fico: "Credit score", mths_since_last_record: "Since last public record", emp_length: "Years in the job",
    revol_bal: "Card balance", open_acc: "Open credit lines", home_ownership: "Home", mths_since_last_delinq: "Since last late payment",
    revol_util: "Card use", verification_status: "Income checked", total_acc: "Credit lines ever", credit_history_months: "Credit history",
  };

  const pct = (v, n = 1) => `${(v * 100).toFixed(n)}%`;
  const dollars = (v) => `${Math.round(v).toLocaleString("en-US")} $`;
  const count = (v) => Math.round(v).toLocaleString("en-US");
  const month = (iso) => `${MONTHS[Number(iso.slice(5, 7)) - 1]} ${iso.slice(0, 4)}`;
  const longMonth = (iso) => new Date(`${iso}T00:00:00Z`).toLocaleString("en-US", { month: "long", year: "numeric", timeZone: "UTC" });

  const cache = {};
  const json = (path) => (cache[path] ||= fetch(path).then((r) => {
    if (!r.ok) throw new Error(`${path}: ${r.status}`);
    return r.json();
  }));
  const data = () => Promise.all([json("data/loans.json"), json("data/result.json"), json("data/site.json")])
    .then(([demo, result, about]) => ({ demo, result, about, byId: new Map(demo.loans.map((l) => [String(l.id), l])) }));

  // Element helper: h("div", {class: "x"}, "text", child)
  function h(tag, attrs = {}, ...children) {
    // "svg:a" is a link inside a drawing.
    const svg = tag.startsWith("svg:") || ["svg", "g", "rect", "circle", "line", "path", "text", "tspan", "defs", "marker", "polyline"].includes(tag);
    const el = svg ? document.createElementNS("http://www.w3.org/2000/svg", tag.replace("svg:", "")) : document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "text") el.textContent = v;
      else if (k === "style" && typeof v === "object") Object.assign(el.style, v);
      else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? "" : v);
    }
    for (const c of children.flat(Infinity)) if (c !== null && c !== undefined && c !== false) el.append(c instanceof Node ? c : document.createTextNode(String(c)));
    return el;
  }

  // The four steps of the visit, in the order the visitor is led through them.
  const steps = (about) => [
    ["index.html", "Home", "The headline: what the system earned against the grade."],
    ["how.html", "How it works", "The monthly loop, the minimum return it buys at, and why the comparison is fair."],
    ["loans.html", "The loans", "Real loans, every decision on show, the good calls and the bad ones."],
    [`try.html?id=${about.example}`, "Try it yourself", "Move a borrower's numbers and watch the models answer."],
  ];

  function frame(active, about) {
    document.body.dataset.live = about.live ? "true" : "false";
    const nav = h("nav", { class: "nav", "aria-label": "Main" },
      h("a", { class: "brand", href: "index.html" }, "Juan Garrido García ", h("span", {}, "· a credit risk notebook")),
      h("div", { class: "links" },
        ...steps(about).map(([href, t], i) => h("a", { href, "data-step": i + 1, "aria-current": t === active ? "page" : null }, h("span", { class: "n" }, i + 1), t)),
        about.live ? null : h("a", { class: "button", href: about.contact, "data-contact": "" }, "Ask for a live session")));
    document.body.prepend(nav);
    document.body.append(h("footer", {},
      h("div", { class: "inner" },
        h("div", {}, h("div", { class: "sign" }, "Juan Garrido García"),
          h("div", { class: "small" }, "Data Scientist, PhD. Designed the system, made every decision and orchestrated the AI agents that wrote the code.")),
        h("a", { class: "button", href: about.contact, "data-contact": "" }, "Contact me"))));
  }

  function cta(about, asking = false) {
    // Served by the system itself: the visitor is already in the live session.
    if (about.live) {
      return h("div", { class: "band row", "data-live-band": "", style: { justifyContent: "space-between", gap: "24px" } },
        h("div", { style: { flex: "1 1 420px" } },
          h("div", { class: "q", style: { fontSize: "26px" } }, "The full system is running right now"),
          h("div", { style: { color: "var(--soft)", marginTop: "6px" } },
            "This page is served by the live system in AWS. Behind it run the training, the model registry, the monitoring dashboards and the alerts.")),
        asking ? null : h("a", { class: "button", href: steps(about)[3][0] }, "Ask the live models"));
    }
    return h("div", { class: "band row", style: { justifyContent: "space-between", gap: "24px" } },
      h("div", { style: { flex: "1 1 420px" } },
        h("div", { class: "q", style: { fontSize: "26px" } }, "The full system runs in AWS, on demand"),
        h("div", { style: { color: "var(--soft)", marginTop: "6px" } },
          "This page is precomputed. The live system answers any change to any loan, and shows the training runs, the model registry, the monitoring dashboards and the alerts. Want to explore it in depth?")),
      h("a", { class: "button", href: about.contact, "data-contact": "" }, "Contact me for a private session"));
  }

  // The way on: a band at the end of steps 1 to 3 that leads to the next one. From the page
  // of a loan, the next step is to try that same loan.
  function next(about, step, loan) {
    const [href, title, line] = steps(about)[step];
    return h("a", { class: "next-band", href: loan ? `try.html?id=${loan}` : href, "data-next": step + 1 },
      h("div", {}, h("div", { class: "small muted" }, `Next, step ${step + 1} of 4`),
        h("div", { class: "q" }, title),
        h("div", { class: "muted" }, loan ? `Move the numbers of this borrower and watch the models answer.` : line)),
      h("span", { class: "go", "aria-hidden": "true" }, "\u2192"));
  }

  function motion() {
    document.documentElement.classList.add("js");
    const els = document.querySelectorAll("[data-reveal], [data-draw]");
    if (!("IntersectionObserver" in window)) { els.forEach((e) => e.classList.add("in")); return; }
    const io = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    }), { threshold: 0.15 });
    els.forEach((e) => {
      if (e.hasAttribute("data-draw") && e.getTotalLength) e.style.setProperty("--len", Math.ceil(e.getTotalLength()));
      io.observe(e);
    });
  }

  function fail(err) {
    const main = document.querySelector("main");
    main.replaceChildren(h("div", { class: "card" }, h("h2", {}, "The data could not be loaded"), h("p", { class: "muted" }, String(err))));
    console.error(err);
  }

  async function start(active, render) {
    try {
      const d = await data();
      frame(active, d.about);
      document.querySelector("main").replaceChildren(...[].concat(render(d)));
      motion();
      document.body.dataset.ready = "true";
    } catch (err) {
      fail(err);
    }
  }

  const param = (name) => new URLSearchParams(location.search).get(name);
  return { pct, dollars, count, month, longMonth, h, start, cta, next, param, LABELS, PURPOSE, FEATURES };
})();

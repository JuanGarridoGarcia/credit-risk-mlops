-- F7b, D-311, D-314: the business value as the system knows it at its own date. Scores of
-- every eligible loan of a month for the investors of the ladder (D-300), and, per cohort
-- and investor, the notes bought, the shortfall of K (D-310) and, once the cohort has
-- matured (term + 5 months, D-040), its annual return. Grafana reads both. Never edited
-- once merged (D-048).

-- migrate:up
-- One row per eligible loan of a month: the score of the model as the API served it, and
-- the scores the investor by grade and the random investor would have given it.
CREATE TABLE monitoring.business_scores (
    month        date             NOT NULL CHECK (month = date_trunc('month', month)),
    loan_id      bigint           NOT NULL,
    pd_version   text             NOT NULL,
    lgd_version  text             NOT NULL,
    rule_version text             NOT NULL,
    model        double precision NOT NULL,
    grade        double precision NOT NULL,
    random       double precision NOT NULL CHECK (random BETWEEN 0 AND 1),
    PRIMARY KEY (month, loan_id)
);

CREATE TABLE monitoring.business (
    cohort        date             NOT NULL CHECK (cohort = date_trunc('month', cohort)),
    investor      text             NOT NULL
                  CHECK (investor IN ('random', 'grade', 'model', 'oracle')),
    k             integer          NOT NULL CHECK (k >= 0),
    notes         integer          NOT NULL CHECK (notes BETWEEN 0 AND k),
    invested      double precision NOT NULL CHECK (invested >= 0),
    shortfall     double precision NOT NULL CHECK (shortfall BETWEEN 0 AND 1),
    matured       boolean          NOT NULL,
    -- Annual return of the cohort's notes with its idle money (D-301, D-302), once matured.
    annual_return double precision CHECK (annual_return >= -1),
    pd_version    text             NOT NULL,
    lgd_version   text             NOT NULL,
    rule_version  text             NOT NULL,
    computed_at   timestamptz      NOT NULL DEFAULT now(),
    PRIMARY KEY (cohort, investor),
    CHECK (matured OR annual_return IS NULL),
    CHECK (investor <> 'oracle' OR matured)
);

GRANT SELECT ON monitoring.business, monitoring.business_scores TO grafana_reader;

-- migrate:down
DROP TABLE monitoring.business;
DROP TABLE monitoring.business_scores;

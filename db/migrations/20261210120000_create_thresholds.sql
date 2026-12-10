-- F7b, D-304, D-312: the threshold of each month for each investor of the business value
-- (D-300), computed by the monthly flow from the eligible loans of the month before, scored
-- by the champion pair and its buy rule. The API reads the row of the investor "model" of
-- the month a loan was listed, for the pair it serves. Never edited once merged (D-048).

-- migrate:up
CREATE TABLE serving.thresholds (
    month       date             NOT NULL CHECK (month = date_trunc('month', month)),
    investor    text             NOT NULL CHECK (investor IN ('model', 'grade', 'random')),
    pd_version  text             NOT NULL,
    lgd_version text             NOT NULL,
    rule_version text            NOT NULL,
    -- The score of the K-th eligible loan of the month before; -Infinity when that month
    -- had fewer than K (everything passes), Infinity when K is 0 (nothing passes).
    threshold   double precision NOT NULL,
    k           integer          NOT NULL CHECK (k >= 0),
    -- Eligible (covered) loans of the month before, the ones the threshold was taken from.
    eligible    integer          NOT NULL CHECK (eligible >= 0),
    computed_at timestamptz      NOT NULL DEFAULT now(),
    PRIMARY KEY (month, investor, pd_version, lgd_version, rule_version)
);

-- migrate:down
DROP TABLE serving.thresholds;

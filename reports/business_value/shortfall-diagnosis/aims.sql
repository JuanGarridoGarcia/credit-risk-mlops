-- Counts only (D-310): no outcome, no return. For each month 2015-02..2015-10, each
-- investor and each aim of the grid: the threshold the system would have set (the score of
-- the ceil(aim x K)-th best eligible loan of the month before, as value.threshold), the one
-- it stored (to check the replica at aim 1.0) and the notes it would have bought (loans of
-- the month at or above it, at most K). Read-only.
WITH pairs AS (
  SELECT DISTINCT month, pd_version, lgd_version, rule_version
  FROM monitoring.business_scores WHERE month BETWEEN '2015-02-01' AND '2015-10-01'),
th AS (
  SELECT t.month, t.investor, t.threshold AS stored, t.k
  FROM serving.thresholds t JOIN pairs p USING (month, pd_version, lgd_version, rule_version)),
scores AS (
  SELECT b.month, v.investor, v.score
  FROM monitoring.business_scores b
  CROSS JOIN LATERAL (VALUES ('model', b.model), ('grade', b.grade), ('random', b.random))
    AS v(investor, score)
  WHERE b.month BETWEEN '2015-01-01' AND '2015-10-01'),
ranked AS (
  SELECT (month + interval '1 month')::date AS for_month, investor, score,
         row_number() OVER (PARTITION BY month, investor ORDER BY score DESC) AS rn
  FROM scores WHERE month <= '2015-09-01'),
aims AS (SELECT unnest(ARRAY[1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.75, 2.0]::numeric[]) AS aim),
cut AS (
  SELECT th.month, th.investor, a.aim, th.k, th.stored,
         coalesce((SELECT r.score FROM ranked r
                   WHERE r.for_month = th.month AND r.investor = th.investor
                     AND r.rn = ceil(a.aim * th.k)), '-Infinity'::float8) AS cut
  FROM th CROSS JOIN aims a)
SELECT c.month, c.investor, c.aim, c.k, c.stored, c.cut,
       least(c.k, (SELECT count(*) FROM scores s
                   WHERE s.month = c.month AND s.investor = c.investor AND s.score >= c.cut)) AS bought
FROM cut c ORDER BY c.aim, c.investor, c.month;

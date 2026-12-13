-- Counts only (D-310): no outcome, no return. For each month of the window 2015-02..2015-10
-- and each term: the loans scored, those at or above each investor's threshold of the
-- month (the pair that served it), the replayer's purchases, K and the eligible loans the
-- threshold was taken from. Read-only.
WITH t AS (
  SELECT month, investor, threshold, k, eligible, pd_version, lgd_version, rule_version
  FROM serving.thresholds WHERE month BETWEEN '2015-01-01' AND '2015-10-01'),
s AS (
  SELECT b.month, b.loan_id, b.model, b.grade, b.random, b.pd_version, b.lgd_version,
         b.rule_version, l.term
  FROM monitoring.business_scores b JOIN clean.listings l ON l.id = b.loan_id
  WHERE b.month BETWEEN '2015-01-01' AND '2015-10-01'),
bought AS (
  SELECT s.listed AS month, l.term, count(*) AS n
  FROM serving.purchases p JOIN serving.predictions s USING (prediction_id)
  JOIN clean.listings l ON l.id = p.loan_id
  WHERE p.client = 'replayer' AND s.listed BETWEEN '2015-01-01' AND '2015-10-01'
  GROUP BY 1, 2)
SELECT s.month, s.term, count(*) AS scored,
       count(*) FILTER (WHERE s.model >= tm.threshold) AS model_pass,
       count(*) FILTER (WHERE s.grade >= tg.threshold) AS grade_pass,
       count(*) FILTER (WHERE s.random >= tr.threshold) AS random_pass,
       max(b.n) AS model_bought, max(tm.k) AS k, max(tm.eligible) AS eligible_prev
FROM s
JOIN t tm ON tm.month = s.month AND tm.investor = 'model'
  AND (tm.pd_version, tm.lgd_version, tm.rule_version) = (s.pd_version, s.lgd_version, s.rule_version)
JOIN t tg ON tg.month = s.month AND tg.investor = 'grade'
  AND (tg.pd_version, tg.lgd_version, tg.rule_version) = (s.pd_version, s.lgd_version, s.rule_version)
JOIN t tr ON tr.month = s.month AND tr.investor = 'random'
  AND (tr.pd_version, tr.lgd_version, tr.rule_version) = (s.pd_version, s.lgd_version, s.rule_version)
LEFT JOIN bought b ON b.month = s.month AND b.term = s.term
GROUP BY 1, 2 ORDER BY 1, 2;

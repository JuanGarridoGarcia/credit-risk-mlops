-- Fingerprint of the system's decisions, month by month up to 2018-10, with no outcome:
-- the thresholds, the scores of the business value, the predictions, the purchases of the
-- simulated investor and the counts of each investor (no return). Floats rounded to 9 places.
WITH
th AS (SELECT month, md5(string_agg(concat_ws('|', investor, pd_version, lgd_version, rule_version,
        round(threshold::numeric, 9), k, eligible), ';' ORDER BY investor)) h
       FROM serving.thresholds WHERE month <= '2018-10-01' GROUP BY month),
sc AS (SELECT month, count(*) n, md5(string_agg(concat_ws('|', loan_id, pd_version, lgd_version, rule_version,
        round(model::numeric, 9), round(grade::numeric, 9), round(random::numeric, 9)), ';' ORDER BY loan_id)) h
       FROM monitoring.business_scores WHERE month <= '2018-10-01' GROUP BY month),
pr AS (SELECT listed AS month, count(*) n, md5(string_agg(concat_ws('|', loan_id, pd_version, lgd_version, rule_version,
        covered, round(pd::numeric, 9), round(lgd::numeric, 9), round(expected_return::numeric, 9), passes), ';'
        ORDER BY loan_id)) h
       FROM (SELECT DISTINCT ON (listed, loan_id) * FROM serving.predictions
             WHERE listed <= '2018-10-01' ORDER BY listed, loan_id, prediction_id) p GROUP BY listed),
bu AS (SELECT s.listed AS month, count(*) n, md5(string_agg(p.loan_id::text || '|' || p.amount::text, ';' ORDER BY p.loan_id)) h
       FROM serving.purchases p JOIN serving.predictions s USING (prediction_id)
       WHERE p.client = 'replayer' AND s.listed <= '2018-10-01' GROUP BY s.listed),
bz AS (SELECT cohort AS month, md5(string_agg(concat_ws('|', investor, k, notes, pd_version, lgd_version, rule_version), ';'
        ORDER BY investor)) h
       FROM monitoring.business WHERE cohort <= '2018-10-01' AND investor <> 'oracle' GROUP BY cohort)
SELECT json_agg(json_build_object('month', m.month, 'thresholds', th.h, 'scores', sc.h, 'scored', sc.n,
         'predictions', pr.h, 'predicted', pr.n, 'purchases', bu.h, 'bought', bu.n, 'business', bz.h)
       ORDER BY m.month)
FROM (SELECT month FROM th UNION SELECT month FROM sc UNION SELECT month FROM pr UNION SELECT month FROM bu
      UNION SELECT month FROM bz) m
LEFT JOIN th USING (month) LEFT JOIN sc USING (month) LEFT JOIN pr USING (month) LEFT JOIN bu USING (month)
LEFT JOIN bz USING (month);

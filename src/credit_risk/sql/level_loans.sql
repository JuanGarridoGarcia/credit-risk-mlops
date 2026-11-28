-- Step 6.3, D-169: the loans of the cohorts of the window of the level, with the features
-- the champions received (the first prediction of each loan) and what is known of their
-- outcome at the month %(at)s. Every loan, covered or not: the model to correct decides
-- which terms it covers.
WITH first AS (
    SELECT DISTINCT ON (loan_id) loan_id, listed, features
    FROM serving.predictions
    WHERE listed = ANY(%(cohorts)s)
    ORDER BY loan_id, prediction_id
)
SELECT f.loan_id, f.listed, f.features, o.loan_status, o.last_pymnt_d
FROM first AS f
LEFT JOIN clean.outcomes AS o ON o.id = f.loan_id AND o.period <= %(at)s::date
ORDER BY f.loan_id;

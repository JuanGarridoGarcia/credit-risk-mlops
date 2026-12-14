-- D-225 (E-121): one more kind of alert, a month whose thresholds exist but not for the
-- pair of champions the API serves (a champion changed outside the monthly flow). Once per
-- month and pair. Never edited once merged (D-048).

-- migrate:up
ALTER TABLE ops.alerts DROP CONSTRAINT alerts_kind_check;
ALTER TABLE ops.alerts ADD CONSTRAINT alerts_kind_check CHECK (
    kind IN ('flow_failed', 'promoted', 'rejected', 'rolled_back', 'model_load_failed',
             'reload_failed', 'prediction_drift', 'early_warning', 'performance_drop',
             'lgd_level_shift', 'no_champion_yet', 'no_threshold')
);
CREATE UNIQUE INDEX alerts_no_threshold_once
    ON ops.alerts (kind, period, version) WHERE kind = 'no_threshold';

-- migrate:down
DROP INDEX ops.alerts_no_threshold_once;
DELETE FROM ops.alerts WHERE kind = 'no_threshold';
ALTER TABLE ops.alerts DROP CONSTRAINT alerts_kind_check;
ALTER TABLE ops.alerts ADD CONSTRAINT alerts_kind_check CHECK (
    kind IN ('flow_failed', 'promoted', 'rejected', 'rolled_back', 'model_load_failed',
             'reload_failed', 'prediction_drift', 'early_warning', 'performance_drop',
             'lgd_level_shift', 'no_champion_yet')
);

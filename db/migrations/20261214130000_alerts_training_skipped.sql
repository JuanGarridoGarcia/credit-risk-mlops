-- D-226: one more kind of alert, a training whose hyperparameter search had no trial with a
-- score (NaN); the champion stays. Once per month and model. Never edited once merged (D-048).

-- migrate:up
ALTER TABLE ops.alerts DROP CONSTRAINT alerts_kind_check;
ALTER TABLE ops.alerts ADD CONSTRAINT alerts_kind_check CHECK (
    kind IN ('flow_failed', 'promoted', 'rejected', 'rolled_back', 'model_load_failed',
             'reload_failed', 'prediction_drift', 'early_warning', 'performance_drop',
             'lgd_level_shift', 'no_champion_yet', 'no_threshold', 'training_skipped')
);
CREATE UNIQUE INDEX alerts_training_skipped_once
    ON ops.alerts (kind, period, model) WHERE kind = 'training_skipped';

-- migrate:down
DROP INDEX ops.alerts_training_skipped_once;
DELETE FROM ops.alerts WHERE kind = 'training_skipped';
ALTER TABLE ops.alerts DROP CONSTRAINT alerts_kind_check;
ALTER TABLE ops.alerts ADD CONSTRAINT alerts_kind_check CHECK (
    kind IN ('flow_failed', 'promoted', 'rejected', 'rolled_back', 'model_load_failed',
             'reload_failed', 'prediction_drift', 'early_warning', 'performance_drop',
             'lgd_level_shift', 'no_champion_yet', 'no_threshold')
);

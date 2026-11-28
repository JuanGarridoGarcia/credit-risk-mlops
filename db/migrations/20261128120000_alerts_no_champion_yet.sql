-- D-158: one more kind of alert, the API started before any champion was registered (a
-- fresh system before its first training); severity info, so it is never delivered.
-- Never edited once merged (D-048).

-- migrate:up
ALTER TABLE ops.alerts DROP CONSTRAINT alerts_kind_check;
ALTER TABLE ops.alerts ADD CONSTRAINT alerts_kind_check CHECK (
    kind IN ('flow_failed', 'promoted', 'rejected', 'rolled_back', 'model_load_failed',
             'reload_failed', 'prediction_drift', 'early_warning', 'performance_drop',
             'lgd_level_shift', 'no_champion_yet')
);

-- migrate:down
DELETE FROM ops.alerts WHERE kind = 'no_champion_yet';
ALTER TABLE ops.alerts DROP CONSTRAINT alerts_kind_check;
ALTER TABLE ops.alerts ADD CONSTRAINT alerts_kind_check CHECK (
    kind IN ('flow_failed', 'promoted', 'rejected', 'rolled_back', 'model_load_failed',
             'reload_failed', 'prediction_drift', 'early_warning', 'performance_drop',
             'lgd_level_shift')
);

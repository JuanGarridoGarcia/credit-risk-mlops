-- D-230 (E-126): a task writes its row when it starts, as running, and beats every minute
-- (seen) until it ends. A process killed by the kernel or by ECS writes nothing more: its
-- row stays running and stops beating, which is how a dead task is told from a live one.
-- One more kind of alert, a task that died, once per row. Never edited once merged (D-048).

-- migrate:up
ALTER TABLE ops.task_runs DROP CONSTRAINT task_runs_state_check;
ALTER TABLE ops.task_runs ADD CONSTRAINT task_runs_state_check
    CHECK (state IN ('running', 'completed', 'failed'));
ALTER TABLE ops.task_runs ADD COLUMN seen timestamptz;
CREATE INDEX task_runs_running ON ops.task_runs (seen) WHERE state = 'running';

ALTER TABLE ops.alerts DROP CONSTRAINT alerts_kind_check;
ALTER TABLE ops.alerts ADD CONSTRAINT alerts_kind_check CHECK (
    kind IN ('flow_failed', 'promoted', 'rejected', 'rolled_back', 'model_load_failed',
             'reload_failed', 'prediction_drift', 'early_warning', 'performance_drop',
             'lgd_level_shift', 'no_champion_yet', 'no_threshold', 'training_skipped',
             'task_killed')
);
CREATE UNIQUE INDEX alerts_task_killed_once
    ON ops.alerts (kind, version) WHERE kind = 'task_killed';

-- migrate:down
DROP INDEX ops.alerts_task_killed_once;
DELETE FROM ops.alerts WHERE kind = 'task_killed';
ALTER TABLE ops.alerts DROP CONSTRAINT alerts_kind_check;
ALTER TABLE ops.alerts ADD CONSTRAINT alerts_kind_check CHECK (
    kind IN ('flow_failed', 'promoted', 'rejected', 'rolled_back', 'model_load_failed',
             'reload_failed', 'prediction_drift', 'early_warning', 'performance_drop',
             'lgd_level_shift', 'no_champion_yet', 'no_threshold', 'training_skipped')
);
DROP INDEX ops.task_runs_running;
DELETE FROM ops.task_runs WHERE state = 'running';
ALTER TABLE ops.task_runs DROP COLUMN seen;
ALTER TABLE ops.task_runs DROP CONSTRAINT task_runs_state_check;
ALTER TABLE ops.task_runs ADD CONSTRAINT task_runs_state_check
    CHECK (state IN ('completed', 'failed'));

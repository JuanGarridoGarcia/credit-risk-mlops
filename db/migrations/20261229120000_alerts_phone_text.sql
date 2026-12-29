-- D-268: what the phone shows of an alert, a headline and one plain sentence, beside the
-- technical message of the dashboards. Null in the alerts written before, and in the
-- infos, which are never delivered.

-- migrate:up
ALTER TABLE ops.alerts
    ADD COLUMN headline text,
    ADD COLUMN sentence text;

-- migrate:down
ALTER TABLE ops.alerts
    DROP COLUMN sentence,
    DROP COLUMN headline;

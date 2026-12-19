-- Applied only to the disposable verification database while running verify_db_failure.py.
-- Removed after the check; never include this probe in a production migration.
CREATE FUNCTION b2_history_failure_probe() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.load_factor = 1.23456789 THEN
        RAISE EXCEPTION 'b2_internal_sentinel simulation_history_outcome_check secret-host';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER b2_history_failure_probe_trigger
BEFORE INSERT ON simulation_history
FOR EACH ROW EXECUTE FUNCTION b2_history_failure_probe();

-- Cleanup executed after evidence collection:
-- DROP TRIGGER b2_history_failure_probe_trigger ON simulation_history;
-- DROP FUNCTION b2_history_failure_probe();

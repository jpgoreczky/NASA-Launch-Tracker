CREATE OR REPLACE TRIGGER trg_launches_net_change
AFTER UPDATE OF net ON launches
FOR EACH ROW
WHEN (OLD.net IS NOT NULL AND NEW.net IS NULL
   OR OLD.net IS NULL AND NEW.net IS NOT NULL
   OR OLD.net != NEW.net)   
BEGIN
    INSERT INTO schedule_changes (launch_id, old_net, new_net, old_precision, changed_at)
    VALUES (:OLD.launch_id, :OLD.net, :NEW.net, :OLD.net_precision, SYSTIMESTAMP);
END;
/

COMMIT;
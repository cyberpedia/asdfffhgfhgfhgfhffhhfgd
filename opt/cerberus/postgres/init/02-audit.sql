SET search_path TO cerberus, public;

CREATE OR REPLACE FUNCTION write_audit_log()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
  actor UUID;
  payload JSONB;
BEGIN
  actor := NULLIF(current_setting('app.user_id', TRUE), '')::uuid;

  IF TG_OP = 'DELETE' THEN
    payload := jsonb_build_object('old', to_jsonb(OLD));
    INSERT INTO audit_logs(tenant_id, actor_user_id, action, target_type, target_id, payload)
    VALUES (OLD.tenant_id, actor, TG_OP, TG_TABLE_NAME, COALESCE(OLD.id::text, ''), payload);
    RETURN OLD;
  ELSE
    payload := jsonb_build_object('old', to_jsonb(OLD), 'new', to_jsonb(NEW));
    INSERT INTO audit_logs(tenant_id, actor_user_id, action, target_type, target_id, payload)
    VALUES (NEW.tenant_id, actor, TG_OP, TG_TABLE_NAME, COALESCE(NEW.id::text, ''), payload);
    RETURN NEW;
  END IF;
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_users ON users;
CREATE TRIGGER trg_audit_users
AFTER INSERT OR UPDATE OR DELETE ON users
FOR EACH ROW EXECUTE FUNCTION write_audit_log();

DROP TRIGGER IF EXISTS trg_audit_challenges ON challenges;
CREATE TRIGGER trg_audit_challenges
AFTER INSERT OR UPDATE OR DELETE ON challenges
FOR EACH ROW EXECUTE FUNCTION write_audit_log();

DROP TRIGGER IF EXISTS trg_audit_solves ON solves;
CREATE TRIGGER trg_audit_solves
AFTER INSERT OR UPDATE OR DELETE ON solves
FOR EACH ROW EXECUTE FUNCTION write_audit_log();

DROP TRIGGER IF EXISTS trg_audit_feature_flags ON feature_flags;
CREATE TRIGGER trg_audit_feature_flags
AFTER INSERT OR UPDATE OR DELETE ON feature_flags
FOR EACH ROW EXECUTE FUNCTION write_audit_log();

CREATE OR REPLACE FUNCTION prevent_audit_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  RAISE EXCEPTION 'audit_logs is immutable';
END;
$$;

DROP TRIGGER IF EXISTS trg_prevent_audit_update ON audit_logs;
CREATE TRIGGER trg_prevent_audit_update
BEFORE UPDATE OR DELETE ON audit_logs
FOR EACH ROW EXECUTE FUNCTION prevent_audit_mutation();

CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE SCHEMA IF NOT EXISTS cerberus;
SET search_path TO cerberus, public;

CREATE TABLE IF NOT EXISTS tenants (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  username TEXT NOT NULL,
  email TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'player',
  pii_encrypted BYTEA,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, username),
  UNIQUE (tenant_id, email)
);

CREATE TABLE IF NOT EXISTS challenges (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  slug TEXT NOT NULL,
  title TEXT NOT NULL,
  category TEXT NOT NULL,
  points INTEGER NOT NULL CHECK (points > 0),
  enabled BOOLEAN NOT NULL DEFAULT true,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, slug)
);

CREATE TABLE IF NOT EXISTS solves (
  id BIGINT NOT NULL,
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  challenge_id UUID NOT NULL REFERENCES challenges(id) ON DELETE CASCADE,
  flag_hash TEXT NOT NULL,
  solved_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  PRIMARY KEY (id, solved_at)
) PARTITION BY RANGE (solved_at);

CREATE SEQUENCE IF NOT EXISTS solves_id_seq;
ALTER TABLE solves ALTER COLUMN id SET DEFAULT nextval('solves_id_seq');

CREATE TABLE IF NOT EXISTS audit_logs (
  id BIGSERIAL PRIMARY KEY,
  tenant_id UUID NOT NULL,
  actor_user_id UUID,
  action TEXT NOT NULL,
  target_type TEXT NOT NULL,
  target_id TEXT,
  payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS feature_flags (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
  flag_key TEXT NOT NULL,
  enabled BOOLEAN NOT NULL DEFAULT false,
  rules JSONB NOT NULL DEFAULT '{}'::jsonb,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, flag_key)
);

CREATE INDEX IF NOT EXISTS idx_users_tenant_id ON users(tenant_id);
CREATE INDEX IF NOT EXISTS idx_challenges_tenant_id ON challenges(tenant_id);
CREATE INDEX IF NOT EXISTS idx_solves_tenant_solved_at ON solves(tenant_id, solved_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_logs_tenant_created_at ON audit_logs(tenant_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_feature_flags_tenant ON feature_flags(tenant_id);

SELECT create_hypertable('audit_logs', by_range('created_at'), if_not_exists => TRUE, migrate_data => TRUE);

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_users_updated_at ON users;
CREATE TRIGGER trg_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

DROP TRIGGER IF EXISTS trg_feature_flags_updated_at ON feature_flags;
CREATE TRIGGER trg_feature_flags_updated_at
BEFORE UPDATE ON feature_flags
FOR EACH ROW
EXECUTE FUNCTION set_updated_at();

CREATE OR REPLACE FUNCTION ensure_solves_month_partition(p_ts TIMESTAMPTZ)
RETURNS void
LANGUAGE plpgsql
AS $$
DECLARE
  start_ts TIMESTAMPTZ := date_trunc('month', p_ts);
  end_ts TIMESTAMPTZ := (date_trunc('month', p_ts) + INTERVAL '1 month');
  partition_name TEXT := format('solves_%s', to_char(start_ts, 'YYYYMM'));
BEGIN
  EXECUTE format(
    'CREATE TABLE IF NOT EXISTS %I PARTITION OF solves FOR VALUES FROM (%L) TO (%L)',
    partition_name, start_ts, end_ts
  );
END;
$$;

SELECT ensure_solves_month_partition(now());
SELECT ensure_solves_month_partition(now() + INTERVAL '1 month');

CREATE OR REPLACE FUNCTION solves_partition_router()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  PERFORM ensure_solves_month_partition(NEW.solved_at);
  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_solves_partition_router ON solves;
CREATE TRIGGER trg_solves_partition_router
BEFORE INSERT ON solves
FOR EACH ROW
EXECUTE FUNCTION solves_partition_router();

ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE challenges ENABLE ROW LEVEL SECURITY;
ALTER TABLE solves ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE feature_flags ENABLE ROW LEVEL SECURITY;

CREATE OR REPLACE FUNCTION current_tenant()
RETURNS UUID
LANGUAGE sql
STABLE
AS $$
  SELECT NULLIF(current_setting('app.tenant_id', TRUE), '')::uuid
$$;

DROP POLICY IF EXISTS tenant_isolation_users ON users;
CREATE POLICY tenant_isolation_users ON users
  USING (tenant_id = current_tenant())
  WITH CHECK (tenant_id = current_tenant());

DROP POLICY IF EXISTS tenant_isolation_challenges ON challenges;
CREATE POLICY tenant_isolation_challenges ON challenges
  USING (tenant_id = current_tenant())
  WITH CHECK (tenant_id = current_tenant());

DROP POLICY IF EXISTS tenant_isolation_solves ON solves;
CREATE POLICY tenant_isolation_solves ON solves
  USING (tenant_id = current_tenant())
  WITH CHECK (tenant_id = current_tenant());

DROP POLICY IF EXISTS tenant_isolation_audit ON audit_logs;
CREATE POLICY tenant_isolation_audit ON audit_logs
  USING (tenant_id = current_tenant())
  WITH CHECK (tenant_id = current_tenant());

DROP POLICY IF EXISTS tenant_isolation_flags ON feature_flags;
CREATE POLICY tenant_isolation_flags ON feature_flags
  USING (tenant_id = current_tenant())
  WITH CHECK (tenant_id = current_tenant());

COMMENT ON COLUMN users.pii_encrypted IS 'Encrypt with pgp_sym_encrypt(value, key) and decrypt with pgp_sym_decrypt.';

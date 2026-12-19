--
-- SPDX-FileCopyrightText: Copyright The ThingsBoard Authors
-- SPDX-FileCopyrightText: Modifications Copyright ThingsBoard, Inc.
-- SPDX-License-Identifier: Apache-2.0 AND BUSL-1.1
--

-- Sprint 2: immutable simulation outcomes owned by one tenant and one user.
-- DDL is idempotent because a patch can be retried after a failure before its version is stamped.
CREATE TABLE IF NOT EXISTS simulation_history (
    run_id UUID NOT NULL CONSTRAINT simulation_history_pkey PRIMARY KEY,
    tenant_id UUID NOT NULL,
    user_id UUID NOT NULL,
    case_id VARCHAR(128) NOT NULL,
    load_factor DOUBLE PRECISION NOT NULL,
    created_at BIGINT NOT NULL,
    status VARCHAR(32) NOT NULL,
    result_json VARCHAR(8192),
    error_code VARCHAR(64),
    CONSTRAINT simulation_history_load_factor_check CHECK (load_factor >= 0.5 AND load_factor <= 1.5),
    CONSTRAINT simulation_history_outcome_check CHECK (
        (status = 'SUCCESS' AND result_json IS NOT NULL AND octet_length(result_json) <= 8192 AND error_code IS NULL) OR
        (status IN ('INVALID_INPUT', 'UNKNOWN_CASE', 'PAYLOAD_TOO_LARGE', 'UNSUPPORTED_MEDIA_TYPE', 'NOT_CONVERGED',
                    'SIMULATION_BAD_RESPONSE', 'SIMULATION_UNAVAILABLE', 'SIMULATION_TIMEOUT')
         AND result_json IS NULL AND error_code = status)
    )
);

CREATE INDEX IF NOT EXISTS idx_simulation_history_owner_page
    ON simulation_history(tenant_id, user_id, created_at DESC, run_id DESC);

CREATE INDEX IF NOT EXISTS idx_simulation_history_owner_run
    ON simulation_history(tenant_id, user_id, run_id);

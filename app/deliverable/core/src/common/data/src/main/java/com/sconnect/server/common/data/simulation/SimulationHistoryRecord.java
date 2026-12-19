package com.sconnect.server.common.data.simulation;

import java.io.Serializable;
import java.util.UUID;

/** Persisted outcome of an accepted simulation request. Rejected requests never reach this model. */
public record SimulationHistoryRecord(
        UUID runId,
        UUID tenantId,
        UUID userId,
        String caseId,
        double loadFactor,
        long createdAt,
        SimulationRunStatus status,
        String resultJson,
        String errorCode) implements Serializable {
}

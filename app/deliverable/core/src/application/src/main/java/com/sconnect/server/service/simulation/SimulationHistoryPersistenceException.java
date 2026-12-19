package com.sconnect.server.service.simulation;

/**
 * A history write failed for an internal storage reason. The fixed public message prevents the platform's generic
 * database handler from classifying a constraint failure as invalid client input or exposing the constraint name.
 */
public final class SimulationHistoryPersistenceException extends RuntimeException {
    // The platform's generic runtime-exception writer uses the servlet writer's default charset, so keep this
    // fallback ASCII-only to avoid producing question-mark mojibake before the JSON response is encoded.
    public static final String SAFE_MESSAGE = "Simulation history storage failed";

    public SimulationHistoryPersistenceException(Throwable cause) {
        super(SAFE_MESSAGE, cause);
    }
}

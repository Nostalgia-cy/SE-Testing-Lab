package com.sconnect.server.common.data.simulation;

/** Final, user-visible outcome of an accepted simulation run. */
public enum SimulationRunStatus {
    SUCCESS,
    INVALID_INPUT,
    UNKNOWN_CASE,
    PAYLOAD_TOO_LARGE,
    UNSUPPORTED_MEDIA_TYPE,
    NOT_CONVERGED,
    SIMULATION_BAD_RESPONSE,
    SIMULATION_UNAVAILABLE,
    SIMULATION_TIMEOUT
}

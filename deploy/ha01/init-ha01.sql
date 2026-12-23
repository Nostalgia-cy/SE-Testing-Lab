-- Runs once on first PostgreSQL start, after the main database (sconnect_ha01)
-- has been created by the official entrypoint. Keep all HA-01 data project-local.
CREATE DATABASE sconnect_ha01_events OWNER postgres;

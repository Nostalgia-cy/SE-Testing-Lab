package com.sconnect.server.service.simulation;

import com.sconnect.server.service.install.lts.V4_4_2_0Migration;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.*;

class SimulationHistorySchemaTest {
    private static final String CREATE_TABLE = "CREATE TABLE IF NOT EXISTS simulation_history (";

    private static Path moduleDir() {
        Path basedir = Path.of(System.getProperty("basedir", System.getProperty("user.dir")));
        if (Files.exists(basedir.resolve("src/main/data"))) {
            return basedir;
        }
        Path fromRoot = Path.of("app/deliverable/core/src/application").toAbsolutePath();
        if (Files.exists(fromRoot.resolve("src/main/data"))) {
            return fromRoot;
        }
        throw new IllegalStateException("cannot locate application module from " + basedir);
    }

    private static String read(Path path) throws IOException {
        return Files.readString(path);
    }

    private static String normalized(String value) {
        return value.replaceAll("\\s+", " ").trim();
    }

    private static String tableDdl(String sql) {
        int start = sql.indexOf(CREATE_TABLE);
        assertTrue(start >= 0, "simulation_history table missing");
        int end = sql.indexOf(");", start);
        assertTrue(end > start, "simulation_history table is not terminated");
        return normalized(sql.substring(start, end + 2));
    }

    private static void assertContainsNormalized(String haystack, String needle) {
        assertTrue(normalized(haystack).contains(normalized(needle)), () -> "missing schema fragment: " + needle);
    }

    @Test
    void freshInstallAndFormalUpgradeShareTheSameTableAndOwnershipIndexes() throws IOException {
        Path module = moduleDir();
        Path daoResources = module.getParent().resolve("dao/src/main/resources/sql");
        String fresh = read(daoResources.resolve("schema-entities.sql"));
        String indexes = read(daoResources.resolve("schema-entities-idx.sql"));
        String upgrade = read(module.resolve("src/main/data/upgrade/lts/4.4.2.0/schema_update.sql"));

        assertEquals(tableDdl(fresh), tableDdl(upgrade), "fresh and upgraded table definitions drifted");
        String pageIndex = "CREATE INDEX IF NOT EXISTS idx_simulation_history_owner_page "
                + "ON simulation_history(tenant_id, user_id, created_at DESC, run_id DESC);";
        String runIndex = "CREATE INDEX IF NOT EXISTS idx_simulation_history_owner_run "
                + "ON simulation_history(tenant_id, user_id, run_id);";
        assertContainsNormalized(indexes, pageIndex);
        assertContainsNormalized(indexes, runIndex);
        assertContainsNormalized(upgrade, pageIndex);
        assertContainsNormalized(upgrade, runIndex);
    }

    @Test
    void databaseBackstopsBytesStatusOutcomeAndRangeWithoutChangingTheHistoricalSlot() throws IOException {
        Path module = moduleDir();
        Path daoResources = module.getParent().resolve("dao/src/main/resources/sql");
        String fresh = read(daoResources.resolve("schema-entities.sql"));
        String upgrade = read(module.resolve("src/main/data/upgrade/lts/4.4.2.0/schema_update.sql"));
        String historical = read(module.resolve("src/main/data/upgrade/lts/4.4.1.0/schema_update.sql"));

        for (String ddl : new String[]{fresh, upgrade}) {
            String table = tableDdl(ddl);
            assertTrue(table.contains("octet_length(result_json) <= 8192"));
            for (var status : com.sconnect.server.common.data.simulation.SimulationRunStatus.values()) {
                assertTrue(table.contains("'" + status.name() + "'"), status.name());
            }
            assertTrue(table.contains("error_code = status"));
            assertTrue(table.contains("load_factor >= 0.5 AND load_factor <= 1.5"));
            assertTrue(table.contains("result_json IS NOT NULL"));
            assertTrue(table.contains("result_json IS NULL"));
        }
        assertEquals("4.4.2.0", new V4_4_2_0Migration().getVersion());
        assertFalse(historical.contains("simulation_history"), "the already stamped 4.4.1.0 slot must stay unchanged");
    }
}

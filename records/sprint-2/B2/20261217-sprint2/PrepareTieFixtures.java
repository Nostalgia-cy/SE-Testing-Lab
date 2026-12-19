import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.Types;

/** Inserts four controlled rows with one identical timestamp for stable SQL/API paging checks. */
class PrepareTieFixtures {
    private static final String CASE = "two-bus-20kv-v1";
    private static final long SAME_TIME = 1797494400456L;

    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("usage: PrepareTieFixtures <tenantId> <userId>");
        String password = Files.readString(Path.of(System.getenv("DB_PASSWORD_FILE"))).trim();
        try (Connection connection = DriverManager.getConnection(
                "jdbc:postgresql://127.0.0.1:28819/b2s2freshcore", "postgres", password)) {
            connection.setAutoCommit(false);
            try (PreparedStatement insert = connection.prepareStatement("""
                    INSERT INTO simulation_history
                        (run_id, tenant_id, user_id, case_id, load_factor, created_at, status, result_json, error_code)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (run_id) DO NOTHING
                    """)) {
                for (int i = 1; i <= 4; i++) {
                    String runId = "00000000-0000-0000-0000-00000000a00" + i;
                    String status = switch (i) {
                        case 2 -> "NOT_CONVERGED";
                        case 3 -> "SIMULATION_TIMEOUT";
                        default -> "SUCCESS";
                    };
                    double factor = switch (i) {
                        case 1 -> 0.5;
                        case 2 -> 1.0;
                        case 3 -> 1.25;
                        default -> 1.5;
                    };
                    String result = status.equals("SUCCESS") ? resultJson(runId, factor) : null;
                    insert.setObject(1, java.util.UUID.fromString(runId));
                    insert.setObject(2, java.util.UUID.fromString(args[0]));
                    insert.setObject(3, java.util.UUID.fromString(args[1]));
                    insert.setString(4, CASE);
                    insert.setDouble(5, factor);
                    insert.setLong(6, SAME_TIME);
                    insert.setString(7, status);
                    insert.setString(8, result);
                    if (result == null) insert.setString(9, status); else insert.setNull(9, Types.VARCHAR);
                    insert.executeUpdate();
                }
            }
            connection.commit();
        }
        System.out.println("PASS controlled owner fixture: 4 rows, identical created_at=" + SAME_TIME);
    }

    private static String resultJson(String runId, double factor) {
        return "{\"runId\":\"" + runId + "\",\"caseId\":\"" + CASE + "\",\"loadFactor\":" + factor
                + ",\"converged\":true,\"buses\":[{\"id\":\"BUS-SLACK\",\"voltagePu\":1.0},"
                + "{\"id\":\"BUS-LOAD\",\"voltagePu\":0.999}],\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.0}]}";
    }
}

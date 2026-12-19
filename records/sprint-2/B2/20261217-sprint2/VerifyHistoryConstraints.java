import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.sql.Types;
import java.util.UUID;

/** Exercises database checks directly; every invalid row must be rejected with SQLState 23514. */
class VerifyHistoryConstraints {
    private static final String CASE = "two-bus-20kv-v1";
    private static final UUID TENANT = UUID.fromString("00000000-0000-0000-0000-000000000001");
    private static final UUID USER = UUID.fromString("00000000-0000-0000-0000-000000000002");

    public static void main(String[] args) throws Exception {
        String password = Files.readString(Path.of(System.getenv("DB_PASSWORD_FILE"))).trim();
        try (Connection connection = DriverManager.getConnection(
                "jdbc:postgresql://127.0.0.1:28819/b2s2freshcore", "postgres", password)) {
            String tooManyBytes = "\"" + "界".repeat(3000) + "\"";
            if (tooManyBytes.length() > 8192 || tooManyBytes.getBytes(java.nio.charset.StandardCharsets.UTF_8).length <= 8192) {
                throw new AssertionError("test value must fit VARCHAR characters while exceeding the byte limit");
            }
            expectCheck("load factor below 0.5", connection, "00000000-0000-0000-0000-00000000c001", 0.49,
                    "SUCCESS", "{}", null);
            expectCheck("load factor above 1.5", connection, "00000000-0000-0000-0000-00000000c002", 1.51,
                    "SUCCESS", "{}", null);
            expectCheck("success without result", connection, "00000000-0000-0000-0000-00000000c003", 1.0,
                    "SUCCESS", null, null);
            expectCheck("success with error code", connection, "00000000-0000-0000-0000-00000000c008", 1.0,
                    "SUCCESS", "{}", "NOT_CONVERGED");
            expectCheck("failure with result", connection, "00000000-0000-0000-0000-00000000c004", 1.0,
                    "NOT_CONVERGED", "{}", "NOT_CONVERGED");
            expectCheck("error code differs from status", connection, "00000000-0000-0000-0000-00000000c005", 1.0,
                    "NOT_CONVERGED", null, "SIMULATION_TIMEOUT");
            expectCheck("unknown status", connection, "00000000-0000-0000-0000-00000000c006", 1.0,
                    "BOGUS", null, "BOGUS");
            expectCheck("result over 8192 UTF-8 bytes despite fitting VARCHAR(8192)", connection,
                    "00000000-0000-0000-0000-00000000c007", 1.0, "SUCCESS", tooManyBytes, null);

            String exactLimit = "{\"x\":\"" + "a".repeat(8184) + "\"}";
            if (exactLimit.getBytes(java.nio.charset.StandardCharsets.UTF_8).length != 8192) {
                throw new AssertionError("boundary fixture must be exactly 8192 bytes");
            }
            UUID boundaryId = UUID.fromString("00000000-0000-0000-0000-00000000c098");
            try {
                insert(connection, boundaryId, 1.0, "SUCCESS", exactLimit, null);
                System.out.println("PASS result of exactly 8192 UTF-8 bytes accepted by database bound");
            } finally {
                try (PreparedStatement delete = connection.prepareStatement("delete from simulation_history where run_id=?")) {
                    delete.setObject(1, boundaryId);
                    delete.executeUpdate();
                }
            }

            UUID validId = UUID.fromString("00000000-0000-0000-0000-00000000c099");
            try {
                insert(connection, validId, 1.0, "SUCCESS", "{}", null);
                try {
                    insert(connection, validId, 1.0, "SUCCESS", "{}", null);
                    throw new AssertionError("duplicate run_id was accepted");
                } catch (SQLException duplicate) {
                    if (!"23505".equals(duplicate.getSQLState())) throw duplicate;
                    System.out.println("PASS duplicate run_id rejected with SQLState " + duplicate.getSQLState());
                }
            } finally {
                try (PreparedStatement delete = connection.prepareStatement("delete from simulation_history where run_id=?")) {
                    delete.setObject(1, validId);
                    delete.executeUpdate();
                }
            }
        }
    }

    private static void expectCheck(String label, Connection connection, String id, double factor,
                                    String status, String result, String errorCode) throws SQLException {
        try {
            insert(connection, UUID.fromString(id), factor, status, result, errorCode);
            throw new AssertionError(label + " was accepted");
        } catch (SQLException expected) {
            if (!"23514".equals(expected.getSQLState())) throw expected;
            System.out.println("PASS " + label + " rejected with SQLState " + expected.getSQLState());
        }
    }

    private static void insert(Connection connection, UUID id, double factor, String status,
                               String result, String errorCode) throws SQLException {
        try (PreparedStatement insert = connection.prepareStatement("""
                INSERT INTO simulation_history
                    (run_id, tenant_id, user_id, case_id, load_factor, created_at, status, result_json, error_code)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """)) {
            insert.setObject(1, id);
            insert.setObject(2, TENANT);
            insert.setObject(3, USER);
            insert.setString(4, CASE);
            insert.setDouble(5, factor);
            insert.setLong(6, 1797494400456L);
            insert.setString(7, status);
            insert.setString(8, result);
            if (errorCode == null) insert.setNull(9, Types.VARCHAR); else insert.setString(9, errorCode);
            insert.executeUpdate();
        }
    }
}

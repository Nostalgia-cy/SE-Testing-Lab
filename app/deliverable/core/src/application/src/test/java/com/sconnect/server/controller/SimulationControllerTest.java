package com.sconnect.server.controller;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpServer;
import com.sconnect.server.common.data.id.TenantId;
import com.sconnect.server.common.data.id.UserId;
import com.sconnect.server.common.data.security.Authority;
import com.sconnect.server.common.data.page.PageData;
import com.sconnect.server.common.data.simulation.SimulationHistoryRecord;
import com.sconnect.server.common.data.simulation.SimulationRunStatus;
import com.sconnect.server.dao.simulation.SimulationHistoryDao;
import com.sconnect.server.service.security.model.SecurityUser;
import com.sconnect.server.service.simulation.InMemorySimulationHistoryDao;
import com.sconnect.server.service.simulation.SimulationClient;
import com.sconnect.server.service.simulation.SimulationHistoryPersistenceException;
import com.sconnect.server.service.simulation.SimulationHistoryService;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.aop.framework.ProxyFactory;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.authentication.TestingAuthenticationToken;
import org.springframework.security.authorization.method.AuthorizationManagerBeforeMethodInterceptor;
import org.springframework.security.core.context.SecurityContextHolder;

import java.net.ConnectException;
import java.net.InetSocketAddress;
import java.net.NoRouteToHostException;
import java.net.URI;
import java.net.UnknownHostException;
import java.net.http.HttpConnectTimeoutException;
import java.net.http.HttpTimeoutException;
import java.nio.channels.UnresolvedAddressException;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;

import static org.junit.jupiter.api.Assertions.*;

class SimulationControllerTest {
    private static final String CASE = "two-bus-20kv-v1";
    private static final String REQUEST = "{\"caseId\":\"" + CASE + "\"}";
    private static final TenantId TENANT = TenantId.fromUUID(UUID.randomUUID());
    private static final UserId USER = new UserId(UUID.randomUUID());
    private static final long CREATED_AT = Instant.parse("2026-12-17T02:00:00Z").toEpochMilli();
    private static final Clock CLOCK = Clock.fixed(Instant.ofEpochMilli(CREATED_AT), ZoneOffset.UTC);
    private static final String VALID = """
            {"caseId":"two-bus-20kv-v1","converged":true,
             "buses":[{"id":"BUS-LOAD","voltagePu":0.9991989968543008},
                      {"id":"BUS-SLACK","voltagePu":1.0}],
             "lines":[{"id":"LINE-1","loadingPercent":30.16272930776498}]}
            """;

    private final ObjectMapper mapper = new ObjectMapper();
    private final InMemorySimulationHistoryDao historyDao = new InMemorySimulationHistoryDao();
    private final SimulationHistoryService history = new SimulationHistoryService(historyDao);
    private final AtomicReference<String> sentBody = new AtomicReference<>();
    private HttpServer downstream;
    private SimulationController controller;
    private SecurityUser engineer;
    private volatile String response;
    private volatile int calls;
    private volatile int status;
    private volatile long delayMs;
    private volatile long bodyDelayMs;

    @BeforeEach
    void setup() throws Exception {
        downstream = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        downstream.createContext("/run", exchange -> {
            try (exchange) {
                calls++;
                sentBody.set(new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
                if (delayMs > 0) {
                    try {
                        Thread.sleep(delayMs);
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                        return;
                    }
                }
                byte[] bytes = response.getBytes(StandardCharsets.UTF_8);
                exchange.sendResponseHeaders(status, bytes.length);
                var output = exchange.getResponseBody();
                if (bodyDelayMs > 0 && bytes.length > 0) {
                    output.write(bytes, 0, 1);
                    output.flush();
                    try {
                        Thread.sleep(bodyDelayMs);
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                        return;
                    }
                    output.write(bytes, 1, bytes.length - 1);
                } else {
                    output.write(bytes);
                }
                output.flush();
            }
        });
        downstream.start();
        status = 200;
        response = VALID;
        delayMs = 0;
        bodyDelayMs = 0;
        historyDao.clear();
        engineer = principal(TENANT);
        controller = controllerFor(1000, 2000);
    }

    @AfterEach
    void stop() {
        Thread.interrupted();
        SecurityContextHolder.clearContext();
        downstream.stop(0);
    }

    private SecurityUser principal(TenantId tenantId) {
        var user = new SecurityUser(USER);
        user.setTenantId(tenantId);
        user.setAuthority(Authority.SIMULATION_ENGINEER);
        user.setEmail("engineer@example.invalid");
        return user;
    }

    private SimulationController controllerFor(int connectMs, int requestMs) {
        URI uri = URI.create("http://127.0.0.1:" + downstream.getAddress().getPort() + "/run");
        return new SimulationController(mapper, history, uri, connectMs, requestMs, CLOCK);
    }

    private ResponseEntity<?> run(String json) {
        return controller.handle(json.getBytes(StandardCharsets.UTF_8), TENANT, USER);
    }

    private JsonNode body(ResponseEntity<?> response) {
        return mapper.valueToTree(response.getBody());
    }

    private void assertError(ResponseEntity<?> actual, int expectedStatus, String expectedCode, String expectedMessage) {
        assertEquals(expectedStatus, actual.getStatusCode().value());
        JsonNode body = body(actual);
        assertEquals(1, body.size());
        assertTrue(body.has("error"));
        assertEquals(expectedCode, body.at("/error/code").asText());
        assertEquals(expectedMessage, body.at("/error/message").asText());
        String serialized = body.toString();
        assertFalse(serialized.contains("internal.invalid"));
        assertFalse(serialized.contains("secret-token"));
        assertFalse(serialized.contains("http://"));
    }

    private static String errorBody(String code) {
        return "{\"error\":{\"code\":\"" + code
                + "\",\"message\":\"internal.invalid secret-token http://downstream\"}}";
    }

    @Test
    void methodSecurityAllowsOnlyTenantBoundEngineerBeforeDispatch() {
        var factory = new ProxyFactory(controller);
        factory.setProxyTargetClass(true);
        factory.addAdvisor(AuthorizationManagerBeforeMethodInterceptor.preAuthorize());
        var secured = (SimulationController) factory.getProxy();
        byte[] request = REQUEST.getBytes(StandardCharsets.UTF_8);
        for (String role : new String[]{"CUSTOMER_USER", "SYS_ADMIN", "TENANT_ADMIN"}) {
            SecurityContextHolder.getContext().setAuthentication(new TestingAuthenticationToken(engineer, null, role));
            assertThrows(AccessDeniedException.class,
                    () -> secured.run(MediaType.APPLICATION_JSON_VALUE, request, engineer));
        }
        var invalidTenant = principal(TenantId.SYS_TENANT_ID);
        SecurityContextHolder.getContext().setAuthentication(
                new TestingAuthenticationToken(invalidTenant, null, "SIMULATION_ENGINEER"));
        assertThrows(AccessDeniedException.class,
                () -> secured.run(MediaType.APPLICATION_JSON_VALUE, request, invalidTenant));
        assertEquals(0, calls);

        SecurityContextHolder.getContext().setAuthentication(
                new TestingAuthenticationToken(engineer, null, "SIMULATION_ENGINEER"));
        assertEquals(200, secured.run(MediaType.APPLICATION_JSON_VALUE, request, engineer).getStatusCode().value());
        assertEquals(1, calls);
    }

    @Test
    void fixedCaseReturnsPublicShapeDistinctRunIdsAndDefaultLoadFactor() {
        var first = controller.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
        var second = controller.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);

        assertEquals(200, first.getStatusCode().value());
        JsonNode body = body(first);
        assertEquals(6, body.size());
        for (String field : List.of("runId", "caseId", "loadFactor", "converged", "buses", "lines")) {
            assertTrue(body.has(field));
        }
        UUID firstRun = UUID.fromString(body.get("runId").asText());
        UUID secondRun = UUID.fromString(body(second).get("runId").asText());
        assertNotEquals(firstRun, secondRun);
        assertEquals(CASE, body.get("caseId").asText());
        assertEquals(1.0, body.get("loadFactor").asDouble());
        assertTrue(body.get("converged").booleanValue());
        assertEquals(2, body.get("buses").size());
        assertEquals(1, body.get("lines").size());
        assertEquals("{\"caseId\":\"two-bus-20kv-v1\"}", sentBody.get());
        assertFalse(body.has("diagnostics"));
        assertEquals(2, historyDao.all().size());
        assertEquals(SimulationRunStatus.SUCCESS, historyDao.all().get(0).status());
    }

    @Test
    void loadFactorDefaultsAndInclusiveBoundsAreAcceptedAndForwarded() throws Exception {
        for (var value : new Object[][]{{0.5, 0.5}, {1, 1.0}, {1.25, 1.25}, {1.5, 1.5}}) {
            String json = "{\"caseId\":\"" + CASE + "\",\"loadFactor\":" + value[0] + "}";
            var actual = run(json);
            assertEquals(200, actual.getStatusCode().value(), json);
            assertEquals((double) value[1], body(actual).get("loadFactor").asDouble());
            assertEquals((double) value[1], mapper.readTree(sentBody.get()).get("loadFactor").asDouble());
        }
        assertEquals(4, calls);
        assertEquals(4, historyDao.all().size());
        assertTrue(historyDao.all().stream().allMatch(r -> r.status() == SimulationRunStatus.SUCCESS));
    }

    @Test
    void requestAcceptsOnlyKnownObjectAndValidLoadFactor() {
        for (String invalid : new String[]{
                "", " ", "null", "[]", "1", "\"two-bus-20kv-v1\"", "{}",
                "{\"caseId\":null}", "{\"caseId\":1}", "{\"caseId\":true}", "{\"caseId\":\"\"}",
                "{\"caseId\":\"   \"}",
                "{\"caseId\":\"" + CASE + "\",\"tenantId\":\"forged\"}",
                "{\"caseId\":\"" + CASE + "\",\"userId\":\"forged\"}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":0.49}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":1.51}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":true}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":\"1.0\"}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":null}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":{}}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":[]}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":1e400}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":NaN}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":Infinity}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":1.0,\"loadFactor\":1.0}",
                "{\"caseId\":\"" + CASE + "\",\"loadFactor\":1.0,\"extra\":1}",
                "{\"caseId\":\"" + CASE + "\"} {}",
                "{\"caseId\":\"" + CASE + "\"}}",
                "{\"caseId\":\"" + CASE + "\",}",
        }) {
            assertError(run(invalid), 400, "INVALID_INPUT", "输入参数错误");
        }
        assertError(controller.handle(null, TENANT, USER), 400, "INVALID_INPUT", "输入参数错误");
        assertError(controller.handle(new byte[]{(byte) 0xC3, (byte) 0x28}, TENANT, USER),
                400, "INVALID_INPUT", "输入参数错误");
        assertError(run("{\"caseId\":\"missing\"}"), 404, "UNKNOWN_CASE", "算例不存在");
        assertError(run("{\"caseId\":\"TWO-BUS-20KV-V1\"}"), 404, "UNKNOWN_CASE", "算例不存在");
        assertError(run("{\"caseId\":\" " + CASE + "\"}"), 404, "UNKNOWN_CASE", "算例不存在");
        assertEquals(0, calls);
        assertTrue(historyDao.all().isEmpty(), "rejected requests must not create history");
    }

    @Test
    void enforcesExactly4096RequestBytes() {
        byte[] canonical = REQUEST.getBytes(StandardCharsets.UTF_8);
        byte[] atLimit = new byte[4096];
        System.arraycopy(canonical, 0, atLimit, 0, canonical.length);
        Arrays.fill(atLimit, canonical.length, atLimit.length, (byte) ' ');
        assertEquals(200, controller.handle(atLimit, TENANT, USER).getStatusCode().value());
        assertEquals(1, calls);

        byte[] overLimit = Arrays.copyOf(atLimit, 4097);
        overLimit[4096] = ' ';
        assertError(controller.handle(overLimit, TENANT, USER), 413, "PAYLOAD_TOO_LARGE", "请求体过大");
        assertEquals(1, calls);
        assertEquals(1, historyDao.all().size());
    }

    @Test
    void acceptsOnlyApplicationJsonMediaType() {
        byte[] request = REQUEST.getBytes(StandardCharsets.UTF_8);
        for (String contentType : new String[]{
                null, "", "text/plain", "application/json-patch+json"
        }) {
            assertError(controller.run(contentType, request, engineer),
                    415, "UNSUPPORTED_MEDIA_TYPE", "请求格式错误");
        }
        assertEquals(200, controller.run("application/json;charset=UTF-8", request, engineer).getStatusCode().value());
        assertEquals(1, calls);
        assertEquals(1, historyDao.all().size());
    }

    @Test
    void mapsEveryConfirmedDownstreamBusinessStatusWithoutLeakingDiagnostics() {
        assertMapped(400, errorBody("INVALID_INPUT"), 400, "INVALID_INPUT", "输入参数错误", SimulationRunStatus.INVALID_INPUT);
        assertMapped(404, errorBody("UNKNOWN_CASE"), 404, "UNKNOWN_CASE", "算例不存在", SimulationRunStatus.UNKNOWN_CASE);
        assertMapped(413, errorBody("PAYLOAD_TOO_LARGE"), 413, "PAYLOAD_TOO_LARGE", "请求体过大", SimulationRunStatus.PAYLOAD_TOO_LARGE);
        assertMapped(415, errorBody("UNSUPPORTED_MEDIA_TYPE"), 415, "UNSUPPORTED_MEDIA_TYPE", "请求格式错误", SimulationRunStatus.UNSUPPORTED_MEDIA_TYPE);
        assertMapped(422, errorBody("NOT_CONVERGED"), 422, "NOT_CONVERGED", "仿真未收敛", SimulationRunStatus.NOT_CONVERGED);
        assertMapped(500, errorBody("INTERNAL_ERROR"), 502, "SIMULATION_BAD_RESPONSE", "仿真计算失败", SimulationRunStatus.SIMULATION_BAD_RESPONSE);
        assertMapped(503, "{\"error\":{\"message\":\"http://internal.invalid secret-token\"}}",
                503, "SIMULATION_UNAVAILABLE", "仿真服务不可用", SimulationRunStatus.SIMULATION_UNAVAILABLE);

        for (var mismatch : new Object[][]{
                {400, errorBody("UNKNOWN_CASE")}, {404, errorBody("INVALID_INPUT")},
                {413, errorBody("INTERNAL_ERROR")}, {415, "{}"}, {422, errorBody("INTERNAL_ERROR")},
                {400, "malformed"}, {201, VALID}, {418, errorBody("NOT_CONVERGED")},
        }) {
            assertMapped((int) mismatch[0], (String) mismatch[1],
                    502, "SIMULATION_BAD_RESPONSE", "仿真计算失败", SimulationRunStatus.SIMULATION_BAD_RESPONSE);
        }
    }

    private void assertMapped(int downstreamStatus, String downstreamBody,
                              int coreStatus, String code, String message, SimulationRunStatus historyStatus) {
        status = downstreamStatus;
        response = downstreamBody;
        List<UUID> before = historyDao.all().stream().map(SimulationHistoryRecord::runId).toList();
        assertError(run(REQUEST), coreStatus, code, message);
        SimulationHistoryRecord last = historyDao.all().stream()
                .filter(record -> !before.contains(record.runId())).findFirst().orElseThrow();
        assertEquals(historyStatus, last.status());
        assertEquals(code, last.errorCode());
        assertNull(last.resultJson());
        assertEquals(CREATED_AT, last.createdAt());
    }

    @Test
    void rejectsEveryInvalidHttp200ShapeAsBadResponse() {
        List<String> invalid = List.of(
                "", "null", "[]", "{}", "malformed", "{} {}",
                VALID.replace("\"caseId\":\"two-bus-20kv-v1\"", "\"caseId\":\"other\""),
                VALID.replace("\"converged\":true", "\"converged\":false"),
                VALID.replace("\"converged\":true", "\"converged\":\"true\""),
                VALID.replace("\"converged\":true", "\"converged\":1"),
                VALID.replace("\"lines\":", "\"diagnostics\":\"secret-token\",\"lines\":"),
                "{\"caseId\":\"two-bus-20kv-v1\",\"converged\":true,\"buses\":[],"
                        + "\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16272930776498}]}",
                "{\"caseId\":\"two-bus-20kv-v1\",\"converged\":true,"
                        + "\"buses\":[{\"id\":\"BUS-SLACK\",\"voltagePu\":1.0}],"
                        + "\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16272930776498}]}",
                VALID.replace("\"BUS-LOAD\"", "\"BUS-SLACK\""),
                VALID.replace("\"BUS-LOAD\"", "\"BUS-EXTRA\""),
                VALID.replace("\"voltagePu\":1.0", "\"voltagePu\":true"),
                VALID.replace("\"voltagePu\":1.0", "\"voltagePu\":\"1.0\""),
                VALID.replace("\"voltagePu\":1.0", "\"voltagePu\":null"),
                VALID.replace("\"voltagePu\":1.0", "\"voltagePu\":1e400"),
                VALID.replace("\"id\":\"LINE-1\"", "\"id\":\"LINE-2\""),
                VALID.replace("\"loadingPercent\":30.16272930776498", "\"loadingPercent\":true"),
                VALID.replace("\"loadingPercent\":30.16272930776498", "\"loadingPercent\":\"30\""),
                VALID.replace("\"loadingPercent\":30.16272930776498", "\"loadingPercent\":NaN"),
                VALID.replace("\"converged\":true", "\"converged\":true,\"converged\":true"),
                VALID.replace("\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16272930776498}]", "\"lines\":[]"),
                VALID.replace("\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16272930776498}]",
                        "\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16},{\"id\":\"LINE-1\",\"loadingPercent\":30.16}]")
        );
        for (String invalidResponse : invalid) {
            status = 200;
            response = invalidResponse;
            var actual = run(REQUEST);
            assertEquals(502, actual.getStatusCode().value(), invalidResponse);
            assertError(actual, 502, "SIMULATION_BAD_RESPONSE", "仿真计算失败");
            JsonNode body = body(actual);
            assertFalse(body.has("runId"));
            assertFalse(body.has("buses"));
            assertFalse(body.has("lines"));
        }
    }

    @Test
    void acceptedSuccessAndFailureAreRecordedWithTrustedIdentityAndTime() {
        var success = run(REQUEST);
        UUID runId = UUID.fromString(body(success).at("/runId").asText());
        SimulationHistoryRecord saved = historyDao.all().get(0);
        assertEquals(runId, saved.runId());
        assertEquals(TENANT.getId(), saved.tenantId());
        assertEquals(USER.getId(), saved.userId());
        assertEquals(CASE, saved.caseId());
        assertEquals(1.0, saved.loadFactor());
        assertEquals(CREATED_AT, saved.createdAt());
        assertEquals(SimulationRunStatus.SUCCESS, saved.status());
        assertNull(saved.errorCode());
        assertTrue(saved.resultJson().contains("\"runId\":\"" + runId + "\""));
        assertTrue(saved.resultJson().contains("\"loadFactor\":1.0"));

        status = 422;
        response = errorBody("NOT_CONVERGED");
        assertError(run("{\"caseId\":\"" + CASE + "\",\"loadFactor\":1.5}"),
                422, "NOT_CONVERGED", "仿真未收敛");
        SimulationHistoryRecord failed = historyDao.all().stream()
                .filter(record -> record.status() == SimulationRunStatus.NOT_CONVERGED).findFirst().orElseThrow();
        assertEquals(SimulationRunStatus.NOT_CONVERGED, failed.status());
        assertEquals("NOT_CONVERGED", failed.errorCode());
        assertEquals(1.5, failed.loadFactor());
        assertNull(failed.resultJson());
        assertEquals(2, historyDao.all().size());
    }

    @Test
    void requestTimeoutMapsTo504AndInterruptedRequestRestoresTheInterruptFlag() {
        delayMs = 500;
        var timedOut = controllerFor(1000, 100).handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
        assertError(timedOut, 504, "SIMULATION_TIMEOUT", "请求超时");
        assertEquals(SimulationRunStatus.SIMULATION_TIMEOUT, historyDao.all().get(0).status());

        delayMs = 0;
        Thread.currentThread().interrupt();
        var interrupted = controller.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
        assertError(interrupted, 503, "SIMULATION_UNAVAILABLE", "仿真服务不可用");
        assertTrue(Thread.currentThread().isInterrupted());
        Thread.interrupted();
        assertEquals(2, historyDao.all().size());
    }

    @Test
    void delayedResponseBodyStillHonorsTheTotalRequestTimeout() {
        bodyDelayMs = 500;
        long started = System.nanoTime();
        var actual = controllerFor(1000, 100).handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
        long elapsedMs = java.time.Duration.ofNanos(System.nanoTime() - started).toMillis();
        assertTrue(elapsedMs < 450, "controller waited for the delayed body: " + elapsedMs + " ms");
        System.out.println("PASS total response timeout returned in " + elapsedMs + " ms");
        assertError(actual, 504, "SIMULATION_TIMEOUT", "请求超时");
        assertEquals(SimulationRunStatus.SIMULATION_TIMEOUT, historyDao.all().get(0).status());
    }

    @Test
    void historyStorageFailureIsReturnedToTheCallerInsteadOfFakingSuccessOrRetryingTheRun() {
        SimulationHistoryDao unavailable = new SimulationHistoryDao() {
            @Override
            public void save(SimulationHistoryRecord record) {
                throw new IllegalStateException("history database unavailable");
            }

            @Override
            public SimulationHistoryRecord findOwned(UUID tenantId, UUID userId, UUID runId) {
                return null;
            }

            @Override
            public PageData<SimulationHistoryRecord> findOwnedPage(UUID tenantId, UUID userId, int page, int pageSize) {
                throw new UnsupportedOperationException();
            }
        };
        var failingController = new SimulationController(mapper, new SimulationHistoryService(unavailable),
                URI.create("http://127.0.0.1:" + downstream.getAddress().getPort() + "/run"),
                1000, 2000, CLOCK);

        var error = assertThrows(SimulationHistoryPersistenceException.class,
                () -> failingController.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER));
        assertEquals(SimulationHistoryPersistenceException.SAFE_MESSAGE, error.getMessage());
        assertFalse(error.getMessage().contains("database"));
        assertEquals(1, calls, "a persistence failure must not dispatch the calculation again");
    }

    @Test
    void downstreamFailureLogCategoriesStaySeparateWithoutChangingPublicMapping() throws Exception {
        assertEquals("CONNECT_TIMEOUT", SimulationController.failureType(new HttpConnectTimeoutException("connect")));
        assertEquals("REQUEST_TIMEOUT", SimulationController.failureType(new HttpTimeoutException("request")));
        assertEquals("CONNECTION_REFUSED", SimulationController.failureType(
                new SimulationClient.UnavailableException(new ConnectException("Connection refused"))));
        var asynchronousRefusal = new ConnectException();
        asynchronousRefusal.initCause(new java.nio.channels.ClosedChannelException());
        assertEquals("CONNECTION_REFUSED", SimulationController.failureType(
                new SimulationClient.UnavailableException(asynchronousRefusal)));
        assertEquals("CONNECTION_FAILED", SimulationController.failureType(
                new SimulationClient.UnavailableException(new ConnectException("network is unreachable"))));
        assertEquals("CONNECT_TIMEOUT", SimulationController.failureType(
                new SimulationClient.UnavailableException(new ConnectException("Connection timed out"))));
        assertEquals("DNS_RESOLUTION_FAILED", SimulationController.failureType(
                new SimulationClient.UnavailableException(new UnknownHostException("simulation"))));
        assertEquals("DNS_RESOLUTION_FAILED", SimulationController.failureType(
                new SimulationClient.UnavailableException(new UnresolvedAddressException())));
        assertEquals("NO_ROUTE_TO_HOST", SimulationController.failureType(
                new SimulationClient.UnavailableException(new NoRouteToHostException("No route to host"))));
        assertEquals("IO_FAILURE", SimulationController.failureType(
                new SimulationClient.UnavailableException(new java.io.IOException("connection reset"))));
    }
}

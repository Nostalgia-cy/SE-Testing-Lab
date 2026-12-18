package com.sconnect.server.controller;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sconnect.server.common.data.id.TenantId;
import com.sconnect.server.common.data.id.UserId;
import com.sconnect.server.common.data.simulation.SimulationHistoryRecord;
import com.sconnect.server.common.data.simulation.SimulationRunStatus;
import com.sconnect.server.service.security.model.SecurityUser;
import com.sconnect.server.service.simulation.SimulationClient;
import com.sconnect.server.service.simulation.SimulationHistoryService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.io.IOException;
import java.net.ConnectException;
import java.net.URI;
import java.net.UnknownHostException;
import java.net.http.HttpConnectTimeoutException;
import java.net.http.HttpTimeoutException;
import java.nio.channels.UnresolvedAddressException;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

@RestController
@RequestMapping("/api/simulation")
public class SimulationController {
    private static final Logger log = LoggerFactory.getLogger(SimulationController.class);
    private static final String CASE_ID = "two-bus-20kv-v1";
    private static final int MAX_REQUEST_BYTES = 4096;
    private static final double DEFAULT_LOAD_FACTOR = 1.0;
    private static final double MIN_LOAD_FACTOR = 0.5;
    private static final double MAX_LOAD_FACTOR = 1.5;
    private static final Set<String> BUS_IDS = Set.of("BUS-SLACK", "BUS-LOAD");
    private static final Set<String> LINE_IDS = Set.of("LINE-1");
    private static final Set<String> DOWNSTREAM_CODES = Set.of(
            "INVALID_INPUT", "UNKNOWN_CASE", "PAYLOAD_TOO_LARGE", "UNSUPPORTED_MEDIA_TYPE",
            "NOT_CONVERGED", "INTERNAL_ERROR");

    private static final ErrorSpec INVALID_INPUT = new ErrorSpec(400, "INVALID_INPUT", "输入参数错误");
    private static final ErrorSpec UNKNOWN_CASE = new ErrorSpec(404, "UNKNOWN_CASE", "算例不存在");
    private static final ErrorSpec PAYLOAD_TOO_LARGE = new ErrorSpec(413, "PAYLOAD_TOO_LARGE", "请求体过大");
    private static final ErrorSpec UNSUPPORTED_MEDIA_TYPE =
            new ErrorSpec(415, "UNSUPPORTED_MEDIA_TYPE", "请求格式错误");
    private static final ErrorSpec NOT_CONVERGED = new ErrorSpec(422, "NOT_CONVERGED", "仿真未收敛");
    private static final ErrorSpec SIMULATION_BAD_RESPONSE =
            new ErrorSpec(502, "SIMULATION_BAD_RESPONSE", "仿真计算失败");
    private static final ErrorSpec SIMULATION_UNAVAILABLE =
            new ErrorSpec(503, "SIMULATION_UNAVAILABLE", "仿真服务不可用");
    private static final ErrorSpec SIMULATION_TIMEOUT =
            new ErrorSpec(504, "SIMULATION_TIMEOUT", "请求超时");

    public record RunResponse(UUID runId, String caseId, double loadFactor, boolean converged,
                              List<BusResult> buses, List<LineResult> lines) {
    }

    public record BusResult(String id, double voltagePu) {
    }

    public record LineResult(String id, double loadingPercent) {
    }

    public record ErrorResponse(ErrorDetail error) {
    }

    public record ErrorDetail(String code, String message) {
    }

    private record ErrorSpec(int status, String code, String message) {
    }

    private sealed interface Outcome permits SuccessOutcome, FailureOutcome {
    }

    private record SuccessOutcome(ResponseEntity<?> response, String resultJson) implements Outcome {
    }

    private record FailureOutcome(ResponseEntity<?> response, SimulationRunStatus status) implements Outcome {
    }

    private final SimulationClient client;
    private final ObjectMapper mapper;
    private final SimulationHistoryService historyService;
    private final Clock clock;

    @Autowired
    public SimulationController(ObjectMapper mapper, SimulationHistoryService historyService,
            @Value("${simulation.endpoint:http://simulation:8080/simulate}") URI endpoint,
            @Value("${simulation.connect-timeout-ms:2000}") int connectMs,
            @Value("${simulation.request-timeout-ms:5000}") int requestMs) {
        this(mapper, historyService, endpoint, connectMs, requestMs, Clock.systemUTC());
    }

    SimulationController(ObjectMapper mapper, SimulationHistoryService historyService,
            URI endpoint, int connectMs, int requestMs, Clock clock) {
        this.mapper = mapper;
        this.historyService = historyService;
        this.client = new SimulationClient(endpoint, Duration.ofMillis(connectMs), Duration.ofMillis(requestMs));
        this.clock = clock;
    }

    @PostMapping("/run")
    @PreAuthorize("hasAuthority('SIMULATION_ENGINEER') and principal.id != null and principal.tenantId != null and !principal.tenantId.isNullUid()")
    public ResponseEntity<?> run(
            @RequestHeader(value = HttpHeaders.CONTENT_TYPE, required = false) String contentType,
            @RequestBody(required = false) byte[] input,
            @AuthenticationPrincipal SecurityUser user) {
        if (!isJson(contentType)) {
            return error(UNSUPPORTED_MEDIA_TYPE);
        }
        return handle(input, user.getTenantId(), user.getId());
    }

    ResponseEntity<?> handle(byte[] input, TenantId tenantId, UserId userId) {
        if (input == null || input.length == 0) {
            return error(INVALID_INPUT);
        }
        if (input.length > MAX_REQUEST_BYTES) {
            return error(PAYLOAD_TOO_LARGE);
        }

        JsonNode request = parseStrictJson(input);
        if (request == null || !request.isObject()
                || !((request.size() == 1 && request.has("caseId"))
                || (request.size() == 2 && request.has("caseId") && request.has("loadFactor")))) {
            return error(INVALID_INPUT);
        }
        JsonNode caseNode = request.get("caseId");
        if (!caseNode.isTextual() || caseNode.textValue().isBlank()) {
            return error(INVALID_INPUT);
        }
        if (!CASE_ID.equals(caseNode.textValue())) {
            return error(UNKNOWN_CASE);
        }

        double loadFactor = DEFAULT_LOAD_FACTOR;
        if (request.has("loadFactor")) {
            Double parsed = finiteNumber(request.get("loadFactor"));
            if (parsed == null || parsed < MIN_LOAD_FACTOR || parsed > MAX_LOAD_FACTOR) {
                return error(INVALID_INPUT);
            }
            loadFactor = parsed;
        }

        ObjectNode internalRequest = mapper.createObjectNode().put("caseId", CASE_ID);
        if (request.has("loadFactor")) {
            internalRequest.put("loadFactor", loadFactor);
        }

        UUID runId = UUID.randomUUID();
        long createdAt = clock.millis();
        logAccepted(runId);
        long startedNanos = System.nanoTime();
        Outcome outcome;
        try {
            SimulationClient.Response response = client.run(internalRequest.toString());
            outcome = mapResponse(response, runId, loadFactor);
        } catch (HttpTimeoutException e) {
            logDownstreamFailure(runId, failureType(e), startedNanos);
            outcome = failure(SIMULATION_TIMEOUT);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            logDownstreamFailure(runId, "INTERRUPTED", startedNanos);
            outcome = failure(SIMULATION_UNAVAILABLE);
        } catch (IOException e) {
            String type = failureType(e);
            logDownstreamFailure(runId, type, startedNanos);
            outcome = failure("CONNECT_TIMEOUT".equals(type) ? SIMULATION_TIMEOUT : SIMULATION_UNAVAILABLE);
        } catch (RuntimeException e) {
            logDownstreamFailure(runId, "RESPONSE_PROCESSING_ERROR", startedNanos);
            outcome = failure(SIMULATION_BAD_RESPONSE);
        }
        return finish(outcome, runId, createdAt, loadFactor, tenantId, userId);
    }

    private Outcome mapResponse(SimulationClient.Response response, UUID runId, double loadFactor) {
        int status = response.statusCode();
        if (status == 200) {
            return success(response.body(), runId, loadFactor);
        }
        if (status == 503) {
            return failure(SIMULATION_UNAVAILABLE);
        }
        if (status == 500) {
            return failure(SIMULATION_BAD_RESPONSE);
        }

        String code = controlledDownstreamCode(response.body());
        if (status == 400 && "INVALID_INPUT".equals(code)) {
            return failure(INVALID_INPUT);
        }
        if (status == 404 && "UNKNOWN_CASE".equals(code)) {
            return failure(UNKNOWN_CASE);
        }
        if (status == 413 && "PAYLOAD_TOO_LARGE".equals(code)) {
            return failure(PAYLOAD_TOO_LARGE);
        }
        if (status == 415 && "UNSUPPORTED_MEDIA_TYPE".equals(code)) {
            return failure(UNSUPPORTED_MEDIA_TYPE);
        }
        if (status == 422 && "NOT_CONVERGED".equals(code)) {
            return failure(NOT_CONVERGED);
        }
        return failure(SIMULATION_BAD_RESPONSE);
    }

    private Outcome success(String body, UUID runId, double loadFactor) {
        JsonNode result = parseStrictJson(body.getBytes(StandardCharsets.UTF_8));
        if (!hasExactFields(result, "caseId", "converged", "buses", "lines")
                || !CASE_ID.equals(result.path("caseId").textValue())
                || !result.path("converged").isBoolean()
                || !result.path("converged").booleanValue()) {
            return failure(SIMULATION_BAD_RESPONSE);
        }
        List<BusResult> buses = buses(result.get("buses"));
        List<LineResult> lines = lines(result.get("lines"));
        if (buses == null || lines == null) {
            return failure(SIMULATION_BAD_RESPONSE);
        }
        RunResponse response = new RunResponse(runId, CASE_ID, loadFactor, true, buses, lines);
        return new SuccessOutcome(ResponseEntity.ok(response), mapper.valueToTree(response).toString());
    }

    private FailureOutcome failure(ErrorSpec error) {
        return new FailureOutcome(error(error), SimulationRunStatus.valueOf(error.code()));
    }

    private ResponseEntity<?> finish(Outcome outcome, UUID runId, long createdAt, double loadFactor,
                                     TenantId tenantId, UserId userId) {
        if (outcome instanceof SuccessOutcome success) {
            historyService.save(new SimulationHistoryRecord(runId, tenantId.getId(), userId.getId(), CASE_ID,
                    loadFactor, createdAt, SimulationRunStatus.SUCCESS, success.resultJson(), null));
            logCompleted(runId, success.response());
            return success.response();
        }
        FailureOutcome failure = (FailureOutcome) outcome;
        historyService.save(new SimulationHistoryRecord(runId, tenantId.getId(), userId.getId(), CASE_ID,
                loadFactor, createdAt, failure.status(), null, failure.status().name()));
        logCompleted(runId, failure.response());
        return failure.response();
    }

    private List<BusResult> buses(JsonNode records) {
        if (!records.isArray() || records.size() != BUS_IDS.size()) {
            return null;
        }
        List<BusResult> buses = new ArrayList<>(records.size());
        Set<String> ids = new HashSet<>();
        for (JsonNode record : records) {
            if (!hasExactFields(record, "id", "voltagePu") || !record.get("id").isTextual()) {
                return null;
            }
            String id = record.get("id").textValue();
            Double value = finiteNumber(record.get("voltagePu"));
            if (!BUS_IDS.contains(id) || !ids.add(id) || value == null) {
                return null;
            }
            buses.add(new BusResult(id, value));
        }
        return ids.equals(BUS_IDS) ? buses : null;
    }

    private List<LineResult> lines(JsonNode records) {
        if (!records.isArray() || records.size() != LINE_IDS.size()) {
            return null;
        }
        List<LineResult> lines = new ArrayList<>(records.size());
        Set<String> ids = new HashSet<>();
        for (JsonNode record : records) {
            if (!hasExactFields(record, "id", "loadingPercent") || !record.get("id").isTextual()) {
                return null;
            }
            String id = record.get("id").textValue();
            Double value = finiteNumber(record.get("loadingPercent"));
            if (!LINE_IDS.contains(id) || !ids.add(id) || value == null) {
                return null;
            }
            lines.add(new LineResult(id, value));
        }
        return ids.equals(LINE_IDS) ? lines : null;
    }

    private boolean hasExactFields(JsonNode node, String... expected) {
        if (node == null || !node.isObject() || node.size() != expected.length) {
            return false;
        }
        for (String field : expected) {
            if (!node.has(field)) {
                return false;
            }
        }
        return true;
    }

    private boolean isJson(String contentType) {
        if (contentType == null || contentType.isBlank()) {
            return false;
        }
        try {
            return MediaType.parseMediaType(contentType).equalsTypeAndSubtype(MediaType.APPLICATION_JSON);
        } catch (IllegalArgumentException e) {
            return false;
        }
    }

    private Double finiteNumber(JsonNode node) {
        if (node == null || !node.isNumber()) {
            return null;
        }
        double value = node.doubleValue();
        return Double.isFinite(value) ? value : null;
    }

    private String controlledDownstreamCode(String body) {
        if (body.length() > MAX_REQUEST_BYTES) {
            return null;
        }
        JsonNode root = parseStrictJson(body.getBytes(StandardCharsets.UTF_8));
        JsonNode code = root == null ? null : root.path("error").path("code");
        if (code == null || !code.isTextual() || !DOWNSTREAM_CODES.contains(code.textValue())) {
            return null;
        }
        return code.textValue();
    }

    private JsonNode parseStrictJson(byte[] input) {
        try (JsonParser parser = mapper.getFactory().createParser(input)) {
            parser.enable(JsonParser.Feature.STRICT_DUPLICATE_DETECTION);
            JsonNode node = mapper.readTree(parser);
            return node != null && parser.nextToken() == null ? node : null;
        } catch (IOException | RuntimeException e) {
            return null;
        }
    }

    private ResponseEntity<ErrorResponse> error(ErrorSpec error) {
        return ResponseEntity.status(error.status()).body(
                new ErrorResponse(new ErrorDetail(error.code(), error.message())));
    }

    private void logAccepted(UUID runId) {
        log.info("Simulation run accepted: runId={}", runId);
    }

    private void logCompleted(UUID runId, ResponseEntity<?> response) {
        String code = response.getBody() instanceof ErrorResponse error ? error.error().code() : "OK";
        log.info("Simulation run completed: runId={}, status={}, code={}",
                runId, response.getStatusCode().value(), code);
    }

    private void logDownstreamFailure(UUID runId, String failureType, long startedNanos) {
        log.warn("Simulation run downstream failure: runId={}, failureType={}, elapsedMs={}", runId, failureType,
                Duration.ofNanos(System.nanoTime() - startedNanos).toMillis());
    }

    static String failureType(Throwable failure) {
        if (failure instanceof HttpConnectTimeoutException) {
            return "CONNECT_TIMEOUT";
        }
        if (failure instanceof HttpTimeoutException) {
            return "REQUEST_TIMEOUT";
        }
        for (Throwable current = failure; current != null; current = current.getCause()) {
            if (current instanceof UnknownHostException || current instanceof UnresolvedAddressException) {
                return "DNS_RESOLUTION_FAILED";
            }
            if (current instanceof java.net.NoRouteToHostException) {
                return "NO_ROUTE_TO_HOST";
            }
            if (current instanceof ConnectException) {
                String message = current.getMessage();
                // The JDK asynchronous client reports a closed loopback port as ConnectException(null) with a
                // ClosedChannelException cause. Preserve that as refused for diagnostics; explicit other connect
                // errors such as "network is unreachable" remain CONNECTION_FAILED.
                if (message != null) {
                    String normalized = message.toLowerCase(java.util.Locale.ROOT);
                    if (normalized.contains("timed out") || normalized.contains("timeout")) {
                        return "CONNECT_TIMEOUT";
                    }
                    if (!normalized.contains("refused")) {
                        return "CONNECTION_FAILED";
                    }
                }
                return "CONNECTION_REFUSED";
            }
            if (current.getCause() == current) {
                break;
            }
        }
        return "IO_FAILURE";
    }
}

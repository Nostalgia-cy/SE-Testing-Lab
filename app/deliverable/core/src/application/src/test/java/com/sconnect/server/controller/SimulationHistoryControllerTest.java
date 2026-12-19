package com.sconnect.server.controller;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.sconnect.server.common.data.id.TenantId;
import com.sconnect.server.common.data.id.UserId;
import com.sconnect.server.common.data.security.Authority;
import com.sconnect.server.common.data.simulation.SimulationHistoryRecord;
import com.sconnect.server.common.data.simulation.SimulationRunStatus;
import com.sconnect.server.service.security.model.SecurityUser;
import com.sconnect.server.service.simulation.InMemorySimulationHistoryDao;
import com.sconnect.server.service.simulation.SimulationHistoryService;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.aop.framework.ProxyFactory;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.authentication.TestingAuthenticationToken;
import org.springframework.security.authorization.method.AuthorizationManagerBeforeMethodInterceptor;
import org.springframework.security.core.context.SecurityContextHolder;

import java.time.Instant;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class SimulationHistoryControllerTest {
    private static final UUID TENANT_ID = UUID.fromString("11111111-1111-1111-1111-111111111111");
    private static final UUID USER_ID = UUID.fromString("22222222-2222-2222-2222-222222222222");
    private static final UUID OTHER_USER_ID = UUID.fromString("33333333-3333-3333-3333-333333333333");
    private static final UUID OTHER_TENANT_ID = UUID.fromString("44444444-4444-4444-4444-444444444444");
    private static final TenantId TENANT = TenantId.fromUUID(TENANT_ID);
    private static final String CASE = "two-bus-20kv-v1";

    private final ObjectMapper mapper = new ObjectMapper();
    private final InMemorySimulationHistoryDao dao = new InMemorySimulationHistoryDao();
    private SimulationHistoryController controller;
    private SecurityUser engineer;

    @BeforeEach
    void setUp() {
        controller = new SimulationHistoryController(new SimulationHistoryService(dao), mapper);
        engineer = user(TENANT);
    }

    @AfterEach
    void tearDown() {
        SecurityContextHolder.clearContext();
    }

    private SecurityUser user(TenantId tenantId) {
        var user = new SecurityUser(new UserId(USER_ID));
        user.setTenantId(tenantId);
        user.setAuthority(Authority.SIMULATION_ENGINEER);
        user.setEmail("engineer@example.invalid");
        return user;
    }

    private SimulationHistoryRecord success(UUID runId, UUID tenantId, UUID userId, long createdAt, double factor) {
        String result = "{\"runId\":\"" + runId + "\",\"caseId\":\"" + CASE + "\",\"loadFactor\":" + factor
                + ",\"converged\":true,\"buses\":[{\"id\":\"BUS-SLACK\",\"voltagePu\":1.0},"
                + "{\"id\":\"BUS-LOAD\",\"voltagePu\":0.99}],\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.0}]}";
        return new SimulationHistoryRecord(runId, tenantId, userId, CASE, factor, createdAt,
                SimulationRunStatus.SUCCESS, result, null);
    }

    @Test
    void listIsStableDescendingAndPagedFromZero() {
        UUID r1 = UUID.fromString("00000000-0000-0000-0000-000000000001");
        UUID r2 = UUID.fromString("00000000-0000-0000-0000-000000000002");
        UUID r3 = UUID.fromString("00000000-0000-0000-0000-000000000003");
        UUID r4 = UUID.fromString("00000000-0000-0000-0000-000000000004");
        dao.save(success(r1, TENANT_ID, USER_ID, 1000, 1.0));
        dao.save(success(r2, TENANT_ID, USER_ID, 2000, 0.5));
        dao.save(success(r3, TENANT_ID, USER_ID, 2000, 1.0));
        dao.save(success(r4, TENANT_ID, USER_ID, 2000, 1.5));

        JsonNode first = mapper.valueToTree(controller.list(0, 2, engineer).getBody());
        assertEquals(4, first.get("totalElements").asLong());
        assertEquals(2, first.get("totalPages").asInt());
        assertTrue(first.get("hasNext").booleanValue());
        assertEquals(r4.toString(), first.at("/data/0/runId").asText());
        assertEquals(r3.toString(), first.at("/data/1/runId").asText());
        assertEquals("1970-01-01T00:00:02Z", first.at("/data/0/createdAt").asText());
        assertEquals(1.5, first.at("/data/0/loadFactor").asDouble());
        assertEquals("SUCCESS", first.at("/data/0/status").asText());
        assertFalse(first.at("/data/0").has("result"));
        assertFalse(first.at("/data/0").has("errorCode"));

        JsonNode second = mapper.valueToTree(controller.list(1, 2, engineer).getBody());
        assertFalse(second.get("hasNext").booleanValue());
        assertEquals(r2.toString(), second.at("/data/0/runId").asText());
        assertEquals(r1.toString(), second.at("/data/1/runId").asText());

        JsonNode beyond = mapper.valueToTree(controller.list(2, 2, engineer).getBody());
        assertEquals(0, beyond.get("data").size());
        assertEquals(4, beyond.get("totalElements").asLong());
        assertEquals(2, beyond.get("totalPages").asInt());
        assertFalse(beyond.get("hasNext").booleanValue());
    }

    @Test
    void detailAndListAreScopedToAuthenticatedTenantAndUser() {
        UUID own = UUID.randomUUID();
        UUID sameTenantOtherUser = UUID.randomUUID();
        UUID otherTenantSameUser = UUID.randomUUID();
        UUID failed = UUID.randomUUID();
        long time = Instant.parse("2026-12-17T03:04:05Z").toEpochMilli();
        dao.save(success(own, TENANT_ID, USER_ID, time, 0.5));
        dao.save(success(sameTenantOtherUser, TENANT_ID, OTHER_USER_ID, time, 1.0));
        dao.save(success(otherTenantSameUser, OTHER_TENANT_ID, USER_ID, time, 1.5));
        dao.save(new SimulationHistoryRecord(failed, TENANT_ID, USER_ID, CASE, 1.0, time + 1,
                SimulationRunStatus.NOT_CONVERGED, null, "NOT_CONVERGED"));

        var detail = controller.detail(own.toString(), engineer);
        assertEquals(200, detail.getStatusCode().value());
        JsonNode body = mapper.valueToTree(detail.getBody());
        assertEquals(own.toString(), body.get("runId").asText());
        assertEquals("2026-12-17T03:04:05Z", body.get("createdAt").asText());
        assertEquals(0.5, body.get("loadFactor").asDouble());
        assertEquals("BUS-LOAD", body.at("/result/buses/1/id").asText());
        assertFalse(body.has("errorCode"));

        var upperCaseDetail = controller.detail(own.toString().toUpperCase(), engineer);
        assertEquals(200, upperCaseDetail.getStatusCode().value());
        assertEquals(own.toString(), mapper.valueToTree(upperCaseDetail.getBody()).get("runId").asText());

        var failedDetail = controller.detail(failed.toString(), engineer);
        JsonNode failedBody = mapper.valueToTree(failedDetail.getBody());
        assertEquals("NOT_CONVERGED", failedBody.get("status").asText());
        assertEquals("NOT_CONVERGED", failedBody.get("errorCode").asText());
        assertFalse(failedBody.has("result"));

        var list = mapper.valueToTree(controller.list(0, 20, engineer).getBody());
        assertEquals(2, list.get("totalElements").asLong());
        assertEquals(failed.toString(), list.at("/data/0/runId").asText());
        assertEquals(own.toString(), list.at("/data/1/runId").asText());

        for (UUID invisible : new UUID[]{sameTenantOtherUser, otherTenantSameUser, UUID.randomUUID()}) {
            var response = controller.detail(invisible.toString(), engineer);
            assertEquals(404, response.getStatusCode().value());
            assertEquals("HISTORY_NOT_FOUND", mapper.valueToTree(response.getBody()).at("/error/code").asText());
        }
    }

    @Test
    void invalidPaginationAndRunIdAreRejectedSafely() {
        for (int[] parameters : new int[][]{{-1, 20}, {0, 0}, {0, 101}, {-1, 101}}) {
            var response = controller.list(parameters[0], parameters[1], engineer);
            assertEquals(400, response.getStatusCode().value());
            assertEquals("INVALID_INPUT", mapper.valueToTree(response.getBody()).at("/error/code").asText());
        }
        var invalidId = controller.detail("not-a-uuid", engineer);
        assertEquals(400, invalidId.getStatusCode().value());
        assertEquals("INVALID_INPUT", mapper.valueToTree(invalidId.getBody()).at("/error/code").asText());
        var nonCanonicalId = controller.detail("1-1-1-1-1", engineer);
        assertEquals(400, nonCanonicalId.getStatusCode().value());
        assertEquals("INVALID_INPUT", mapper.valueToTree(nonCanonicalId.getBody()).at("/error/code").asText());
    }

    @Test
    void methodSecurityAllowsOnlyEngineerRole() {
        var factory = new ProxyFactory(controller);
        factory.setProxyTargetClass(true);
        factory.addAdvisor(AuthorizationManagerBeforeMethodInterceptor.preAuthorize());
        var secured = (SimulationHistoryController) factory.getProxy();
        for (String role : new String[]{"CUSTOMER_USER", "SYS_ADMIN", "TENANT_ADMIN"}) {
            SecurityContextHolder.getContext().setAuthentication(new TestingAuthenticationToken(engineer, null, role));
            assertThrows(AccessDeniedException.class, () -> secured.list(0, 20, engineer));
            assertThrows(AccessDeniedException.class, () -> secured.detail(UUID.randomUUID().toString(), engineer));
        }
        SecurityContextHolder.getContext().setAuthentication(
                new TestingAuthenticationToken(engineer, null, "SIMULATION_ENGINEER"));
        assertEquals(200, secured.list(0, 20, engineer).getStatusCode().value());
    }
}

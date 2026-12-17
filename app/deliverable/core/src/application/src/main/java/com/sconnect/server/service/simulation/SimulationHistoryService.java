package com.sconnect.server.service.simulation;

import com.sconnect.server.common.data.id.TenantId;
import com.sconnect.server.common.data.id.UserId;
import com.sconnect.server.common.data.page.PageData;
import com.sconnect.server.common.data.simulation.SimulationHistoryRecord;
import com.sconnect.server.common.data.simulation.SimulationRunStatus;
import com.sconnect.server.dao.simulation.SimulationHistoryDao;
import org.springframework.stereotype.Service;

import java.nio.charset.StandardCharsets;
import java.util.Objects;
import java.util.UUID;

@Service
public class SimulationHistoryService {
    public static final int MAX_PAGE_SIZE = 100;
    public static final int MAX_RESULT_BYTES = 8192;

    private final SimulationHistoryDao historyDao;

    public SimulationHistoryService(SimulationHistoryDao historyDao) {
        this.historyDao = historyDao;
    }

    public void save(SimulationHistoryRecord record) {
        Objects.requireNonNull(record, "record");
        Objects.requireNonNull(record.runId(), "runId");
        Objects.requireNonNull(record.tenantId(), "tenantId");
        Objects.requireNonNull(record.userId(), "userId");
        Objects.requireNonNull(record.caseId(), "caseId");
        Objects.requireNonNull(record.status(), "status");
        if (!Double.isFinite(record.loadFactor()) || record.loadFactor() < 0.5 || record.loadFactor() > 1.5) {
            throw new IllegalArgumentException("Invalid persisted load factor");
        }
        if (record.status() == SimulationRunStatus.SUCCESS) {
            if (record.resultJson() == null || record.errorCode() != null
                    || record.resultJson().getBytes(StandardCharsets.UTF_8).length > MAX_RESULT_BYTES) {
                throw new IllegalArgumentException("Invalid success history");
            }
        } else if (record.resultJson() != null || !record.status().name().equals(record.errorCode())) {
            throw new IllegalArgumentException("Invalid failure history");
        }
        try {
            historyDao.save(record);
        } catch (RuntimeException e) {
            // Do not let constraint names or raw database messages reach the platform's generic error mapping.
            throw new SimulationHistoryPersistenceException(e);
        }
    }

    public SimulationHistoryRecord findOwned(TenantId tenantId, UserId userId, UUID runId) {
        validateIdentity(tenantId, userId);
        Objects.requireNonNull(runId, "runId");
        return historyDao.findOwned(tenantId.getId(), userId.getId(), runId);
    }

    public PageData<SimulationHistoryRecord> findOwnedPage(TenantId tenantId, UserId userId, int page, int pageSize) {
        validateIdentity(tenantId, userId);
        if (page < 0 || pageSize < 1 || pageSize > MAX_PAGE_SIZE) {
            throw new IllegalArgumentException("Invalid history page");
        }
        return historyDao.findOwnedPage(tenantId.getId(), userId.getId(), page, pageSize);
    }

    private void validateIdentity(TenantId tenantId, UserId userId) {
        Objects.requireNonNull(tenantId, "tenantId");
        Objects.requireNonNull(userId, "userId");
        if (tenantId.isNullUid() || userId.isNullUid()) {
            throw new IllegalArgumentException("Invalid history identity");
        }
    }
}

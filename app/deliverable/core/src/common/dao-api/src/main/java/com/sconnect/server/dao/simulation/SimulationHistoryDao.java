package com.sconnect.server.dao.simulation;

import com.sconnect.server.common.data.page.PageData;
import com.sconnect.server.common.data.simulation.SimulationHistoryRecord;

import java.util.UUID;

public interface SimulationHistoryDao {

    void save(SimulationHistoryRecord record);

    SimulationHistoryRecord findOwned(UUID tenantId, UUID userId, UUID runId);

    PageData<SimulationHistoryRecord> findOwnedPage(UUID tenantId, UUID userId, int page, int pageSize);

}

package com.sconnect.server.service.simulation;

import com.sconnect.server.common.data.page.PageData;
import com.sconnect.server.common.data.simulation.SimulationHistoryRecord;
import com.sconnect.server.dao.simulation.SimulationHistoryDao;

import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public class InMemorySimulationHistoryDao implements SimulationHistoryDao {
    private static final Comparator<SimulationHistoryRecord> ORDER =
            Comparator.comparingLong(SimulationHistoryRecord::createdAt).reversed()
                    .thenComparing(record -> record.runId().toString(), Comparator.reverseOrder());

    private final ConcurrentHashMap<UUID, SimulationHistoryRecord> records = new ConcurrentHashMap<>();

    @Override
    public void save(SimulationHistoryRecord record) {
        if (records.putIfAbsent(record.runId(), record) != null) {
            throw new IllegalStateException("Duplicate runId");
        }
    }

    @Override
    public SimulationHistoryRecord findOwned(UUID tenantId, UUID userId, UUID runId) {
        SimulationHistoryRecord record = records.get(runId);
        return record != null && record.tenantId().equals(tenantId) && record.userId().equals(userId) ? record : null;
    }

    @Override
    public PageData<SimulationHistoryRecord> findOwnedPage(UUID tenantId, UUID userId, int page, int pageSize) {
        List<SimulationHistoryRecord> owned = records.values().stream()
                .filter(record -> record.tenantId().equals(tenantId) && record.userId().equals(userId))
                .sorted(ORDER).toList();
        long total = owned.size();
        int totalPages = total == 0 ? 0 : Math.toIntExact((total + pageSize - 1) / pageSize);
        long from = Math.multiplyExact((long) page, pageSize);
        if (from >= total) {
            return new PageData<>(List.of(), totalPages, total, false);
        }
        int start = Math.toIntExact(from);
        int end = Math.min(start + pageSize, owned.size());
        return new PageData<>(owned.subList(start, end), totalPages, total, (long) page + 1 < totalPages);
    }

    public List<SimulationHistoryRecord> all() {
        return records.values().stream().sorted(ORDER).toList();
    }

    public void clear() {
        records.clear();
    }
}

// SPDX-FileCopyrightText: Copyright ThingsBoard, Inc.
// SPDX-License-Identifier: BUSL-1.1
package com.sconnect.server.service.install.lts;

import com.sconnect.server.queue.util.ScCoreComponent;
import org.springframework.stereotype.Component;

/**
 * Registers the Sprint 2 history schema in the ordinary upgrade path from the Sprint 1 package version.
 * <p>
 * {@link MigrationService} selects bean versions in {@code (databaseVersion, packageVersion]}. The simulation
 * table therefore has its own {@code 4.4.2.0} slot: changing the already stamped {@code 4.4.1.0} script would not
 * run on an existing Sprint 1 database. Schema creation and both owner-scoped indexes are idempotent so an
 * interrupted upgrade can safely run again before the new version is recorded.
 */
@Component
@ScCoreComponent
public class V4_4_2_0Migration implements Migration {

    @Override
    public String getVersion() {
        return "4.4.2.0";
    }
}

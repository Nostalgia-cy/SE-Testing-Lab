#!/usr/bin/env bash
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
cd "$root"
evidence=records/sprint-2/B2/20261217-sprint2
core=app/deliverable/core/src/application/src
scratch=$(mktemp -d)
mkdir -p "$scratch/src/main/java" "$scratch/src/test/java"
cp "$evidence/red/focused-pom.xml" "$scratch/pom.xml"
cp "$core/main/java/com/sconnect/server/controller/SimulationController.java" \
   "$core/main/java/com/sconnect/server/service/simulation/SimulationClient.java" \
   "$scratch/src/main/java/"
cp "$evidence/red/B2ContractRedTest.java" "$scratch/src/test/java/"
mvn -B -ntp -f "$scratch/pom.xml" -Dtest=B2ContractRedTest test

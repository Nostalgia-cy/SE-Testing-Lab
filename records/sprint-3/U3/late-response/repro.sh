#!/usr/bin/env bash
# U3-70-LATE-RESPONSE 复跑入口：真实 28400 页面 + 真实 Core；仅暂扣 A 详情响应。
# 必填：ACCOUNTS_FILE（私有测试账号 JSON，不入库）、PLAYWRIGHT_PACKAGE（playwright-core 模块目录/包名）。
# 可选：PLAYWRIGHT_EXECUTABLE（已有 Chromium 可执行文件）、U3_CONSOLE_URL、U3_EVIDENCE_DIR。
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
cd "$ROOT"
: "${ACCOUNTS_FILE:?ACCOUNTS_FILE must point to the private accounts JSON (not committed)}"
: "${PLAYWRIGHT_PACKAGE:?PLAYWRIGHT_PACKAGE must point to playwright-core}"
export U3_CONSOLE_URL="${U3_CONSOLE_URL:-http://127.0.0.1:28400}"
export U3_EVIDENCE_DIR="${U3_EVIDENCE_DIR:-$ROOT/records/sprint-3/U3/late-response}"
export ACCOUNTS_FILE PLAYWRIGHT_PACKAGE
if [[ -n "${PLAYWRIGHT_EXECUTABLE:-}" ]]; then export PLAYWRIGHT_EXECUTABLE; fi
exec node app/script/test/ui/simulation-history-late-response.mjs

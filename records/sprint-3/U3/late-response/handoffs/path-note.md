# 路径修订交接（PM）

复核 PR/仓库要求时发现 `.gitignore` 的 `records/**/raw/` 会忽略原始输出；已把 `raw/` 移至 `outputs/`，README、developer.md 与最终交接正文同步更新。此前 `events.jsonl` 中归档的交接正文仍写 `raw/`，属于历史记录，不改写；以本说明、handoffs/ 与 README 的 `outputs/` 为准。测试断言、生产源码与测试结果未变。

# 组长复核 · E3 候选证据

保留 b866936 的报告和原始摘要。以下更正优先用于汇总。

- 按 Git blob 复核，原清单的报告匹配，5 份 JSON 在 LF 转 CRLF 后均匹配。新增 [Git 字节清单](SHA256SUMS.git.txt)，从仓库根目录用下方命令核对，避免工作区换行转换。
- 双节点在 4、8 并发分别为 6.84、5.75 RPS，三节点为 6.68、6.78 RPS。每档约 15 秒，不能确定瓶颈原因。
- 双模型原始响应回放时，旧压测脚本会放行字符串 NaN 等无效测量值。组长以两份原始成功响应为正例，分别替换首个电压、负载率，6 类非法值共 24 个反例。修前 14 个反例误放，修后全部拒绝且正例通过。复跑命令为 python -B -m unittest discover -s tests/performance。原在线统计仍为旧脚本采集，待候选复测。
- dual-model-upgrade.json 可核对 8 项业务检查。515 条旧记录、哨兵归属、迁移日志、空库结构对比、重启后三节点乱序快照仍需补原始输出或独立复验。空库 SQL 对比不覆盖干净部署。HA-01 仍阻塞。
- #57 已合并，#54 跟踪 INT 和原版遗留，#55 跟踪会话摘要。#59 已合并。本次仅归档候选实测及修订，不作最终签收。

```python
import hashlib
import subprocess
from pathlib import Path

root = Path("records/sprint-3/E3/20261222-docker")
for line in (root / "SHA256SUMS.git.txt").read_text().splitlines():
    expected, name = line.split()
    raw = subprocess.check_output(["git", "show", "HEAD:" + (root / name).as_posix()])
    assert hashlib.sha256(raw).hexdigest() == expected, name
    print("PASS", name)
```

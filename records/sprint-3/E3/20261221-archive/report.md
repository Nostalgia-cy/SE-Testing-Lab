# E3 归档复核 · 2026-12-21

同学 5 · [#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [复核请求](https://github.com/k0mondor/SE-Testing-Lab/pull/56#issuecomment-7899889567) · [前次记录](../20261220-integration/report.md)

## 复核结论

- [#58](https://github.com/k0mondor/SE-Testing-Lab/pull/58) 早期 B3 归档在修复提交上 **43/43 匹配**，缺失、额外和重复条目均为 0。当前主分支仍为 43/46。
- [#57](https://github.com/k0mondor/SE-Testing-Lab/pull/57) 收到 T2 浏览器记录与 X 线材料。作者的结果表为 **4 项部分通过、4 项未执行**。三账号 API 8/8 和 Y、INT 独立会话未有对应完成证据。此处只核对已提交材料。
- [#55](https://github.com/k0mondor/SE-Testing-Lab/issues/55) 跟踪的是另一份 S3 会话索引，#58 不涉及该目录，仍待同学 1 提交修复后复验。

## 输入和方法

|输入|精确提交|
|---|---|
|主分支|383de9c000186312d65e7cfc348c9cc9a7a966bb|
|#56 复核前|d9ad432a97c6baf7668837207cfdc656088263ab|
|#57 T2|2da00ec5e85db2cc912efe17260424304b344fdb|
|#58 B3|f10ea9508d28559f27040ddefe4df83dffa14138|

在含表内 Git 对象的完整仓库运行。脚本读取固定提交，不执行组员分支代码。若引用已更新，需确认上述历史可达。

```powershell
git fetch --no-tags https://github.com/k0mondor/SE-Testing-Lab.git main refs/pull/56/head refs/pull/57/head refs/pull/58/head
python -B records/sprint-3/E3/20261221-archive/verify.py
```

[脚本](verify.py) · [输出](results.txt) · [校验清单](SHA256SUMS.txt)。脚本退出 0 表示 B3 断言通过、T2 及合并对照已采集。合并试验的退出码分别列在输出中。首次采集与本轮分目录保存。

## 同学 2 · B3

对照 [原清单](https://github.com/k0mondor/SE-Testing-Lab/blob/383de9c000186312d65e7cfc348c9cc9a7a966bb/records/sprint-3/B3/20261219-sprint3/SHA256SUMS.txt) 与 [修复清单](https://github.com/ruochen30-wq/SE-Testing-Lab/blob/f10ea9508d28559f27040ddefe4df83dffa14138/records/sprint-3/B3/20261219-sprint3/SHA256SUMS.txt)。唯一改动为删除三个未入库的 Python 缓存条目。保留行的内容、顺序及换行均未变。清单路径与目录中除清单自身外的全部已跟踪文件完全一致，逐个对 Git 原始字节重算 SHA-256 通过。此结论限于归档完整性，未重跑业务测试。

## 同学 4 · T2

依据[逐项结果](https://github.com/Xx0xX17/SE-Testing-Lab/blob/2da00ec5e85db2cc912efe17260424304b344fdb/records/sprint-2/T2/results.json)、[修订报告](https://github.com/Xx0xX17/SE-Testing-Lab/blob/2da00ec5e85db2cc912efe17260424304b344fdb/records/sprint-2/T2/report.md)和[浏览器记录](https://github.com/Xx0xX17/SE-Testing-Lab/blob/2da00ec5e85db2cc912efe17260424304b344fdb/records/sprint-2/T2/browser-20261220.md)归档。#57 的 PR 摘要和候选 Sprint 2 总索引仍写 8/8，与详细记录不一致，合并前请作者同步修正。

|项目|本次收到的证据|
|---|---|
|倍率、边界、范围、历史|B 账号的浏览器记录。默认倍率、0.5、1.5、页面拒绝 1.51 和历史详情，均为部分通过|
|类型、分页、同租户及跨租户|逐项结果均为未执行。不把组长对旧脚本的复核算作同学 4 的执行|
|[X 线结果](https://github.com/Xx0xX17/SE-Testing-Lab/blob/2da00ec5e85db2cc912efe17260424304b344fdb/records/sprint-2/T2/dsh/X-20261220/X-report.md)|X-R-01/02 是静态对照，03–06 阻塞，07/08 为工具自检，不能计入系统运行时通过数|
|[DSH 索引](https://github.com/Xx0xX17/SE-Testing-Lab/blob/2da00ec5e85db2cc912efe17260424304b344fdb/records/sprint-2/T2/dsh-index.md)|X 线四角色 Markdown 均存在，大小与索引一致。sourceSha256 与导出的 Markdown 字节摘要不同，原始会话未提供，无法据此核验源文件或判定导出损坏。Y 和 INT 待补|

## 合并及后续

`git merge-tree --write-tree` 对照显示，#57 单独与主分支组合已在 `records/sprint-2/README.md` 冲突，与 #56 组合也在同一路径冲突。请 #57 作者基于最新主分支协调该行，保留 E2 与其他成员条目，按修订报告填写 T2。#56 与 #58 模拟合并无冲突。未修改其他成员的分支。

本次未启动 Docker、调用模型或使用账号。完整前端 #53 尚待合入，冻结候选上的干净部署、保卷升级、复测故障历史及副本切换状态仍独立跟踪。

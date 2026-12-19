# BASE 原版回归

[范围与缺口](scope.md) · [用例](cases.md) · [机器可读用例](cases.json)

首次基线源码锁定到 `6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code`，教师文件保持原样。克隆需处于该提交或确认教师目录树完全相同。以下命令从仓库根执行，每次指定全新的输出目录：

```sh
python3 -B tests/baseline/run_offline.py --source meterials/code --output records/sprint-1/T1-a/<新运行编号>/baseline
python3 -B tests/baseline/run_offline.py --source app --output records/sprint-1/T1-a/<新运行编号>/app
```

入口仅执行23项静态断言，按3个BASE用例ID汇总；重复运行不增加唯一用例数量。第一次原始执行已保存在 `records/sprint-1/T1-a/20261214-local/evidence/`。stdout、stderr、退出码分开保存；异常记为阻塞，发现 unittest skip 记为未执行；同名目录禁止覆盖。运行环境应为专用源码副本，`app` 的结果必须单独标识。

真实API、协议及浏览器执行前按 cases.md 和 fixtures/README.md 准备隔离账号、数据、服务和清理方法。权限凭据不入库。未执行或环境不可用项不得计为通过。

组长复审补充：从 stdout 与 stderr 共同读取 unittest 摘要。执行异常或不完整摘要记阻塞，非零退出优先记失败，零用例或存在跳过记未执行。只有正数用例、完整成功摘要且无跳过才通过。任一套件未通过，入口退出码为 1。

回归命令为 `python -B -m unittest discover -s tests/baseline -v`。其中夹具故意包含跳过和空套件，断言检查三套状态与总退出码。

# tester 最终交接

交付冻结测试 app/script/test/ui/simulation-history-late-response.mjs、observations.json、normal.png、out-of-order.png 与 outputs/。
- 最终同命令 outputs/rerun-5（exit 0）：正常对照 3/3、乱序 3/3 全过；6 轮最终 DOM 均为 B（runId f746c580…，三节点 BUS-A 1/0.3、BUS-B 1.5/0.5），A 旧内容/加载/错误均 0。
- 乱序分类：A 已取消 3、A 返回但被忽略 0、A 覆盖 B 0、时序未验证 0；每轮 A 真实 200 暂扣 + A 加载态→点 B→B 渲染→释放 A；A 点 B 时 net::ERR_ABORTED（CDP canceled=true），释放后无 A 完成事件；A/B 请求各 1 次。
- 首次保留 outputs/first-run.*（exit 1，setup 脚本 bug，非功能失败）；outputs/rerun-1..4 保留脚本修订与一次截图邮箱清理，最终证据对应 rerun-5。
- A=ff0aa82f 双节点 1.5 倍、B=f746c580 为第 1 页既有 SUCCESS 记录，复用 6 次；截图仅历史 Card（无顶栏/通知/邮箱）。
- 无缺陷线索、未走 red；未改生产源码/meterials/未提交；限制：A 结局全为取消，未真实命中“返回但被忽略”分支。

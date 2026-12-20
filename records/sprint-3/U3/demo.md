# U3 彩排与汇报材料

## 演示顺序

1. 组长确认候选提交、Core 和求解器版本以及可用的工程师账号。同学 5 检查同一候选的数据库和容器就绪状态。
2. 登录工程师，打开「固定电网仿真」，运行双节点 1.0 和 1.5。指认倍率基准列及运行编号。
3. 切换三节点。运行默认值，按 BUS-SLACK、LINE-1、BUS-A、LINE-2、BUS-B 讲解连接关系。保持 A 不变，依次改变 B 的 P 和 Q。
4. 对比两段线路和末端电压。刷新，在本人历史打开两次结果并载入其中一笔，核对该次的 P/Q。
5. 在隔离环境演示求解器故障及恢复。查看失败记录的输入与错误码，服务恢复后手动重试。若使用浏览器受控场景，讲明它所用的响应形态和覆盖范围。
6. 同一窗口切换到另一工程师，确认先前的运行编号和历史详情消失。

## 答辩前核对

|素材|当前证据|定稿负责人|
|---|---|---|
|三轮范围与版本|[交付索引](https://github.com/k0mondor/SE-Testing-Lab/blob/main/docs/deliverables.md)、[Sprint 3 要求](https://github.com/k0mondor/SE-Testing-Lab/blob/main/docs/sprint-3-simulation.md)|组长核对发布版本与六人贡献|
|求解与数值参考|[S3 PR #50](https://github.com/k0mondor/SE-Testing-Lab/pull/50)|同学 1 和 4 核对独立参考、原始精度与容差|
|功能证据|[U2 PR #36](https://github.com/k0mondor/SE-Testing-Lab/pull/36)、[B3 PR #44](https://github.com/k0mondor/SE-Testing-Lab/pull/44)、[独立测试 PR #43](https://github.com/k0mondor/SE-Testing-Lab/pull/43)|同学 4 提供统一候选 T11/T12 和受影响回归|
|非功能|[E2 PR #49](https://github.com/k0mondor/SE-Testing-Lab/pull/49)|同学 5 提供最终部署、升级、性能与真实恢复证据|
|可编辑稿和展示版|[PPTX](presentation/SConnect-课程汇报.pptx)、[PDF](presentation/SConnect-课程汇报.pdf)|同学 3 依据组长核对更新，双方按同版本彩排|

PPT 中的现有队友数据均标注来源。提交展示版前，由组长核对各轮版本、度量口径、贡献和证据链接，再用同版本截图或录屏作备用。

当前联调候选可用 [拓扑截图](evidence/three-bus-topology.png)、[历史还原截图](evidence/three-bus-history.png) 和[失败及恢复响应](evidence/outage-responses.json) 作为备用材料。团队候选更新后重录或替换截图。

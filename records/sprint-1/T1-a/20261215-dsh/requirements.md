# T1-a-review-9 需求侧复核：BASE/SIM/FINAL 测试材料与首轮证据

- 角色：requirements（requirements-analyst）；name=`requirements`；preset=`requirements-analyst`
- 任务：task-1；复核对象：同学4（T1-a）材料，只读
- 会话ID（`echo "$DSH_SESSION_ID"`）：`4791ffc3-b39b-41e5-9401-e374443a2d53`
- 复核日期：2026-12-15（Asia/Shanghai）

## 已检查文件

- tests/baseline/cases.json、cases.md、scope.md
- tests/e2e/cases.json、cases.md
- tests/final/manifest.json、README.md
- tests/fixtures/README.md（含引用的 simulation 输出与脚本存在性）
- records/sprint-1/T1-a/20261214-local/report.md、defects.md、task.md、results.json、SHA256SUMS.txt，及 evidence 下文件名与部分元数据（baseline-api/parity/ui、app-*、check-*、vue-tsc、numeric-reference、numeric-check-tests）
- docs/requirements.md（仅第1–3行，确认 G0 占位）；未读 meterials、密钥/.env、agent-team、.runtime

## 关键核对结果

|核对点|方法（只读命令）|结果|
|---|---|---|
|ID 对应|Python 读取 cases.json 与 manifest.json 求差集/计数|BASE 27 条、27 唯一；SIM 24 条、24 唯一；BASE∩SIM=∅；FINAL 51 条、51 唯一；FINAL 与 BASE∪SIM 双向差集均空，无重复/遗漏；cases.md 标题数 27/24 一致|
|首轮统计|Python 统计 results.json 状态并比对 FINAL|51 条、51 唯一；通过3 / 阻塞28 / 未执行20，合计51，失败0；与 report.md 第34行完全一致；逐ID集合与 FINAL 完全一致|
|五模块与缺口|通读 scope.md、抽读 cases.md/e2e cases.md 与 cases.json module 字段|scope.md 表列 core/connectivity/webconsole/edgeruntime/productservices 五模块及各自缺口；94 条 INV 库存逐条"未执行"；明确 productservices 原适配器"不适用（范围判定，不是通过）"且待组长确认；BASE 聚合域缺口已主动标注|
|边界表述|report.md、fixtures/README、SIM-NUMERIC 条目、numeric-reference 元数据|report 明确 23 静态断言仅对应3个BASE ID、不与51混算；数值复核仅 PR#11 导出结果（evidence scope="exported-result verification; not live integration"）；SIM-NUMERIC 记"阻塞"，注明"导出数值复核不替代系统验收"；未发现夸大为真实通过|
|数值证据|读取 evidence/numeric-reference.stdout.txt 与报告第19行对比|电压差0、LINE-1 差 1.9539925233402755e-12，`absoluteDifferences` 与报告一致；`tolerances` 注明 leader approval pending；numeric-check-tests 退出0、Ran 3 test，与报告"3项通过"一致|
|静态证据|读取 baseline-{api,parity,ui}.json 与 stdout|退出0；Ran 10/7/6 test，与报告 10/10、7/7、6/6 及 23 项一致；commit=6571b22，cwd=meterials/code|
|G0/冻结状态|manifest.json、docs/requirements.md、final/README|`candidate_commit=null`，`status=draft-not-release-acceptance`，`source_commit=6571b22…`；docs/requirements.md 仍为"待确认"占位；冻结前清单7项保留；限制说明未被删改|
|首轮证据齐全性|os.path.exists 校验 results.json 的 evidence 引用；比对 evidence 目录与 SHA256SUMS|3个通过ID的 evidence 引用全部存在；48个阻塞/未执行ID evidence 为空（未执行，合理）；evidence 42 个文件与 SHA256SUMS 列出的完全一致；`shasum -a 256 -c SHA256SUMS.txt` 73/73 OK；report 引用的 ../20261214-runner-check/results.json 存在|
|缺陷自洽|defects.md 与 manifest.defect_regressions|defects 为 ENV/DEP/ACCESS/KNOWN 共6条，无业务失败、无已修缺陷；`defect_regressions=[]` 与之自洽|

## 发现（按严重度）

1. **中｜聚合域过粗，尚不能支撑"完整详细回归"**：BASE-EXTENDED 将队列监控、移动应用、AI、Agent、导入导出、秘密/密钥、白标、IoT Hub、Git 版本控制、Trendz 等合并为1个ID；BASE-OTHER-PROTOCOL 将 CoAP/LwM2M/SNMP 合并为1个ID。scope.md 第15行与 cases.md"逐域结果单列/范围待组长确认"已诚实标注待拆分，故不是隐瞒；但拆分前一个ID的通过/失败无法定位到具体域，FINAL 的51项只能作为域级首批清单，不能声称覆盖全部详细场景。
2. **中｜SIM 的 module 标注不具区分度**：24条 SIM 的 module 字段全部为 `core/webconsole/productservices`（cases.json 统计），其中 SIM-ROLE/SIM-MENU/SIM-TENANT-LIST 等步骤并不涉及 productservices（如 SIM-ROLE 仅角色分配/登录/越权）。按 module 统计会高估 productservices 覆盖，也无法按模块拆分SIM覆盖率；scope.md 已声明 productservices 缺口，但建议后续细化 module 字段。
3. **低｜productservices 无独立可执行用例**：BASE 27项中无 productservices 模块用例，SIM 亦无独立 productservices ID；五模块中的该模块目前仅靠 scope.md"原外部适配器不适用"的范围判定（新增仿真在SIM保留）。该判定列于 manifest.freeze_requirements"确认全部五模块详细缺口"，尚未获组长确认，因此五模块覆盖声明应保持"4模块有设计+productservices待确认"的限定。
4. **低｜results.json 证据链只绑定3个静态ID**：app-*（开发副本23项静态）、check-*（5项工程检查）、vue-tsc、numeric-reference、numeric-check-tests、runner-check 等证据只在 report.md 叙述中引用，results.json 无轮次/候选版本/G0/异常字段，也未与任何ID关联；追溯依赖 report 文本。当前可通过 report 对应，但机器可校验性弱。
5. **低｜evidence/runner-overwrite-protection.txt 未被 report/defects/task/results 引用**：该文件在 evidence 及 SHA256SUMS 中存在（仅见同目录其他角色文档引用），首轮报告证据表未列出，属证据索引小缺口。
6. **通过项确认**：未发现ID不一致、统计不自洽、证据引用缺失或把静态/导出复核/真实集成混同为通过；G0占位、候选未冻结、无第二轮/第三轮报告等限制均已保留。

## 结论

- **可以支持**：①"原版及开发副本的离线静态检查通过"（原版3个ID/23断言；开发副本23项单列，不重复计数）；②"PR#11 导出结果已由独立方法复核、数值差在候选容差内，但仅为导出结果复核"；③"BASE/SIM/FINAL 域级首批测试设计与引用清单已建立，与ID/统计自洽，G0与候选版本未冻结、未开始真实业务/集成执行"。
- **不能支持**："Sprint 1 功能测试通过/最终完整回归通过/五模块真实执行通过/真实 HTTP 或仿真链路集成通过/候选版本验收通过"。首轮结果只支持"设计完成+静态基线通过+数值复核+其余48项阻塞或未执行"。
- 未发现需要推翻同学4首轮"不建议宣布通过"结论的材料问题；主要遗留是设计粒度（发现1–3）而非虚假声明。

## 未验证范围

- 未重跑任何测试或 evidence_runner，未执行功能红绿流程；仅运行只读 JSON 统计与 `shasum -c`。
- 未逐份阅读全部 evidence 原始 stdout/stderr，未复核 23 项静态断言的源码正确性、vue-tsc/check-* 的执行过程及 3 个检查器测试的断言细节；仅核对退出码、Ran 数、引用存在与报告数值一致性。
- 未核对 tests/fixtures/simulation/pr11-result.json 与 GitHub PR#11 提交对象的一致性，未联网核验来源URL；未验证 app 开发副本与上游提交的关系。
- 未核对 SHA256SUMS 之外的文件，未审查同学4之外角色的交付物，未判定课程验收标准整体是否满足。

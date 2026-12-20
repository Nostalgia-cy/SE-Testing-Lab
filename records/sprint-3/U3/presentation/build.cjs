const pptxgen = require('pptxgenjs');
const path = require('node:path');

const pptx = new pptxgen();
pptx.layout = 'LAYOUT_WIDE';
pptx.author = 'SConnect 项目组';
pptx.subject = '软件测试课程项目';
pptx.title = 'SConnect 电网仿真与软件测试';
pptx.lang = 'zh-CN';
const fontFace = 'Arial Unicode MS';
pptx.theme = {
  headFontFace: fontFace,
  bodyFontFace: fontFace,
  lang: 'zh-CN',
};

const C = {
  ink: '152C39',
  muted: '43616D',
  pale: 'EDF4F4',
  teal: '007C76',
  border: 'CBDDDA',
  white: 'FFFFFF',
};
const repo = 'https://github.com/k0mondor/SE-Testing-Lab';
const shape = pptx.ShapeType;
let page = 0;

function text(slide, value, x, y, w, h, options = {}) {
  slide.addText(value, {
    x, y, w, h, margin: 0, color: C.ink, fontSize: 18, fontFace, lang: 'zh-CN',
    valign: 'mid', breakLine: false, ...options,
  });
}

function box(slide, x, y, w, h, color = C.pale) {
  slide.addShape(shape.rect, {
    x, y, w, h, line: { color: C.border, transparency: 40 }, fill: { color },
  });
}

function arrow(slide, x, y, w, h = 0) {
  slide.addShape(shape.line, {
    x, y, w, h, line: { color: C.teal, width: 2, endArrowType: 'triangle' },
  });
}

function base(section, title, sources = [], note = '') {
  const slide = pptx.addSlide();
  page++;
  slide.background = { color: C.white };
  text(slide, section, 0.75, 0.44, 11.7, 0.28, { fontSize: 13, color: C.teal, bold: true });
  text(slide, title, 0.75, 0.9, 11.8, 0.7, { fontSize: 31, bold: true });
  slide.addShape(shape.line, {
    x: 0.75, y: 6.88, w: 11.83, h: 0, line: { color: C.border, width: 1 },
  });
  text(slide, 'SConnect  /  软件测试课程项目', 0.75, 7, 5, 0.2, { color: C.muted, fontSize: 9 });
  text(slide, String(page), 12.05, 7, 0.5, 0.2, { align: 'right', color: C.muted, fontSize: 9 });
  if (sources.length) {
    text(slide, '证据索引', 10.7, 7, 1.16, 0.2, {
      align: 'right', color: C.teal, fontSize: 9, hyperlink: { url: sources[0] },
    });
  }
  slide.addNotes([note, ...sources].filter(Boolean));
  return slide;
}

function card(slide, title, body, x, y, w, h) {
  box(slide, x, y, w, h);
  text(slide, title, x + 0.22, y + 0.17, w - 0.44, 0.45,
    { fontSize: 19, color: C.teal, bold: true });
  text(slide, body, x + 0.22, y + 0.76, w - 0.44, h - 0.92, { fontSize: 16, valign: 'top' });
}

function row(slide, key, value, y, height = 0.76) {
  box(slide, 0.76, y, 11.79, height);
  text(slide, key, 0.98, y + 0.11, 2.82, height - 0.22,
    { fontSize: 17, color: C.teal, bold: true });
  text(slide, value, 3.86, y + 0.11, 8.44, height - 0.22, { fontSize: 16 });
}

{
  const slide = base('项目范围', 'SConnect 电网仿真与软件测试', [
    repo + '/blob/main/docs/sprint-3-simulation.md',
    repo + '/blob/main/docs/deliverables.md',
  ], '阶段汇报稿。版本名称按各自证据引用，最终发布版本由组长确认。');
  text(slide, '从固定双节点算例，到可调 P/Q 的三节点潮流仿真', 0.78, 1.93, 11.5, 0.57,
    { fontSize: 24, color: C.muted });
  card(slide, '平台', '在 SConnect 中由仿真工程师从控制台发起运行。', 0.78, 3.22, 3.71, 1.82);
  card(slide, '求解', '通过 pandapower 集成平衡三相稳态潮流。', 4.80, 3.22, 3.71, 1.82);
  card(slide, '验证', '用独立数值对照、测试驱动和真实链路留证。', 8.82, 3.22, 3.71, 1.82);
}

{
  const slide = base('体系结构', '从控制台发起，在 Core 留档', [
    repo + '/blob/main/docs/sprint-3-simulation.md',
    repo + '/pull/44',
  ], '讲清请求校验、求解和历史归属的位置。部署图用于说明团队的单机 Docker 候选。');
  text(slide, '逻辑调用', 0.76, 1.83, 5.71, 0.39, { bold: true, fontSize: 22 });
  text(slide, '单机 Docker 部署', 6.87, 1.83, 5.71, 0.39, { bold: true, fontSize: 22 });
  card(slide, '工程师 → 控制台 → Core', 'Core 校验会话、角色和输入\nCore 转发到仿真求解服务\n按租户与本人读取历史快照', 0.77, 2.4, 5.64, 2.62);
  card(slide, '控制台代理 → Core 容器', 'Core → 内部仿真容器\nCore → PostgreSQL 运行记录\n仿真容器通过内部网络访问', 6.88, 2.4, 5.64, 2.62);
  text(slide, '正常、超时及失败恢复均通过同一个前端入口演示。', 0.79, 5.43, 11.5, 0.65,
    { fontSize: 18, color: C.muted });
}

{
  const slide = base('Scrum', '三轮增量与验收', [
    repo + '/blob/main/docs/team-plan/01-overall-plan.md',
    repo + '/pull/38', repo + '/pull/36', repo + '/issues/47',
  ], 'Sprint 1 的限定签收和 Sprint 2 前端合入来自不同阶段证据。第三轮独立结论待统一候选。');
  row(slide, 'Sprint 1 · 固定算例', '工程师入口、固定求解与错误提示。4.4.2 在已初始化单机环境限定签收。', 1.95, 0.92);
  row(slide, 'Sprint 2 · 倍率与历史', '增加倍率、基准对照及本人历史。U2 前端合入，联合验收继续跟踪。', 3.10, 0.92);
  row(slide, 'Sprint 3 · 多算例', '增加模型选择、独立 P/Q 与拓扑。T11/T12 在统一候选做独立验收。', 4.25, 0.92);
  text(slide, '回归保留双节点倍率、分页、角色权限和换号隔离。', 0.78, 5.68, 11.5, 0.37,
    { fontSize: 17, color: C.muted });
}

{
  const slide = base('操作演示', '改变 BUS-B 的负荷，沿拓扑看结果', [
    repo + '/issues/47', repo + '/pull/50',
  ], '先双节点，再三节点，先改 B 的 P，之后只改 B 的 Q。打开两条历史并比较保存的输入。');
  const steps = ['BUS-SLACK', 'LINE-1', 'BUS-A', 'LINE-2', 'BUS-B'];
  for (const [index, label] of steps.entries()) {
    const x = 0.82 + 2.42 * index;
    box(slide, x, 2.03, 1.8, 0.72);
    text(slide, label, x + 0.05, 2.13, 1.7, 0.48, { align: 'center', bold: true, fontSize: 17 });
    if (index < steps.length - 1) arrow(slide, x + 1.87, 2.39, 0.45);
  }
  row(slide, '默认运行', 'A、B 各 1 MW / 0.3 Mvar。读取节点电压和两段线路负载率。', 3.2);
  row(slide, '单独调参', '保持 A 不变，将 B 的 P 改为 1.5 MW，再单独改变 B 的 Q。', 4.13);
  row(slide, '历史还原', '从记录还原模型、当时的 P/Q 和结果，并演示错误后重试。', 5.06);
}

{
  const slide = base('数值验证', '按 ID 对照电压与线路负载率', [
    repo + '/issues/47#issuecomment-7869395821', repo + '/pull/50',
  ], '以下为求解器候选默认样例。页面显示值按约定精度舍入，验收对照使用原始精度。');
  card(slide, 'BUS-A 电压', '0.998395 p.u.', 0.78, 1.99, 5.67, 1.58);
  card(slide, 'BUS-B 电压', '0.997592 p.u.', 6.87, 1.99, 5.67, 1.58);
  card(slide, 'LINE-1 负载率', '60.3983%', 0.78, 3.79, 5.67, 1.58);
  card(slide, 'LINE-2 负载率', '30.2113%', 6.87, 3.79, 5.67, 1.58);
  text(slide, '独立参考容差  ·  电压 1e-8 p.u.  ·  负载率 1e-5 个百分点',
    0.8, 5.75, 11.5, 0.42, { color: C.muted, fontSize: 16 });
}

{
  const slide = base('TDD 与四角色', '把失败、修复与复测连在一起', [
    repo + '/pull/36',
    'https://github.com/Nostalgia-cy/SE-Testing-Lab/blob/af9b581e934919acae93dbb74c4e80e756b7e4af/records/sprint-2/U2/20261218-local-integration/dsh/README.md',
  ], '讲 U2 的真实 DSH 交接，再讲复测。四角色证据以实际会话和运行日志为准。');
  row(slide, '项目经理与需求分析', '拆成倍率、历史、边界和会话隔离，并给出可核对判据。', 1.98);
  row(slide, '开发与测试工程师', '复跑请求套件，补默认倍率回包、UUID 大小写和分页一致性断言。', 2.97);
  row(slide, '红灯 → 绿灯', '3 项新增断言先失败，修复后 13 项全过，另跑类型、构建和真实浏览器。', 3.96);
  text(slide, '三轮对照需记录有效用例、已知故障、误判和跳过。', 0.8, 5.39, 11.5, 0.5,
    { fontSize: 17, color: C.muted });
}

{
  const slide = base('测试结果', '模块实测与独立系统验收', [
    repo + '/pull/36#pullrequestreview-6422183129', repo + '/pull/44',
    repo + '/pull/50', repo + '/pull/43',
  ], '三行分别引用不同候选和测试对象。198 项是 #44 的逻辑检查口径，勿与用例数相加。');
  row(slide, 'U2 合并快照', '组长复核 API/UI 契约 16 项、前端请求 13 项通过。', 1.96);
  row(slide, 'Sprint 3 求解器候选', '求解器模块 20/20，较完整 HTTP 联调 13/13。', 2.95);
  row(slide, 'Sprint 3 Core 候选', 'PR #44 报告真实 Core、求解器及 PostgreSQL 的 198 项逻辑检查通过。', 3.94);
  row(slide, '统一候选独立结果', 'T11/T12、U2 受影响回归及成员 4 结论待收齐。', 4.93);
}

{
  const slide = base('非功能测试', '单机 Docker 的性能、恢复与限制', [
    repo + '/pull/49',
  ], '以下来自同学 5 在 #49 报告的 Sprint 2 环境。Sprint 3 以同一候选的复验更新。');
  card(slide, '仿真运行', '6.37 RPS\n单副本，Waitress 2 线程', 0.78, 2.03, 3.72, 2.02);
  card(slide, '历史查询', '28.41 RPS\n8 并发，505 条历史记录', 4.80, 2.03, 3.72, 2.02);
  card(slide, '求解器恢复', '4.60 秒首次成功\n7.45 秒连续三次成功', 8.82, 2.03, 3.72, 2.02);
  row(slide, '安全与高可用', '接口安全检查 16/16。单副本 HA-01 在该环境登记阻塞。', 4.63, 0.88);
}

{
  const slide = base('分工与交付', '统一候选复验、彩排及提交', [
    repo + '/blob/main/docs/team-plan/01-overall-plan.md',
    repo + '/blob/main/docs/team-plan/04-frontend-demo.md',
  ], '答辩前请组长确认成员姓名、实际贡献、候选提交、三轮度量和交付链接。');
  row(slide, '组长 / 同学 1 / 同学 2', '协调范围与发布 / 求解和参考值 / Core 接口、迁移和历史快照。', 1.92);
  row(slide, '同学 3 / 同学 4 / 同学 5', '前端与演示 / 独立功能测试 / 部署、非功能与归档。', 2.89);
  row(slide, '12 月 22–23 日', '核对数字、候选版本、六人贡献，做真实链路彩排。', 3.86);
  row(slide, '12 月 24 日', '交付可编辑 PPT、展示版、证据索引和同版本备用演示材料。', 4.83);
}

pptx.writeFile({ fileName: path.join(__dirname, 'SConnect-课程汇报.pptx') });

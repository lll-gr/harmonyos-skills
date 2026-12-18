#!/usr/bin/env node
import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const [inputPath, outputPath] = process.argv.slice(2);
if (!inputPath || !outputPath) {
  throw new Error("Usage: node render_inventory_xlsx.mjs <inventory.json> <output.xlsx>");
}

const data = JSON.parse(await fs.readFile(inputPath, "utf8"));
const statusZh = {
  implemented: "有",
  partial: "部分实现",
  mock: "有（mock）",
  unreachable: "代码存在但入口不可达",
  absent: "无",
  uncertain: "待确认",
  "not-applicable": "不适用",
};
const confidenceZh = { high: "高", medium: "中", low: "低" };
const releaseStageZh = { mvp: "MVP版本", core: "核心功能版本", full: "全量功能版本", uncertain: "待确认" };
const technicalStatusZh = { present: "存在依赖", none: "未发现依赖", uncertain: "是否依赖待确认", "not-applicable": "不适用" };
const provenanceZh = {
  "open-source": "开源",
  "closed-source": "闭源",
  mixed: "开源与闭源混合",
  unknown: "待核实（仓库内证据不足）",
};
const dependencyKindZh = { sdk: "SDK", so: "SO 动态库" };
const linkageZh = { direct: "直接依赖", transitive: "传递依赖", dynamic: "动态加载", unknown: "待核实" };

function evidenceText(items = []) {
  return items.map((item) => `${item.path}:${item.line_start}（${item.type}，${item.summary ?? ""}）`).join("；");
}

function dependencyText(value = {}) {
  const status = technicalStatusZh[value.status] ?? value.status ?? "";
  const items = (value.items ?? []).map((item) => {
    const kind = dependencyKindZh[item.kind] ?? item.kind ?? "待核实";
    const provenance = provenanceZh[item.provenance] ?? item.provenance ?? "待核实（仓库内证据不足）";
    const linkage = linkageZh[item.linkage] ?? item.linkage ?? "待核实";
    const required = item.required ? "主流程必需" : "非主流程必需/辅助体验";
    return `${item.name}【依赖类型：${kind}；开闭源属性：${provenance}；主流程必要性：${required}；链接方式：${linkage}；用途：${item.purpose ?? "待补充"}】`;
  });
  return items.length ? `${status}：${items.join("；")}` : status;
}

function permissionText(value = {}) {
  const status = technicalStatusZh[value.status] ?? value.status ?? "";
  const items = (value.items ?? []).map((item) => `${item.name}（${item.requirement}，${item.required_when ?? ""}，${item.purpose ?? ""}）`);
  return items.length ? `${status}：${items.join("；")}` : status;
}

function columnName(index) {
  let value = index + 1;
  let result = "";
  while (value > 0) {
    value -= 1;
    result = String.fromCharCode(65 + (value % 26)) + result;
    value = Math.floor(value / 26);
  }
  return result;
}

const workbook = Workbook.create();
const sheet = workbook.worksheets.add("功能清单");
sheet.showGridLines = false;

const headers = ["一级模块", "二级模块", "三级模块", "四级模块", "入口上下文", "类型", "触发方式", "结果/目标", "功能版本", "版本判定依据"];
for (const repo of data.repositories) {
  headers.push(`${repo.label}状态`, `${repo.label}置信度`, `${repo.label}技术栈`, `${repo.label}第三方 SDK/SO 依赖明细`, `${repo.label}权限依赖`, `${repo.label}证据`, `${repo.label}备注`);
}
headers.push("条件", "公共备注");

const rows = data.features.map((feature) => {
  const levels = [...feature.path, ...Array(4 - feature.path.length).fill("")];
  const row = [...levels, feature.entry_context, feature.kind, feature.trigger, feature.effect ?? "", releaseStageZh[feature.release_stage] ?? feature.release_stage ?? "", feature.release_rationale ?? ""];
  for (const repo of data.repositories) {
    const impl = feature.implementations[repo.id];
    row.push(statusZh[impl.status] ?? impl.status, confidenceZh[impl.confidence] ?? impl.confidence, (impl.technology_stack ?? []).join(" + "), dependencyText(impl.external_dependencies), permissionText(impl.android_permissions), evidenceText(impl.evidence), impl.notes ?? "");
  }
  row.push((feature.conditions ?? []).join("；"), feature.notes ?? "");
  return row;
});

const lastCol = columnName(headers.length - 1);
sheet.getRange(`A1:${lastCol}1`).merge();
sheet.getRange("A1").values = [[data.title ?? "应用功能清单"]];
sheet.getRange("A2").values = [[`共 ${rows.length} 条功能路径；${data.repositories.length} 个代码仓；层级按用户可见入口与点击路径组织`]];
sheet.getRange(`A2:${lastCol}2`).merge();
sheet.getRange(`A4:${lastCol}4`).values = [headers];
if (rows.length) {
  sheet.getRange(`A5:${lastCol}${rows.length + 4}`).values = rows;
}

sheet.getRange(`A1:${lastCol}1`).format = {
  fill: "#1F4E78",
  font: { bold: true, color: "#FFFFFF", size: 16 },
  horizontalAlignment: "center",
  verticalAlignment: "center",
};
sheet.getRange(`A2:${lastCol}2`).format = {
  fill: "#D9EAF7",
  font: { color: "#365F91", italic: true },
  horizontalAlignment: "left",
};
sheet.getRange(`A4:${lastCol}4`).format = {
  fill: "#8DB4E2",
  font: { bold: true, color: "#17365D" },
  horizontalAlignment: "center",
  verticalAlignment: "center",
  wrapText: true,
  borders: { preset: "all", style: "thin", color: "#6B7C93" },
};
if (rows.length) {
  const body = sheet.getRange(`A5:${lastCol}${rows.length + 4}`);
  body.format = {
    verticalAlignment: "top",
    wrapText: true,
    borders: { preset: "all", style: "thin", color: "#D9E2F3" },
  };
}

sheet.getRange("A:D").format.columnWidthPx = 145;
sheet.getRange("E:F").format.columnWidthPx = 105;
sheet.getRange("G:H").format.columnWidthPx = 220;
sheet.getRange("I:I").format.columnWidthPx = 120;
sheet.getRange("J:J").format.columnWidthPx = 260;
for (let repoIndex = 0; repoIndex < data.repositories.length; repoIndex += 1) {
  const base = 10 + repoIndex * 7;
  sheet.getRange(`${columnName(base)}:${columnName(base)}`).format.columnWidthPx = 120;
  sheet.getRange(`${columnName(base + 1)}:${columnName(base + 1)}`).format.columnWidthPx = 80;
  sheet.getRange(`${columnName(base + 2)}:${columnName(base + 2)}`).format.columnWidthPx = 130;
  sheet.getRange(`${columnName(base + 3)}:${columnName(base + 4)}`).format.columnWidthPx = 300;
  sheet.getRange(`${columnName(base + 5)}:${columnName(base + 5)}`).format.columnWidthPx = 360;
  sheet.getRange(`${columnName(base + 6)}:${columnName(base + 6)}`).format.columnWidthPx = 220;
  if (rows.length) {
    const statusRange = sheet.getRange(`${columnName(base)}5:${columnName(base)}${rows.length + 4}`);
    statusRange.conditionalFormats.add("containsText", { text: "mock", format: { fill: "#FFF2CC", font: { color: "#7F6000" } } });
    statusRange.conditionalFormats.add("containsText", { text: "入口不可达", format: { fill: "#FCE4D6", font: { color: "#9C5700" } } });
    statusRange.conditionalFormats.add("containsText", { text: "部分", format: { fill: "#FFF2CC", font: { color: "#7F6000" } } });
    statusRange.conditionalFormats.add("containsText", { text: "待确认", format: { fill: "#FFF2CC", font: { color: "#7F6000" } } });
    statusRange.conditionalFormats.add("containsText", { text: "无", format: { fill: "#FCE4D6", font: { color: "#9C0006" } } });
    statusRange.conditionalFormats.add("containsText", { text: "有", format: { fill: "#E2F0D9", font: { color: "#375623" } } });
  }
}
sheet.getRange(`${columnName(headers.length - 2)}:${lastCol}`).format.columnWidthPx = 220;
sheet.getRange("1:1").format.rowHeightPx = 32;
sheet.getRange("2:2").format.rowHeightPx = 24;
sheet.getRange("4:4").format.rowHeightPx = 34;
sheet.freezePanes.freezeRows(4);
sheet.freezePanes.freezeColumns(4);

// Merge repeated hierarchy prefixes without merging across entry contexts.
for (let level = 0; level < 4; level += 1) {
  let start = 0;
  while (start < data.features.length) {
    const feature = data.features[start];
    const value = feature.path[level];
    if (!value) {
      start += 1;
      continue;
    }
    const prefix = JSON.stringify([feature.entry_context, ...feature.path.slice(0, level + 1)]);
    let end = start + 1;
    while (end < data.features.length) {
      const other = data.features[end];
      if (JSON.stringify([other.entry_context, ...other.path.slice(0, level + 1)]) !== prefix) break;
      end += 1;
    }
    if (end - start > 1) {
      const col = columnName(level);
      sheet.getRange(`${col}${start + 5}:${col}${end + 4}`).merge();
      sheet.getRange(`${col}${start + 5}:${col}${end + 4}`).format.verticalAlignment = "center";
    }
    start = end;
  }
}

const report = workbook.worksheets.add("质量报告");
report.showGridLines = false;
report.getRange("A1:D1").merge();
report.getRange("A1").values = [["分析范围与质量报告"]];
report.getRange("A1:D1").format = { fill: "#1F4E78", font: { bold: true, color: "#FFFFFF", size: 15 }, horizontalAlignment: "center" };
report.getRange("A3:D3").values = [["代码仓", "平台", "修订版本", "路径"]];
report.getRange("A3:D3").format = { fill: "#8DB4E2", font: { bold: true }, borders: { preset: "all", style: "thin", color: "#6B7C93" } };
const repoRows = data.repositories.map((repo) => [repo.label, repo.platform ?? "", repo.revision ?? "", repo.path]);
if (repoRows.length) {
  report.getRange(`A4:D${repoRows.length + 3}`).values = repoRows;
  report.getRange(`4:${repoRows.length + 3}`).format.rowHeightPx = 56;
}
const questionStart = repoRows.length + 6;
report.getRange(`A${questionStart}:D${questionStart}`).merge();
report.getRange(`A${questionStart}`).values = [["待确认项"]];
report.getRange(`A${questionStart}:D${questionStart}`).format = { fill: "#FFF2CC", font: { bold: true, color: "#7F6000" } };
const questions = data.open_questions?.length ? data.open_questions : ["无"];
report.getRange(`A${questionStart + 1}:D${questionStart + questions.length}`).values = questions.map((item) => [item, "", "", ""]);
for (let index = 0; index < questions.length; index += 1) {
  report.getRange(`A${questionStart + 1 + index}:D${questionStart + 1 + index}`).merge();
}
report.getRange(`${questionStart + 1}:${questionStart + questions.length}`).format.rowHeightPx = 42;
report.getRange("A:A").format.columnWidthPx = 210;
report.getRange("B:B").format.columnWidthPx = 120;
report.getRange("C:C").format.columnWidthPx = 220;
report.getRange("D:D").format.columnWidthPx = 500;
report.getUsedRange().format.wrapText = true;
report.freezePanes.freezeRows(3);

const legend = workbook.worksheets.add("状态说明");
legend.showGridLines = false;
legend.getRange("A1:C1").values = [["状态", "含义", "判定要点"]];
legend.getRange("A1:C1").format = { fill: "#1F4E78", font: { bold: true, color: "#FFFFFF" } };
legend.getRange("A2:C8").values = [
  ["有", "正式入口可达且主要效果已接线", "可见性 + 交互/路由 + 目标/效果证据"],
  ["部分实现", "只实现部分路径、条件或效果", "明确缺失部分"],
  ["有（mock）", "UI/路由存在但业务效果为占位", "静态数据、空回调、占位页或仅 toast"],
  ["代码存在但入口不可达", "实现文件存在但正式入口不可达", "记录断开的入口链"],
  ["无", "系统性负向复核后确认未实现", "必须记录 negative_searches"],
  ["待确认", "动态行为或证据缺口无法判定", "列入待确认项"],
  ["不适用", "产品或平台语义不适用", "说明适用范围"],
];
legend.getRange("A1:C8").format = { wrapText: true, borders: { preset: "all", style: "thin", color: "#D9E2F3" } };
legend.getRange("A:A").format.columnWidthPx = 170;
legend.getRange("B:B").format.columnWidthPx = 320;
legend.getRange("C:C").format.columnWidthPx = 420;
legend.freezePanes.freezeRows(1);

const versionStart = 10;
legend.getRange(`A${versionStart}:C${versionStart}`).values = [["功能版本", "含义", "判定要点"]];
legend.getRange(`A${versionStart}:C${versionStart}`).format = { fill: "#1F4E78", font: { bold: true, color: "#FFFFFF" } };
legend.getRange(`A${versionStart + 1}:C${versionStart + 4}`).values = [
  ["MVP版本", "形成最小可用闭环不可缺少", "移除后主要用户价值路径无法完成"],
  ["核心功能版本", "显著影响主流使用、信任、留存或异常处理", "不阻断最小闭环，但属于常用关键能力"],
  ["全量功能版本", "扩展体验、生态、运营、个性化或低频辅助", "不应按代码复杂度判定"],
  ["待确认", "缺少产品定位或路线图", "不猜测实际历史上线版本"],
];
legend.getRange(`A${versionStart}:C${versionStart + 4}`).format = { wrapText: true, borders: { preset: "all", style: "thin", color: "#D9E2F3" } };

workbook.recalculate();
const inspections = [];
for (const [sheetName, range, previewName] of [
  ["功能清单", `A1:${lastCol}${Math.min(rows.length + 4, 18)}`, "inventory"],
  ["质量报告", `A1:D${questionStart + questions.length}`, "quality-report"],
  ["状态说明", `A1:C${versionStart + 4}`, "legend"],
]) {
  const check = await workbook.inspect({ kind: "table", range: `${sheetName}!${range}`, include: "values,formulas", tableMaxRows: 20, tableMaxCols: 20, maxChars: 12000 });
  inspections.push(check.ndjson);
  const preview = await workbook.render({ sheetName, autoCrop: "all", scale: 1, format: "png" });
  await fs.writeFile(path.join("/tmp", `feature-inventory-${previewName}.png`), new Uint8Array(await preview.arrayBuffer()));
}
const errors = await workbook.inspect({ kind: "match", searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!", options: { useRegex: true, maxResults: 300 }, summary: "final formula error scan" });
inspections.push(errors.ndjson);

await fs.mkdir(path.dirname(outputPath), { recursive: true });
const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(outputPath);
await fs.writeFile(`${outputPath}.inspect.ndjson`, inspections.join("\n"), "utf8");
console.log(JSON.stringify({ output: path.resolve(outputPath), features: rows.length, sheets: 3 }));

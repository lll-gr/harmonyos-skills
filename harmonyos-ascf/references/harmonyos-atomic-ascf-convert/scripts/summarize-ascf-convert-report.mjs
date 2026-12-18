#!/usr/bin/env node
/**
 * 将 __ascfConvertReport/js/data.js 转为终端可读摘要，便于 Agent / CI 快速扫报告。
 *
 *用法：
 *  node summarize-ascf-convert-report.mjs "<ASCF工程根或data.js>"
 *  macOS/Linux 示例路径: "/Users/you/proj/my-app-ascf"
 *  Windows 示例路径: "C:/Users/you/proj/my-app-ascf"  （推荐正斜杠，避免反斜杠转义）
 *
 *  node summarize-ascf-convert-report.mjs --status=3 <路径>   # 默认只列 status===3（常见为待处理）
 *  node summarize-ascf-convert-report.mjs --all-status <路径>
 *  node summarize-ascf-convert-report.mjs --json <路径>
 *
 * 说明：status 语义以对应版本 ASCF Toolkit 报告的 UI 为准；不同版本枚举可能变动。
 */

import fs from 'fs';
import path from 'path';

function printHelp() {
  console.log(`
用法:
  node summarize-ascf-convert-report.mjs [--status=N] [--all-status] [--json] <路径>

<路径> 可为以下之一：
  • ASCF 工程根目录（包含 ascf/ascf_src/...）
  • data.js 的绝对路径

选项:
  --status=N    仅输出 transforms 中 status 为 N 的条目（默认 3）
  --all-status  不按 status 过滤，按文件输出并带上 status
  --json         stdout 打印单行 JSON（含 files 数组），便于脚本消费
  -h, --help    显示本说明

路径（macOS / Windows 通用）:
  • 含空格或中文目录名时，整条路径请用双引号 "" 包起来。
  • Windows 下传入 -o 建议写 "盘符:/目录/..." 使用正斜杠；若使用反斜杠路径，请将整条写入双引号并按所用终端规则转义（易错时优先改用正斜杠形式）。

示例:
  node summarize-ascf-convert-report.mjs "/Users/me/my-app-ascf"
  node summarize-ascf-convert-report.mjs "C:/Users/me/my-app-ascf"
  node summarize-ascf-convert-report.mjs --all-status "C:/abs/path/to/data.js"
`.trim());
}

function parseArgs(argv) {
  let status = 3;
  let allStatus = false;
  let json = false;
  const pos = [];
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === '-h' || a === '--help') return { help: true };
    if (a === '--all-status') {
      allStatus = true;
      continue;
    }
    if (a === '--json') {
      json = true;
      continue;
    }
    if (a.startsWith('--status=')) {
      status = Number(a.slice('--status='.length));
      if (Number.isNaN(status)) status = 3;
      continue;
    }
    pos.push(a);
  }
  return { status, allStatus, json, positional: pos };
}

function findDataJs(input) {
  const abs = path.resolve(input);
  if (!fs.existsSync(abs)) {
    throw new Error(`路径不存在: ${abs}`);
  }
  const st = fs.statSync(abs);
  if (st.isFile()) {
    if (!abs.endsWith('data.js') && path.basename(abs) !== 'data.js') {
      console.warn('[warn] 传入的是文件但不是 data.js 文件名，仍将尝试按 JSON 块解析');
    }
    return abs;
  }
  const candidates = [
    path.join(abs, 'ascf', 'ascf_src', '__ascfConvertReport', 'js', 'data.js'),
    path.join(abs, 'ascf_src', '__ascfConvertReport', 'js', 'data.js'),
    path.join(abs, '__ascfConvertReport', 'js', 'data.js'),
  ];
  for (const c of candidates) {
    if (fs.existsSync(c)) return path.resolve(c);
  }
  throw new Error(
    `在目录下未找到 data.js，已尝试:\n${candidates.map((c) => '  - ' + c).join('\n')}`
  );
}

function extractJsonObject(content) {
  const startIdx = content.indexOf('{');
  const endIdx = content.lastIndexOf('}');
  if (startIdx === -1 || endIdx <= startIdx) {
    throw new Error('无法在 data.js 中定位外层 { ... } JSON 对象（文件格式可能已变更）');
  }
  const jsonStr = content.slice(startIdx, endIdx + 1);
  return JSON.parse(jsonStr);
}

function buildRows(data, { allStatus, status }) {
  const transforms = data.transforms;
  if (!transforms || typeof transforms !== 'object') {
    throw new Error('解析结果不含 transforms 对象（data.js 结构可能已变更）');
  }
  const rows = [];
  for (const [file, info] of Object.entries(transforms)) {
    if (!info || typeof info !== 'object') continue;
    const st = info.status;
    if (!allStatus && Number(st) !== Number(status)) continue;
    rows.push({
      file,
      status: st,
      components: Array.isArray(info.components) ? info.components : [],
    });
  }
  return rows.sort((a, b) => a.file.localeCompare(b.file));
}

function printHuman(rows) {
  if (rows.length === 0) {
    console.log('（无匹配的 transforms 条目）');
    return;
  }
  for (const row of rows) {
    console.log(`=== FILE: ${row.file} ===`);
    console.log(`  status: ${row.status}`);
    if (row.components.length === 0) {
      console.log('  (无 components 数组或为空)');
      console.log('');
      continue;
    }
    for (const comp of row.components) {
      const name = comp && typeof comp.name !== 'undefined' ? comp.name : '(unknown)';
      const attrs = comp && Array.isArray(comp.attrs) ? comp.attrs.join(', ') : comp?.attrs ?? 'N/A';
      const doc = comp && comp.doc != null && comp.doc !== '' ? comp.doc : 'N/A';
      console.log(`  API/Component: ${name}`);
      console.log(`  Issue: ${attrs}`);
      console.log(`  Doc: ${doc}`);
      console.log('');
    }
  }
}

function main() {
  const args = parseArgs(process.argv);
  if (args.help) {
    printHelp();
    process.exit(0);
  }
  const input = args.positional[0];
  if (!input) {
    console.error('错误: 请提供 ASCF 工程根或 data.js 路径');
    printHelp();
    process.exit(1);
  }

  let dataPath;
  try {
    dataPath = findDataJs(input);
  } catch (e) {
    console.error(String(e.message || e));
    process.exit(1);
  }

  let data;
  try {
    data = extractJsonObject(fs.readFileSync(dataPath, 'utf8'));
  } catch (e) {
    console.error(`读取或解析失败: ${dataPath}`);
    console.error(String(e.message || e));
    process.exit(1);
  }

  const rows = buildRows(data, { allStatus: args.allStatus, status: args.status });

  if (args.json) {
    console.log(JSON.stringify({ dataJs: dataPath, count: rows.length, files: rows }));
    return;
  }

  console.log(`data.js: ${dataPath}`);
  if (args.allStatus) {
    console.log('模式: --all-status（全部 status）\n');
  } else {
    console.log(`模式: status === ${args.status}\n`);
  }
  printHuman(rows);
}

main();

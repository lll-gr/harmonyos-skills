#!/usr/bin/env node
/**
 * harmonyos-skills CLI
 * 把本包内置的 HarmonyOS Agent Skills 安装到 Claude Code / Cursor / Codex 等 AI 工具的 skills 目录。
 */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PKG_ROOT = path.resolve(__dirname, '..');
const PKG = JSON.parse(fs.readFileSync(path.join(PKG_ROOT, 'package.json'), 'utf8'));
const META_FILE = '.harmonyos-skills.json';

/** 各工具读取 skills 的目录（相对项目根目录 / 用户主目录） */
const TOOLS = {
  agents: { label: '通用（.agents）', project: '.agents/skills', global: '.agents/skills' },
  codex: { label: 'OpenAI Codex', project: '.agents/skills', global: '.agents/skills' },
  claude: { label: 'Claude Code', project: '.claude/skills', global: '.claude/skills' },
  cursor: { label: 'Cursor', project: '.cursor/skills', global: '.cursor/skills' },
  copilot: { label: 'GitHub Copilot (VS Code)', project: '.github/skills', global: '.copilot/skills' },
  gemini: { label: 'Gemini CLI', project: '.gemini/skills', global: '.gemini/skills' },
  opencode: { label: 'OpenCode', project: '.opencode/skills', global: '.config/opencode/skills' },
  qwen: { label: 'Qwen Code', project: '.qwen/skills', global: '.qwen/skills' },
};

function fail(message) {
  console.error(`\n错误：${message}\n`);
  process.exit(1);
}

/** 解析 SKILL.md 顶部的 YAML frontmatter（只取 name / description / version） */
function parseFrontmatter(md) {
  const m = md.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/);
  if (!m) return {};
  const data = {};
  let key = null;
  let buf = [];
  const flush = () => {
    if (key) {
      data[key] = buf.join(' ').replace(/\s+/g, ' ').trim();
      key = null;
      buf = [];
    }
  };
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (kv) {
      flush();
      const val = kv[2].trim();
      if (['>-', '>', '|', '|-'].includes(val)) {
        key = kv[1];
      } else {
        data[kv[1]] = val.replace(/^['"]|['"]$/g, '').trim();
      }
    } else if (key && /^\s+\S/.test(line)) {
      buf.push(line.trim());
    }
  }
  flush();
  return data;
}

/** 扫描包根目录下所有包含 SKILL.md 的目录 */
function listSkills() {
  return fs
    .readdirSync(PKG_ROOT, { withFileTypes: true })
    .filter((d) => d.isDirectory() && fs.existsSync(path.join(PKG_ROOT, d.name, 'SKILL.md')))
    .map((d) => {
      const dir = path.join(PKG_ROOT, d.name);
      const fm = parseFrontmatter(fs.readFileSync(path.join(dir, 'SKILL.md'), 'utf8'));
      return {
        name: d.name,
        version: fm.version || '0.0.0',
        description: fm.description || '',
        dir,
      };
    })
    .sort((a, b) => a.name.localeCompare(b.name));
}

function parseArgs(argv) {
  const opts = { global: false, dir: null, tools: [], help: false, version: false };
  const positional = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '-h' || a === '--help') opts.help = true;
    else if (a === '-v' || a === '--version') opts.version = true;
    else if (a === '-g' || a === '--global') opts.global = true;
    else if (a === '--dir') {
      opts.dir = argv[++i];
      if (!opts.dir) fail('--dir 需要一个路径参数');
    } else if (a.startsWith('--dir=')) opts.dir = a.slice('--dir='.length);
    else if (a === '-t' || a === '--tool') {
      const v = argv[++i];
      if (!v) fail('--tool 需要一个工具名');
      opts.tools.push(...v.split(','));
    } else if (a.startsWith('--tool=')) {
      opts.tools.push(...a.slice('--tool='.length).split(','));
    } else if (a.startsWith('-')) fail(`未知选项：${a}（用 --help 查看用法）`);
    else positional.push(a);
  }
  opts.tools = opts.tools.map((t) => t.trim().toLowerCase()).filter(Boolean);
  return { opts, positional };
}

/** 根据参数解析出本次操作的目标 skills 目录 */
function resolveTargets(opts) {
  const base = opts.global ? os.homedir() : process.cwd();
  if (opts.dir) {
    return [{ label: '自定义目录', dir: path.resolve(base, opts.dir) }];
  }
  const toolKeys = opts.tools.length ? opts.tools : ['agents'];
  const targets = [];
  const add = (key) => {
    const t = TOOLS[key];
    const dir = path.resolve(base, opts.global ? t.global : t.project);
    if (!targets.some((x) => x.dir === dir)) targets.push({ label: t.label, dir });
  };
  for (const key of toolKeys) {
    if (key === 'all') {
      for (const k of Object.keys(TOOLS)) add(k);
    } else if (TOOLS[key]) {
      add(key);
    } else {
      fail(`未知的 --tool：${key}\n可选：${Object.keys(TOOLS).join('、')}、all`);
    }
  }
  return targets;
}

function readMeta(dir) {
  const file = path.join(dir, META_FILE);
  try {
    const meta = JSON.parse(fs.readFileSync(file, 'utf8'));
    if (meta && typeof meta.skills === 'object' && meta.skills) return meta;
  } catch {
    /* 没有或损坏时当作空记录 */
  }
  return { package: PKG.name, skills: {} };
}

function writeMeta(dir, meta) {
  const file = path.join(dir, META_FILE);
  if (Object.keys(meta.skills).length === 0) {
    fs.rmSync(file, { force: true });
    return;
  }
  meta.package = PKG.name;
  meta.packageVersion = PKG.version;
  fs.writeFileSync(file, `${JSON.stringify(meta, null, 2)}\n`, 'utf8');
}

function cmdList() {
  const skills = listSkills();
  console.log(`\n${PKG.name}@${PKG.version} 内置 ${skills.length} 个技能：\n`);
  for (const s of skills) {
    console.log(`  ${s.name}  v${s.version}`);
    const desc = s.description.replace(/\s+/g, ' ');
    console.log(`      ${desc.length > 130 ? `${desc.slice(0, 130)}…` : desc}\n`);
  }
}

function cmdInstall(names, opts) {
  const skills = listSkills();
  let selected = skills;
  if (names.length) {
    const known = new Map(skills.map((s) => [s.name, s]));
    const unknown = names.filter((n) => !known.has(n));
    if (unknown.length) {
      fail(`找不到技能：${unknown.join('、')}\n可用技能：${[...known.keys()].join('、')}`);
    }
    selected = [...new Set(names)].map((n) => known.get(n));
  }
  if (!selected.length) fail('包内没有可安装的技能');

  const targets = resolveTargets(opts);
  for (const t of targets) {
    fs.mkdirSync(t.dir, { recursive: true });
    const meta = readMeta(t.dir);
    console.log(`\n目标：${t.dir}（${t.label}）`);
    for (const s of selected) {
      const dest = path.join(t.dir, s.name);
      const existed = fs.existsSync(dest);
      fs.rmSync(dest, { recursive: true, force: true });
      fs.cpSync(s.dir, dest, { recursive: true });
      meta.skills[s.name] = {
        version: s.version,
        packageVersion: PKG.version,
        installedAt: new Date().toISOString(),
      };
      console.log(`  ${existed ? '↻ 已更新' : '✓ 已安装'}  ${s.name}@${s.version}`);
    }
    writeMeta(t.dir, meta);
  }
  console.log(`\n完成：${selected.length} 个技能 → ${targets.length} 个目录。重新打开或刷新你的 AI 工具即可生效。\n`);
}

function cmdRemove(names, opts) {
  const targets = resolveTargets(opts);
  const bundled = listSkills().map((s) => s.name);
  let removed = 0;
  for (const t of targets) {
    if (!fs.existsSync(t.dir)) continue;
    const meta = readMeta(t.dir);
    const candidates = names.length
      ? [...new Set(names)]
      : [...new Set([...Object.keys(meta.skills), ...bundled])];
    for (const n of candidates) {
      if (n.includes('/') || n.includes('\\') || n.includes('..')) fail(`非法技能名：${n}`);
      const dest = path.join(t.dir, n);
      if (fs.existsSync(dest)) {
        fs.rmSync(dest, { recursive: true, force: true });
        delete meta.skills[n];
        removed++;
        console.log(`  ✗ 已移除  ${n}  ←  ${t.dir}`);
      }
    }
    writeMeta(t.dir, meta);
  }
  if (!removed) console.log('\n没有找到可移除的技能。');
  else console.log(`\n完成：共移除 ${removed} 个技能目录。\n`);
}

function printHelp() {
  console.log(`
${PKG.name}@${PKG.version} — ${PKG.description}

用法：
  npx ${PKG.name} [install] [技能名...] [选项]     安装技能（默认安装全部）
  npx ${PKG.name} list                            列出内置技能
  npx ${PKG.name} remove [技能名...] [选项]        卸载技能（不带名称则移除全部已装技能）

命令别名：install = add / i / update，list = ls，remove = rm / uninstall

选项：
  -g, --global       安装到用户主目录（全局生效）；默认安装在当前项目目录
  --dir <path>       自定义 skills 目录（技能文件夹会直接放进该目录）
  -t, --tool <名称>  目标工具，可逗号分隔或重复指定，默认 agents
                     可选：${Object.keys(TOOLS).join('、')}、all
  -h, --help         显示帮助
  -v, --version      显示版本

示例：
  npx ${PKG.name}                              安装全部技能到 ./.agents/skills
  npx ${PKG.name} install claude --global      安装全部技能到 ~/.claude/skills
  npx ${PKG.name} add deveco-cli -t cursor     只安装 deveco-cli 到 ./.cursor/skills
  npx ${PKG.name} list                         查看都有哪些技能
`);
}

function main() {
  const { opts, positional } = parseArgs(process.argv.slice(2));
  if (opts.version) {
    console.log(PKG.version);
    return;
  }
  if (opts.help) {
    printHelp();
    return;
  }
  const [cmd = 'install', ...rest] = positional;
  switch (cmd) {
    case 'install':
    case 'add':
    case 'i':
    case 'update':
    case 'upgrade':
      cmdInstall(rest, opts);
      break;
    case 'list':
    case 'ls':
      cmdList();
      break;
    case 'remove':
    case 'rm':
    case 'uninstall':
      cmdRemove(rest, opts);
      break;
    case 'help':
      printHelp();
      break;
    default:
      fail(`未知命令：${cmd}（用 --help 查看用法）`);
  }
}

main();
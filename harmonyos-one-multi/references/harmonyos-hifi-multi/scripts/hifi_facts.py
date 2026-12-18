# hifi_facts.py —— ArkTS 页面结构摘要（高保真「摘要 + 下钻」读取用）
# 用法: python hifi_facts.py Page1.ets [Page2.ets ...] [--json facts.json]
# 输出: 每页本地 import 下钻指引、build()/@Builder 容器链（带行号，含返回键/
#       搜索框等关键叶子与标题栏返回键探测）、文案、ForEach 数据源与顶层条目数
#       （定义在本文件时可解析）、条件/断点分支、自适应现状（断点/宽度适配机制
#       的有无结论）、资源引用。摘要用于确定结构事实与下钻位置；视觉细节
#       （对齐、间距语义）按 harmonyos-hifi-multi 的 references/hifi-html.md 生成规则的平台语义翻译，
#       不在此提取。
# --json: 追加落盘结构化事实（外壳类型/承载清单/文案/条目数/关键叶子/页签文案/
#       自适应现状/全文字面量），供 hifi_check.py --facts 源码映射校验消费；
#       文本摘要输出不变。
import json
import os
import re
import sys

CONTAINER = re.compile(
    r'^\s*(NavDestination|Navigation|Tabs|TabContent|SideBarContainer|'
    r'Column|Row|Flex|Stack|Scroll|List|ListItem|Grid|GridRow|GridCol|'
    r'Swiper|WaterFlow|Button|TitleBar)\s*[\(\{]')
COMPONENT = re.compile(r'^\s*[A-Z][A-Za-z0-9_]*\s*\(')
LEAF = re.compile(
    r'^\s*(Text|Image|Icon|SymbolGlyph|TextInput|TextArea|TextField|Search|'
    r'Checkbox|Radio|Toggle|Slider|Progress|Divider|Badge|Marquee|Rating|'
    r'QRCode|TextClock|TextTimer|Circle|Rect|Path|Polygon|Polyline|Ellipse|'
    r'Line|Web|XComponent|Video|RichText|DataPanel|Gauge|Menu|MenuItem)\s*\(')
ATTR = re.compile(
    r'^\s*\.(alignItems|justifyContent|width|height|constraintSize|layoutWeight|'
    r'lanes|columnsTemplate|tabBar|barPosition|vertical|barWidth|barHeight|'
    r'hideTitleBar|mode|space)\(')
IMPORT = re.compile(r"^\s*import\b.*from\s+['\"]([^'\"]+)['\"]")
IMPORT_SYMS = re.compile(r"import\s+(?:type\s+)?\{([^}]+)\}")
TEXT_LIT = re.compile(r"""Text\s*\(\s*(['"])((?:(?!\1).)*)\1""")
FOREACH = re.compile(r"\bForEach\s*\(\s*([A-Za-z_][\w.]*)")
IFCOND = re.compile(r"^\s*(if|else\s+if)\s*\((.{0,90})")
RES = re.compile(r"\$r\s*\(\s*'([^']+)'")

# 自适应机制信号（整文件扫描，不限 build）：命中即列出；全无时输出明确「无适配」结论
ADAPTIVE = [
    (re.compile(r'\bGridRow\s*\('), 'GridRow 断点栅格'),
    (re.compile(r'\bGridCol\s*[\(\{:]'), 'GridCol 栅格列'),
    (re.compile(r'\bbreakpoints\s*\('), 'breakpoints 断点表'),
    (re.compile(r'\b(BreakpointSystem|BreakpointType|breakpointConstants)\b'), '断点系统'),
    (re.compile(r'\bonAreaChange\s*\('), 'onAreaChange 区域监听'),
    (re.compile(r'\bmediaquery\b|@ohos\.mediaquery'), 'mediaquery 媒体查询'),
    (re.compile(r'\.lanes\s*\('), 'lanes 列数'),
    (re.compile(r'\.(columnsTemplate|rowsTemplate)\s*\('), '栅格行列模板'),
    (re.compile(r'\bNavigationMode\b'), 'Navigation 模式切换'),
    (re.compile(r'\bSideBarContainer\s*\('), 'SideBarContainer 侧边栏'),
    (re.compile(r'\bconstraintSize\s*\('), 'constraintSize 约束尺寸'),
    (re.compile(r'\.(maxWidth|minWidth)\s*[\(\{]'), '最大/最小宽度约束'),
    (re.compile(r'\b(getWindowProperties|getDefaultDisplaySync|getMainWindow|on\(.windowSize|windowStageListener)\b'), '窗口尺寸监听'),
    (re.compile(r'\b\w*(bp|breakpoint|Breakpoint|width|Width)\w*\s*(===|!==|>=|<=|>|<)'), '断点/宽度条件'),
    (re.compile(r"(===|!==)\s*['\"](sm|md|lg|xl)['\"]"), '断点值比较'),
]

# 关键叶子采样：返回键/输入框不进 MAX_CHAIN 额度；标题栏组件下钻探测返回键
NAV_LEAF = re.compile(r'^\s*(SymbolGlyph|Image)\s*\(')
NAV_HINT = re.compile(r'chevron|arrow[_\-]?left|/back|[\'"]back|back\.png|[\'"]left', re.I)
INPUT_LEAF = re.compile(r'^\s*(Search|TextInput|TextField|TextArea)\s*\(')
TITLEBAR = re.compile(r'^\s*(NavHeaderBar|\w*(?:TitleBar|HeaderBar|NavBar|Navbar))\s*[\(\{]')
TABBAR_LIT = re.compile(r"""(?:\.tabBar\s*\(\s*|tabBar\s*:\s*)(['"])((?:(?!\1).)*)\1""")
SRC_LIT = re.compile(r"'([^'\n]{1,120})'|\"([^\"\n]{1,120})\"")

MAX_CHAIN = 60
MAX_TEXT = 30
MAX_RES = 15
MAX_ADAPT = 12


def brace_delta(line):
    return line.count('{') - line.count('}')


def block_end(lines, start):
    depth = 0
    for j in range(start, len(lines)):
        depth += brace_delta(lines[j])
        if depth <= 0 and j > start:
            return j
    return len(lines) - 1


def array_body(src, start_idx):
    depth = 0
    for i in range(start_idx, min(start_idx + 200000, len(src))):
        c = src[i]
        if c == '[':
            depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0:
                return src[start_idx + 1:i]
    return None


def top_count(body):
    if body is None:
        return None
    depth, parts, has = 0, 1, False
    for c in body:
        if c in '{[(':
            depth += 1
            has = True
        elif c in '}])':
            depth -= 1
        elif c == ',' and depth == 0:
            parts += 1
        elif not c.isspace():
            has = True
    return parts if has else 0


def find_array_def(src, name):
    for pat in (r'\b%s\s*:\s*[A-Za-z_<>\[\], =]{0,60}\[' % re.escape(name),
                r'\b(?:const|let)\s+%s\s*=\s*\[' % re.escape(name)):
        m = re.search(pat, src)
        if m:
            line_no = src[:m.start()].count('\n') + 1
            bracket = m.end() - 1  # 正则结尾即数组字面量的 '['，不能用 index（会命中 string[] 类型标注）
            return line_no, top_count(array_body(src, bracket))
    return None


def adaptive_scan(lines):
    """整文件扫描断点/宽度适配机制；返回 [(行号, 标签, 代码片段)]。"""
    hits, seen = [], set()
    for i, ln in enumerate(lines):
        for pat, tag in ADAPTIVE:
            m = pat.search(ln)
            if not m:
                continue
            key = (i + 1, tag)
            if key in seen:
                continue
            seen.add(key)
            snippet = ln.strip()[:80]
            hits.append((i + 1, tag, snippet))
            break  # 每行只记一条，避免同一行重复刷屏
    return hits[:MAX_ADAPT]


def titlebar_probe(name, imports, path):
    """标题栏组件是否含返回键：True/False/None(未知，需下钻)。
    可经相对 import 解析的组件扫描其源码；NavHeaderBar 未显式 import 时按公共
    标题栏默认带返回键处理。"""
    mod = imports.get(name)
    if mod and mod.startswith('.'):
        cand = os.path.normpath(os.path.join(os.path.dirname(path), mod))
        for ext in ('.ets', '/index.ets', ''):
            if os.path.isfile(cand + ext):
                try:
                    s = open(cand + ext, encoding='utf-8').read()
                except OSError:
                    return None
                return bool(re.search(r'chevron|arrow[_\-]?left|ico_back|[\'"]返回[\'"]', s, re.I))
        return None
    if name == 'NavHeaderBar':
        return True
    return None


def extract(path):
    try:
        src = open(path, encoding='utf-8').read()
    except OSError as e:
        return ['== %s 读取失败: %s' % (path, e)], None
    lines = src.split('\n')
    out = ['== %s  (%d 行)' % (path, len(lines))]
    info = {'file': path, 'base': os.path.basename(path),
            'shell': {'kind': 'unknown', 'line': None}, 'hosted': [], 'adaptive': [],
            'texts': [], 'foreach': [], 'leaves': [], 'tabLabels': [], 'srcTexts': [],
            'rootComp': None, 'titlebarHasBack': None}

    # 本地 import：符号 → 模块，相对路径尝试解析为文件供下钻
    imports = {}
    for i, ln in enumerate(lines[:80]):
        if not IMPORT.match(ln):
            continue
        mod = IMPORT.match(ln).group(1)
        m = IMPORT_SYMS.search(ln)
        syms = [s.strip().split(' as ')[-1] for s in (m.group(1).split(',') if m else [])]
        for s in syms:
            imports[s] = mod
    rel = [(s, m) for s, m in imports.items() if m.startswith('.')]
    if imports:
        out.append('  [本地 import 下钻]')
        for s, m in list(imports.items())[:8]:
            tip = ''
            if m.startswith('.'):
                cand = os.path.normpath(os.path.join(os.path.dirname(path), m))
                for ext in ('.ets', '/index.ets', ''):
                    if os.path.isfile(cand + ext):
                        tip = ' → ' + cand + ext
                        break
            out.append('    %-28s from %s%s' % (s, m, tip or (' → 工程内搜索: %s 定义' % s if not m.startswith('.') else '')))

    texts, foreachs, conds, res = [], [], [], set()
    emitted = 0
    i = 0
    in_chain = False
    build_roots = []  # (kind, root, 是否承载 Tabs, 行号)
    hosted = []       # TabContent 承载的内容组件名
    tc_pending = False
    while i < len(lines):
        ln = lines[i]
        is_build = bool(re.match(r'^\s*build\s*\(', ln))
        if is_build:
            start = i
        elif re.match(r'^\s*@\s*Builder\b', ln):
            start = i
            while start < len(lines) and '{' not in lines[start]:
                start += 1
            if start >= len(lines):
                i += 1
                continue
        else:
            i += 1
            continue
        end = block_end(lines, start)
        if not in_chain:
            out.append('  [build/@Builder 容器链]')
            in_chain = True
        out.append('  L%-5d %s' % (i + 1, ln.strip()[:90]))
        emitted += 1
        root_name = None
        root_comp = None
        block_tabs = False
        truncated = False
        for j in range(start, end + 1):
            row = lines[j]
            mc = CONTAINER.match(row)
            if mc:
                if mc.group(1) in ('Tabs', 'TabContent'):
                    block_tabs = True
                if mc.group(1) == 'TabContent':
                    tc_pending = True
                if is_build and root_name is None:
                    root_name = mc.group(1)
            mcomp = COMPONENT.match(row)
            if not mc and tc_pending and mcomp:
                nm = mcomp.group(0).strip()[:-1].strip()
                if nm and nm not in hosted:
                    hosted.append(nm)
                tc_pending = False
            if is_build and root_name is None and root_comp is None and mcomp:
                root_comp = mcomp.group(0).strip()[:-1].strip()
            rmatch = RES.search(row)
            is_back = bool(NAV_LEAF.match(row) and NAV_HINT.search(row))
            is_input = bool(INPUT_LEAF.match(row))
            if is_back or is_input:
                # 关键叶子进链但不占 MAX_CHAIN 额度
                out.append('  L%-5d   %s   [叶子:%s]' % (j + 1, row.strip()[:70], '返回' if is_back else '输入'))
                info['leaves'].append({'l': j + 1, 'kind': 'back' if is_back else 'input',
                                       'res': rmatch.group(1) if (is_back and rmatch) else None})
            elif not mc and TITLEBAR.match(row):
                nm = TITLEBAR.match(row).group(1)
                hb = titlebar_probe(nm, imports, path)
                if hb:
                    info['titlebarHasBack'] = True
                elif info['titlebarHasBack'] is None:
                    info['titlebarHasBack'] = hb
                mark = '含返回键' if hb else ('未检出返回键' if hb is False else '内部待下钻')
                out.append('  L%-5d   %s   [标题栏:%s]' % (j + 1, row.strip()[:70], mark))
                info['leaves'].append({'l': j + 1, 'kind': 'titlebar', 'hasBack': hb})
                emitted += 1
            elif not LEAF.match(row) and (mc or mcomp or ATTR.match(row)):
                if emitted < MAX_CHAIN:
                    out.append('  L%-5d   %s' % (j + 1, row.strip()[:90]))
                    emitted += 1
                elif not truncated:
                    out.append('    ...(链截断，按行号局部读取)')
                    truncated = True
            m = TEXT_LIT.search(row)
            if m:
                if len(texts) < MAX_TEXT:
                    texts.append((j + 1, m.group(2)[:40]))
                if len(info['texts']) < 200:
                    info['texts'].append({'l': j + 1, 't': m.group(2)[:120]})
            for m in FOREACH.finditer(row):
                foreachs.append((j + 1, m.group(1)))
            m = IFCOND.match(row)
            if m:
                conds.append((j + 1, (m.group(1) + '(' + m.group(2)).strip()[:90]))
            for m in RES.finditer(row):
                if len(res) < MAX_RES:
                    res.add(m.group(1))
        i = end + 1
        if is_build:
            if root_name:
                build_roots.append(('container', root_name, block_tabs, start + 1))
            elif root_comp:
                build_roots.append(('component', root_comp, block_tabs, start + 1))

    def shell_info():
        for kind, root, has_tabs, ln in build_roots:
            if kind == 'container' and root == 'NavDestination' and has_tabs:
                return ('host-tabs', 'L%d NavDestination 内承载 Tabs → tab 宿主页：各帧画页签（直板底部、宽屏按 SPEC 形态迁移），同一 compare 各帧外壳一致' % ln, ln)
        for kind, root, has_tabs, ln in build_roots:
            if kind == 'container' and root in ('Tabs', 'TabContent'):
                return ('tab-root', 'L%d build 根为 %s → tab 根页：各帧画页签（直板底部、宽屏按 SPEC 形态迁移），同一 compare 各帧外壳一致' % (ln, root), ln)
        for kind, root, has_tabs, ln in build_roots:
            if kind == 'container' and root == 'NavDestination':
                return ('push', 'L%d build 根为 NavDestination → 推入页：各帧不画宿主页签；但本页若同时出现在宿主页摘要的 TabContent 清单中，则作为 tab 内容展示的节各帧画页签（双身份以宿主承载为准）' % ln, ln)
        for kind, root, has_tabs, ln in build_roots:
            if kind == 'container' and root == 'Navigation':
                return ('nav-host', 'L%d build 根为 Navigation → 导航宿主页：结合是否承载 Tabs 判断页签有无' % ln, ln)
        for kind, root, has_tabs, ln in build_roots:
            if kind == 'component':
                return ('component-follow', 'L%d build 根为自定义组件 %s 调用 → 外壳随宿主组件：下钻核实；若宿主为 Tabs/TabContent 承载则各帧画页签' % (ln, root), ln)
        if build_roots:
            roots_txt = '/'.join('%s(L%d)' % (r, ln) for _, r, _, ln in build_roots)
            return ('container-follow', 'build 根为 %s（普通容器）→ 外壳随宿主：若被宿主页 TabContent 承载则等同 tab 根页（各帧画页签），否则按宿主承载关系核实；对照宿主页摘要的 TabContent 清单' % roots_txt, build_roots[0][3])
        return ('unknown', '未发现 build() 根容器 → 核实页面类型（内容组件/弹窗页）与宿主关系后再定外壳', None)

    skind, stext, sln = shell_info()
    info['shell'] = {'kind': skind, 'line': sln}
    for kind, root, has_tabs, ln in build_roots:
        if kind == 'component':
            info['rootComp'] = root
            break
    out.insert(1, '  [外壳判定|%s] %s' % (skind, stext))
    info['hosted'] = list(hosted)
    for m in TABBAR_LIT.finditer(src):
        lb = m.group(2).strip()
        if lb and lb not in info['tabLabels'] and len(info['tabLabels']) < 12:
            info['tabLabels'].append(lb)
    if hosted:
        disp = [(h[:-7] if h.endswith('Builder') else h) for h in hosted[:8]]
        out.insert(2, '  [TabContent 承载] ' + '、'.join(disp) + ' → 这些内容页等同 tab 根页：各帧画宿主页签（直板底部、宽屏按 SPEC 形态迁移）；清单成员即使自带 NavDestination 也以本承载为准')

    if texts:
        out.append('  [文案 Text]')
        for ln_no, t in texts:
            out.append('    L%-5d %s' % (ln_no, t))
    if foreachs:
        out.append('  [ForEach 数据源]')
        for ln_no, name in foreachs:
            base = name.split('.')[-1]
            d = find_array_def(src, base)
            info['foreach'].append({'l': ln_no, 'src': name, 'count': d[1] if d else None})
            if d:
                out.append('    L%-5d ForEach(%s) → 本文件 L%d 定义，顶层条目 %s' % (ln_no, name, d[0], d[1]))
            elif base in imports:
                out.append('    L%-5d ForEach(%s) → 定义不在本文件，import 自 %s（工程内搜索后局部读取）' % (ln_no, name, imports[base]))
            else:
                out.append('    L%-5d ForEach(%s) → 定义不在本文件（VM/入参），沿赋值来源下钻' % (ln_no, name))
    if conds:
        out.append('  [条件/断点分支]')
        for ln_no, c in conds[:12]:
            out.append('    L%-5d %s' % (ln_no, c))
    adapt = adaptive_scan(lines)
    info['adaptive'] = [{'l': l, 'tag': t, 'snippet': s} for l, t, s in adapt]
    out.append('  [自适应现状]')
    if adapt:
        for ln_no, tag, snippet in adapt:
            out.append('    L%-5d %s: %s' % (ln_no, tag, snippet))
        if len(adapt) >= MAX_ADAPT:
            out.append('    ...(其余命中略)')
        out.append('    → 已有自适应机制：宽屏帧现状以这些分支/组件在目标形态下的实际行为为准，差异按 hifi-html.md 规则 18 声明')
    else:
        out.append('    → 未发现断点/宽度适配机制：宽屏现状 = 源码布局按目标画布直接铺满，无任何自动适配；宽屏帧不得自造限宽/居中/分栏/lanes，除非方案明确背书（hifi-html.md 规则 17/18）')
    if info['tabLabels']:
        out.append('  [宿主页签文案] ' + '、'.join(info['tabLabels']) + ' → 供推入页「不画宿主页签」静态断言与各帧页签绘制取文案')
    if res:
        out.append('  [资源引用] ' + '  '.join(sorted(res)))
    seen_lit = set()
    for m in SRC_LIT.finditer(src):
        v = (m.group(1) or m.group(2) or '').strip()
        if v and len(v) <= 120 and v not in seen_lit:
            seen_lit.add(v)
            if len(seen_lit) >= 800:
                break
    info['srcTexts'] = sorted(seen_lit)
    return out, info


def main():
    args = sys.argv[1:]
    json_path = None
    if '--json' in args:
        i = args.index('--json')
        if i + 1 < len(args) and not args[i + 1].startswith('--'):
            json_path = args[i + 1]
            del args[i:i + 2]
        else:
            del args[i]
    print('注: Column/Row 未显式 .alignItems 时交叉轴默认居中（ArkUI 平台语义，源码不出现）')
    pages = []
    for p in args:
        rows, inf = extract(p)
        for row in rows:
            print(row)
        if inf is not None:
            pages.append(inf)
    if json_path and pages:
        hosted_names = set()
        for inf in pages:
            for h in inf['hosted']:
                hosted_names.add(h)
                hosted_names.add(h[:-7] if h.endswith('Builder') else h)
        for inf in pages:
            rc = inf.get('rootComp')
            if rc and rc in hosted_names:
                inf['shell'] = dict(inf['shell'], kind='hosted')
        host_tabs = []
        for inf in pages:
            for lb in inf['tabLabels']:
                if lb not in host_tabs:
                    host_tabs.append(lb)
        try:
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump({'hostTabs': host_tabs, 'pages': pages}, f, ensure_ascii=False, indent=1)
            hosted_pages = [i['base'] for i in pages if i['shell']['kind'] == 'hosted']
            extra = '；承载页（等同 tab 根页）: ' + '、'.join(hosted_pages) if hosted_pages else ''
            print('== 结构化事实已落盘 %s（%d 页；宿主页签文案: %s%s）'
                  % (json_path, len(pages), '、'.join(host_tabs) or '无', extra))
        except OSError as e:
            print('== 结构化事实落盘失败 %s: %s' % (json_path, e))


main()

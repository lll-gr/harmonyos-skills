---
name: harmonyos-ascf-location
description: |-
  Sub-skill：ASCF 定位与地图能力编排（位置权限、has.authorize、has.getLocation、has.getFuzzyLocation、has.startLocationUpdate、has.startLocationUpdateBackground、has.onLocationChange、has.offLocationChange、has.stopLocationUpdate、has.openLocation、has.chooseLocation、map 组件、has.createMapContext、MapContext 常用方法）。
  触发后先判断用户要的是精准单次定位、模糊定位、前台持续定位、后台持续定位、打开位置、地图选点还是地图交互；所有结论以本包 reference/获取位置信息.md、reference/位置权限声明.md、reference/位置.md、reference/地图.md、reference/地图-4.md 为准。
  仅由 harmonyos-ascf-knowledge 在定位/地图专题路由加载；只整理用户工程代码与说明，不修改 reference 原文。
---

# Skill: harmonyos-ascf-location

**Sub-skill of `harmonyos-ascf-knowledge`。** 由主技能在命中 ASCF 定位或地图专题后加载本文件。

面向 **ASCF 元服务**中的定位、选点、打开地图和 `map` 组件交互。执行时优先做 **场景分流 -> 权限与前置检查 -> 代码续写 -> 验收**；API 参数、权限要求、坐标规则与地图准备工作均以 `reference/` 原文为准。

## 事实来源（必读）

路径相对于 **`skills/harmonyos-ascf-knowledge/`** 根目录。

| 主题 | 文件 |
|------|------|
| 定位基本机制、授权前提、示例调用 | `reference/获取位置信息.md` |
| `module.json5` 位置权限声明模板与常见错误 | `reference/位置权限声明.md` |
| `has.getLocation`、`has.getFuzzyLocation`、`has.startLocationUpdate`、`has.openLocation`、`has.chooseLocation` 等 | `reference/位置.md` |
| 地图服务开通、签名与调试/发布准备 | `reference/地图.md` |
| `has.createMapContext` 与 `MapContext` 常用方法 | `reference/地图-4.md` |
| 事件绑定写法与 Page 方法定义 | `reference/常用事件使用方式.md` |
| 按钮点击事件示例 | `reference/button.md` |

## 第零步：先判断用户是哪一类需求

先把需求归到最接近的一类，再决定权限、scope 和 API：

| 用户目标 | 首选能力 |
|------|------|
| 获取当前精确经纬度、打卡、导航、附近精确服务 | `has.getLocation` |
| 获取城市级/粗略位置、区域推荐 | `has.getFuzzyLocation` |
| 页面存活期间持续获取位置变化 | `has.startLocationUpdate` + `has.onLocationChange` |
| 明确要求后台持续定位 | `has.startLocationUpdateBackground` + `has.onLocationChange` |
| 打开地图展示一个点 | `has.openLocation` |
| 让用户从地图选择位置 | `has.chooseLocation` |
| 操作 `map` 组件、控制中心点/缩放/marker/轨迹 | `has.createMapContext` + `MapContext` 方法 |

若用户要的是泛 HarmonyOS / OpenHarmony 原生定位，而不是 ASCF `has.*` / `map` 组件链路，不应套用本子技能的实现细节。

## 第一步：前置检查

在改业务代码前，先做下面这些检查。

1. **权限声明**：检查目标模块 `module.json5` 是否已有 `requestPermissions`，应在原有配置上追加，不覆盖其它权限。
2. **Ability 名称**：`usedScene.abilities` 要写项目里的真实 Ability 名称；用户未提供时可先用 `EntryAbility` 作为示例，并明确提醒替换。
3. **权限最小化**：
   - 只要模糊位置：`ohos.permission.APPROXIMATELY_LOCATION`
   - 需要精准位置：同时申请 `ohos.permission.APPROXIMATELY_LOCATION` 和 `ohos.permission.LOCATION`
4. **授权顺序**：必须先声明权限，再通过 `has.authorize` 申请对应 scope，成功后才能调用定位 API。
5. **后台定位**：只有在用户明确要求后台持续定位时，才进入后台定位方案；此时除授权外，还要在 `module.json5` 中声明 `backgroundModes: ["location"]`。
6. **地图准备**：只要涉及 `map` 组件、`has.openLocation`、`has.chooseLocation` 或 `MapContext`，都要先确认已按 `reference/地图.md` 开通地图服务、完成签名，并在调试/发布阶段使用重新申请后的 Profile。
7. **页面交互语法**：若用户是“点按钮获取定位/打开地图/选点”，先检查页面 `.hxml` 与 `.js` 是否配套：
   - 事件绑定优先按本地 reference 检查 `bindtap="handler"`
   - 再检查 `Page({ ... })` 中是否存在同名方法
   - 不要在 ASCF 页面里先入为主改成 DOM 风格的 `onclick`

## 第二步：权限、scope、API 的对应关系

严格按下表选型，不混用。

| 业务目标 | 系统权限 | 授权 scope | API | 关键备注 |
|------|------|------|------|------|
| 精准单次定位 | `APPROXIMATELY_LOCATION` + `LOCATION` | `scope.userLocation` | `has.getLocation` | `type` 可选 `wgs84`/`gcj02` |
| 模糊单次定位 | `APPROXIMATELY_LOCATION` | `scope.userFuzzyLocation` | `has.getFuzzyLocation` | 适合城市级场景 |
| 前台持续定位 | `APPROXIMATELY_LOCATION` + `LOCATION` | `scope.userFuzzyLocation` | `has.startLocationUpdate` | 结束时要 `offLocationChange` + `stopLocationUpdate` |
| 后台持续定位 | `APPROXIMATELY_LOCATION` + `LOCATION` | `scope.userFuzzyLocation` | `has.startLocationUpdateBackground` | 仅用户明确要求时启用 |
| 打开地图点位 | `APPROXIMATELY_LOCATION` + `LOCATION` | 视前一步而定 | `has.openLocation` | 中国大陆/港澳优先 `gcj02` |
| 地图选点 | `APPROXIMATELY_LOCATION` + `LOCATION` | 视前一步而定 | `has.chooseLocation` | 处理 `latitude`/`longitude`/`name`/`address` |

## 第三步：坐标规则

坐标系不要凭感觉选。

1. **原始经纬度、通用 GPS、后端存储**：优先 `wgs84`。
2. **中国大陆、香港、澳门地图展示、打开位置、地图选点**：优先 `gcj02`。
3. **持续定位默认结果衔接地图**：`reference/位置.md` 中 `has.startLocationUpdate`、`has.startLocationUpdateBackground` 默认结果更适合直接给 `has.openLocation` 使用。
4. **`MapContext.getCenterLocation`**：返回的是 `gcj02` 坐标。

## 第四步：代码续写工作流

### A. 单次定位

1. 检查并补齐 `module.json5` 权限。
2. 如项目使用资源化权限说明，补齐 `string.json` 并在 `reason` 中引用。
3. 若入口是按钮点击，先核对 HXML 事件绑定名与 JS `Page({ ... })` 方法名一致，再在目标页面或方法里先写 `has.authorize`。
4. 授权成功回调里调用 `has.getLocation` 或 `has.getFuzzyLocation`。
5. 在 `success` 中提取业务真正需要的字段。
6. 在 `fail`、`complete` 中补错误与收尾处理。

### B. 持续定位

1. 先完成权限与授权。
2. 调用 `has.startLocationUpdate` 或 `has.startLocationUpdateBackground`。
3. 用 `has.onLocationChange` 监听结果。
4. 页面销毁、业务结束或退出场景时，必须调用 `has.offLocationChange` 和 `has.stopLocationUpdate`。
5. 不要默认加后台定位；只有用户明确要后台定位时才启用。

### C. 打开位置与选点

1. `has.openLocation` 适合展示固定点位；如果坐标用于中国区地图展示，优先 `gcj02`。
2. `has.chooseLocation` 适合让用户选地址；续写代码时至少处理 `latitude`、`longitude`、`name`、`address`。
3. 若用户同时需要“先取当前位置再打开地图/默认到当前点选点”，先完成前面的定位授权链路，再串联打开地图或选点。

### D. `map` 组件与 `MapContext`

1. 先读 `reference/地图.md`，确认用户需求是组件属性还是上下文方法。
2. 组件属性、是否展示定位点、marker/polyline 等声明式配置，优先从 `地图.md` 取依据。
3. 编程式控制地图时，再读 `reference/地图-4.md`，只选择当前场景需要的方法：
   - 读中心点/视野：`getCenterLocation`、`getRegion`
   - 控制视角：`moveToLocation`、`includePoints`、`setCenterOffset`
   - marker 相关：`addMarkers`、`removeMarkers`、`translateMarker`
   - 轨迹或动画：`moveAlong`
4. 不要把整套 `MapContext` API 一次性塞给用户；只输出与当前任务直接相关的方法。

## 第五步：输出要求

1. 所有结论都要能回指到本文件列出的 `reference/*.md`。
2. 不臆造权限、scope、返回字段、错误码、坐标规则或地图准备步骤。
3. 代码续写时遵循用户现有代码风格；如果用户没给代码，再提供可插入的最小片段。
4. 若前置未满足，只先给缺口检查项和要补的配置，不直接假设可以运行。
5. 不修改 `reference/` 原文；只整理或修改用户工程代码、配置和技能文档。
6. 若报错是 `getLocation is not defined`、`chooseLocation is not defined` 这类运行时错误，优先按“事件绑定名 -> Page 方法定义 -> API 调用链”顺序排查，不要跳过 HXML/JS 对应关系直接下结论。

## 第六步：收尾验收

回复前至少自检下面这些点：

- [ ] 权限选择与业务目标匹配，没有把精准定位误写成只申请 `LOCATION`
- [ ] `module.json5` 是追加配置，不是覆盖原有权限
- [ ] `usedScene.abilities` 使用了真实 Ability 名称或已明确提醒替换
- [ ] 若入口是页面点击，已核对 `.hxml` 事件绑定名与 `.js` `Page({ ... })` 方法名一致
- [ ] 没有把 ASCF 页面事件误写成 DOM 风格 `onclick`
- [ ] 已先授权，再调用定位 API
- [ ] 授权失败后没有继续调用定位 API
- [ ] 持续定位场景补了 `offLocationChange` 和 `stopLocationUpdate`
- [ ] 后台定位只有在用户明确要求时才启用，并补了 `backgroundModes`
- [ ] 地图展示或选点场景使用了正确坐标系
- [ ] 收尾列出本次修改了哪些文件；若未改代码，也要明确说明

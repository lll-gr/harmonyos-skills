---
name: harmonyos-atomic-location
# 触发条件要覆盖用户真实说法：位置权限、定位、当前位置、经纬度、LocationKit、geoLocationManager、module.json5、PermissionUtil、aboutToAppear、代码续写。
description: >-
  当用户在 HarmonyOS / OpenHarmony / ArkTS / ArkUI 项目中要求申请位置权限、声明定位权限、
  获取当前位置/经纬度/当前城市、补全 getCurrentLocation 代码、添加或复用 PermissionUtil.ets、
  修改 module.json5 requestPermissions，或要求在首页/页面入口如 aboutToAppear 中触发定位时使用。
  本 skill 可独立处理通用 HarmonyOS 定位代码续写；也可作为 ASCF/元服务父 skill 的位置专题子技能被 Read 调用。
  被父 skill 调用时，本 skill 只负责位置权限、授权申请、定位 API 与代码续写，父 skill 负责 ASCF 知识库依据、路由和最终回答编排。
---

# HarmonyOS 位置权限申请与获取当前位置代码续写

## 目标

帮助用户在 HarmonyOS / OpenHarmony / ArkTS 项目中完成以下任务：

1. 在 `module.json5` 中声明位置权限。
2. 新增或复用位置权限申请工具类，如 `PermissionUtil.ets`。
3. 在目标页面或首页入口续写 `getMyLocation()` / `getCurrentLocation()` 相关代码。
4. 在合适生命周期中触发定位，例如 `aboutToAppear()`。
5. 给出必要中文说明、日志提示、验证方式和风险提醒，避免只贴代码不解释。

## 与父 skill 的集成约定

本 skill 可以独立触发，也可以被父 skill 作为“位置权限与获取当前位置专题”调用。

### 目录与调用名

推荐目录名与调用路径保持一致：

```text
skills/harmonyos-atomic-location/SKILL.md
```

父 skill 中应使用：

```text
Read harmonyos-atomic-location/SKILL.md
```

如果父 skill 仍写成 `harmonyos-location-current-position/SKILL.md`，需要二选一处理：

1. 将父 skill 路由路径改成 `harmonyos-atomic-location/SKILL.md`；或
2. 将本 skill 所在目录同步改名为 `harmonyos-location-current-position`，并保持 `SKILL.md` 中 `name` 与目录命名策略一致。

不建议父 skill 使用一个名称、子 skill 使用另一个名称，否则模型在路由时容易读错技能包。

### 被父 skill 调用时的边界

当本 skill 被 ASCF / 元服务父 skill 调用时：

- 本 skill 负责：位置权限声明、权限申请、`PermissionUtil.ets`、`getCurrentLocation()`、页面入口触发、定位失败排查。
- 父 skill 负责：ASCF 专属知识库检索、引用路径、与 ASCF 规范相关的最终结论。
- 不要在本 skill 中编造 ASCF 专属规则；若需要 ASCF 规范依据，应返回父 skill 继续读取其 `reference/*.md`。
- 输出时可提供“回传给父 skill 的摘要”，方便父 skill 合并最终回答。

## 适用场景

用户可能不会直接说“位置服务”。只要出现下面任一需求，都应使用本 skill：

- “申请定位权限”“获取当前位置”“获取经纬度”“定位当前城市”
- “补全 HarmonyOS 定位代码”“ArkTS 获取位置”“LocationKit 怎么用”
- “帮我改 module.json5 权限”“requestPermissions 怎么写”
- “首页打开时定位”“页面进入时定位”“aboutToAppear 里调用定位”
- “添加 PermissionUtil.ets”“用户拒绝权限后如何再次申请”
- “ASCF 元服务里要获取当前位置”“ascf 项目怎么申请定位权限”

## 不适用或谨慎触发场景

以下场景不要仅因为出现“位置”两个字就触发本 skill：

- 用户只是问 UI 元素的位置、布局位置、组件摆放位置。
- 用户只是问地图组件展示、路线规划、POI 搜索，但没有涉及当前位置或定位权限。
- 用户只是问隐私合规文案，不需要代码续写；可只给权限使用理由建议。
- 用户明确要求后台持续定位时，不要直接套用单次定位模板，应先说明后台定位权限、长时任务和审核风险。

## 先判断用户项目类型

在续写代码前，先观察用户给出的工程、文件片段或已有 import 风格：

- 如果项目使用 `@kit.AbilityKit`、`@kit.BasicServicesKit`、`@kit.LocationKit`，优先延续 `@kit.*` 风格。
- 如果项目已有 `@ohos.geoLocationManager`，可以延续旧风格，但应提醒用户优先以项目当前 SDK 与官方最新文档为准。
- 不要混用两套 import 风格，除非用户项目本来就是混用且必须兼容。
- 如果用户贴出了 `module.json5` 中的 ability 名称，以用户项目实际名称为准，不要默认写死 `FormAbility`。

## 核心工作流

### 1. 定位需要修改的文件

优先检查或让用户提供以下文件：

- `entry/src/main/module.json5` 或目标模块下的 `module.json5`
- 首页或目标页面 `.ets` 文件，例如 `Index.ets`、`Home.ets`、`MainPage.ets`
- 项目是否已有权限工具类，例如 `PermissionUtil.ets`

如果用户要求“直接给代码”，则直接输出可复制代码；如果用户要求“代码续写/修改项目”，则按现有结构补丁式修改。

### 2. 修改 `module.json5` 权限声明

必须声明用户授权权限。常用组合：

- 仅模糊定位：`ohos.permission.APPROXIMATELY_LOCATION`
- 精准定位：同时申请 `ohos.permission.APPROXIMATELY_LOCATION` 和 `ohos.permission.LOCATION`
- 后台定位：`ohos.permission.LOCATION_IN_BACKGROUND` 或 LOCATION 类型长时任务。后台定位不要默认添加，除非用户明确说明后台仍需定位。

`reason` 和 `usedScene` 对 user_grant 权限是关键字段。不要保留“需要替换权限使用理由”这类占位内容，必须替换成业务化理由。

`usedScene.abilities` 不要盲目写 `FormAbility`。应根据实际 `module.json5` 中的 ability 名称填写，例如 `EntryAbility`。只有用户文档或项目确实使用 `FormAbility` 时才写 `FormAbility`。

详细配置模板见：`references/01_module_json5_permission.md`。

### 3. 新增或复用 `PermissionUtil.ets`

如果项目没有统一权限工具类，可新增 `PermissionUtil.ets`。推荐位置：

```text
entry/src/main/ets/utils/PermissionUtil.ets
```

若项目已有 `common/`、`utils/`、`util/`、`foundation/` 等目录，应遵循现有目录结构，不强行新建不同风格目录。

权限申请逻辑应包含：

1. 获取应用 `accessTokenId`。
2. 调用 `checkAccessToken()` 检查权限是否已授予。
3. 未授予时调用 `requestPermissionsFromUser()` 向用户申请。
4. 用户拒绝后，可按场景调用 `requestPermissionOnSetting()` 引导到设置页二次授权。

工具类模板见：`references/02_permission_util.md`。

### 4. 编写页面侧获取当前位置代码

页面侧代码一般包含：

1. 获取 `UIAbilityContext`：
   `this.getUIContext().getHostContext() as common.UIAbilityContext`
2. 调用 `PermissionUtil.checkPermissions()` 申请权限。
3. 构造 `geoLocationManager.CurrentLocationRequest`。
4. 调用 `geoLocationManager.getCurrentLocation(requestInfo)`。
5. 打印成功日志：`currentLocation success`，并输出 latitude、longitude。
6. 捕获错误并打印错误码/错误信息。

单次定位优先用于查看当前位置、签到、推荐服务等场景。持续定位用于导航、运动轨迹、出行类场景，必须在不需要时调用 `off()` 停止订阅，避免高功耗。

页面代码模板见：`references/03_page_get_location.md`。

### 5. 在首页入口或生命周期中触发

如果用户要求“首页入口触发”，可在页面组件中添加：

```typescript
async aboutToAppear(): Promise<void> {
  await this.getMyLocation();
}
```

如果用户项目中 `aboutToAppear()` 已存在，不要覆盖原逻辑，应合并调用。

如果不希望阻塞页面初始化，可以使用：

```typescript
aboutToAppear(): void {
  this.getMyLocation();
}
```

并在 `getMyLocation()` 内部做好异常捕获。

## 代码续写原则

- 尽量保留用户原有业务逻辑、组件结构、状态变量、点击事件和生命周期方法。
- 只改与位置权限和定位直接相关的代码。
- 不要把 demo 中的 `FormAbility`、权限理由、路径、日志工具类原样硬塞到用户项目。
- 如果用户没有说明是否需要精准定位，默认按“获取当前位置经纬度”使用精准定位组合：`LOCATION + APPROXIMATELY_LOCATION`，但要说明如果只需要城市级位置，可只申请模糊定位。
- 如果用户只需要当前城市，并且项目已经集成 MapKit，可参考逆地理编码模板；否则不要默认增加 MapKit 依赖。
- 后台定位具有更高敏感性和审核风险，除非用户明确要求，不主动添加。
- 所有中文说明都应面向实际开发者，直接说清楚改哪里、为什么改、怎么验证。

## 回答用户时的常见输出结构

回答用户时优先使用以下结构：

```markdown
## 修改点
1. `module.json5`：新增位置权限声明。
2. `PermissionUtil.ets`：新增权限检查与申请工具。
3. `目标页面.ets`：新增 `getMyLocation()` 并在入口触发。

## 代码
[按文件分块给出代码]

## 验证方式
- 运行后首次进入页面会弹出位置授权。
- 授权成功后日志中应出现 `currentLocation success`。
- 可检查 latitude / longitude 是否有值。

## 注意事项
- 设备位置开关需要开启。
- 模拟器/真机定位能力可能不同。
- 后台定位不要默认申请。
```

## 被父 skill 调用时的回传结构

如果本 skill 是被 ASCF / 元服务父 skill 调用，建议返回给父 skill 的内容包含：

```markdown
## 位置专题处理结果
- 需要修改的文件：`module.json5`、`PermissionUtil.ets`、目标页面 `.ets`
- 权限组合：`APPROXIMATELY_LOCATION` + `LOCATION`，或用户指定的权限组合
- 是否涉及后台定位：否 / 是，若是需父 skill 继续补充 ASCF 或审核相关依据
- 是否需要 MapKit：仅当前城市/逆地理编码场景需要
- 需要父 skill 补充的内容：ASCF 专属规范依据、最终引用路径、与其它专项流程的合并说明
```

## 质量检查

最终输出前检查：

- `module.json5` 是否包含正确的 `requestPermissions`。
- `reason` 是否已替换为真实中文理由。
- `usedScene.abilities` 是否匹配项目实际 Ability。
- 页面代码是否已导入 `common`、`geoLocationManager`、`PermissionUtil`。
- `getCurrentLocation()` 是否在权限通过后才调用。
- 是否捕获异常并输出可排查日志。
- 是否提醒用户打开系统位置开关。
- 是否没有默认添加后台定位权限。
- 若由父 skill 调用，是否没有越权输出父 skill 专属知识库结论。

## 参考资料

- `references/01_module_json5_permission.md`：权限类型与 `module.json5` 配置模板。
- `references/02_permission_util.md`：`PermissionUtil.ets` 权限工具类模板。
- `references/03_page_get_location.md`：页面侧获取当前位置代码模板。
- `references/04_location_api_notes.md`：定位接口选择、功耗和常见问题。

## 版本与官方文档提醒

位置权限、API 名称、后台定位、长时任务和审核要求可能随 SDK 版本变化。回答用户时应提醒：具体权限说明、后台定位和长时任务规则以 HarmonyOS 官方最新文档和用户当前 SDK 为准。

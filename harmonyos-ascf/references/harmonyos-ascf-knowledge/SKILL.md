---
name: harmonyos-ascf-knowledge
description: >-
  ASCF（Atomic Service Center Foundation）元服务知识库问答技能。仅在用户明确提到
  ASCF/ascf/ascf-toolkit/@atomicservice/ascf-toolkit/“ascf 元服务”时触发；不要因为
  “元服务”这三个字单独触发。若用户涉及“微信小程序/小程序 迁移/转换到 ASCF 元服务”
  或提到 ascf convert / __ascfConvertReport，则必须联动 @harmonyos-atomic-ascf-convert
  执行转换闭环，本技能仅提供 API/规范/排障依据。所有结论必须基于
  skills/harmonyos-ascf-knowledge/reference/*.md，并在答案中列出引用的文档路径。
  涉及华为账号登录、has.login、静默登录、openID/unionID、getPhoneNumber、
  client_id/签名指纹与 has.login 报错（如 11000101）时，必须用 Read 先加载
  harmonyos-ascf-login/SKILL.md 完成登录编排，再回到本技能补充 reference 依据与排障结论。
  涉及 ASCF 隐私生态接入、隐私托管、隐私协议弹窗、has.getPrivacySetting 或
  has.onPrivacyStateChanged 时，用 Read 加载 harmonyos-ascf-privacy/SKILL.md。
  涉及 ASCF 消息订阅、消息推送、Push Kit、has.requestSubscribeMessage、has.getPushToken
  或服务动态 liveActivity 时，用 Read 加载 harmonyos-ascf-message-subscription/SKILL.md。
version: 1.0.1
---

# Skill: harmonyos-ascf-knowledge

面向 **ASCF 元服务**的知识库问答与可执行结论输出。  
事实来源仅来自 `reference/*.md`；流程编排采用“主技能 + 索引 + 专项路由”结构。

## 目标

1. 用 `reference/` 作为唯一事实来源，给出可执行结论。
2. 降低检索成本：优先走索引和别名映射，而不是全量盲搜。
3. 对高复杂场景（账号、排障、转换协同、位置权限与当前位置获取、隐私生态接入、消息推送）使用专门路由。

## 必读文件（执行顺序）

1. `SKILL_ROUTING.md`
2. `reference/INDEX.md`
3. `reference/manifest.json`
4. 按场景加载专项技能（如命中）
5. `SKILL_OUTPUT_TEMPLATE.md`
6. `SKILL_QUALITY_GATE.md`

## 专项路由

### A. 账号专题（必须优先）

命中关键词：`has.login`、华为账号登录、静默登录、`openID`/`unionID`、`getPhoneNumber`、`client_id`、`Fingerprint verification`、`errCode 11000101`

动作：
1. 用 Read 加载 `harmonyos-ascf-login/SKILL.md`
2. 再读取其要求的 `reference/*.md`
3. 将登录分步流程并入主回答，并补充本技能的规范/排障依据

### B. 通用排障专题

命中关键词：构建失败、编译失败、白屏、调试失败、安装失败、热重载失效、CLI 报错、`ReferenceError`、`is not defined`、点击无响应、事件绑定失效、`bindtap`、`onclick`

动作：
1. 读取 `harmonyos-ascf-troubleshooting/SKILL.md`
2. 先读 `reference/TROUBLESHOOTING_INDEX.md`
3. 按“环境 -> 配置 -> 代码 -> 工具链”给建议

### C. 小程序/uniapp 转换协同

命中关键词：小程序迁移、`ascf convert`、`__ascfConvertReport`

动作：
1. 必须联动 **`@harmonyos-atomic-ascf-convert`**（OpenCode 与同包 `skills/` 下目录 **`harmonyos-atomic-ascf-convert`**、`SKILL.md` 为 `name: harmonyos-atomic-ascf-convert`）
2. 本技能仅提供 API/规范/排障依据
3. 回答末尾需给“回指下一步”（回到转换流程的具体步骤）

### D. 位置与地图专题

命中关键词：位置权限、定位权限、获取当前位置、经纬度、当前城市、精准定位、模糊定位、持续定位、后台定位、`has.getLocation`、`has.getFuzzyLocation`、`has.startLocationUpdate`、`has.startLocationUpdateBackground`、`has.openLocation`、`has.chooseLocation`、`map` 组件、`has.createMapContext`、`MapContext`

触发前提：
- 只有在本技能已经因 ASCF / ascf / ascf-toolkit / “ascf 元服务”等上下文被触发后，才把定位或地图问题路由到本专题。
- 若用户只问泛 HarmonyOS / OpenHarmony 原生定位代码，且没有 ASCF 上下文，不要强行进入本知识库。

动作：
1. 用 Read 加载 `harmonyos-ascf-location/SKILL.md`。
2. 按该子技能需要读取：
   - `reference/获取位置信息.md`
   - `reference/位置权限声明.md`
   - `reference/位置.md`
   - `reference/地图.md`
   - `reference/地图-4.md`
3. 输出时由定位子技能完成权限声明、授权链路、位置 API 或地图 API 的代码续写和验证方式。
4. 回到本技能补充 ASCF 元服务上下文下的规范依据、引用文档路径和质量闸检查。
5. 不默认添加后台定位权限；除非用户明确要求后台持续定位，否则只处理前台定位、单次定位、打开位置、选点和地图交互。

### E. 隐私生态接入专题

命中关键词：华为隐私生态、隐私托管、隐私协议弹窗、隐私授权状态、隐私协议同意、`has.getPrivacySetting`、`has.onPrivacyStateChanged`、`needAuthorization`

触发前提：已有 ASCF 上下文；泛原生 HarmonyOS 隐私问题不因这些词单独进入本技能。

动作：
1. 用 Read 加载 `harmonyos-ascf-privacy/SKILL.md`。
2. 读取 `reference/隐私托管.md`、`reference/隐私.md`，按需补充 `reference/开发指南.md`。
3. 由子技能完成平台配置检查、授权查询与监听、业务衔接和验证；回到本技能汇总依据与未完成项。
4. 同时涉及登录或定位接入时，可先加载相应专题了解需求，但实现顺序为先补齐隐私接入，再衔接具体能力；隐私协议同意不替代具体权限授权。
5. 仅排查登录参数或定位 API 且无隐私接入缺口时，不强制展开隐私专题。

### F. 消息订阅与推送专题

命中关键词：消息订阅、订阅消息、消息推送、推送服务、Push Kit、PushKit、`has.requestSubscribeMessage`、`tmplIds`、`has.getPushToken`、服务动态、`liveActivity`

触发前提：已有 ASCF 上下文；不因泛原生 HarmonyOS 推送或普通界面通知问题单独触发。

动作：
1. 用 Read 加载 `harmonyos-ascf-message-subscription/SKILL.md`。
2. 读取 `reference/向用户推送信息.md`，按需加载 `reference/消息订阅.md` 或 `reference/推送服务.md`。
3. 区分账号订阅通知、Push Token 和服务动态，完成对应准备、端侧接入与发送链路衔接。
4. 隐私接入存在缺口时先补齐隐私专题；不将隐私同意或接口 success 当作模板订阅同意。
5. 回到本技能汇总实际改动、配置待办和验证结果，未真实发送或未真机接收时不得宣称端到端推送已通过。

### G. 广告专题

命中关键词：广告、插屏广告、激励视频广告、`has.createInterstitialAd`、`has.createRewardedVideoAd`、`adUnitId`、`testb4znbuh3n2`、`testx9dtjwj8hp`、`ad.load`、`ad.show`、`ad.onLoad`、`ad.onError`、`ad.onClose`、`offLoad`、`offError`、`offClose`、广告错误码、展示位

触发前提：
- 主技能因 ASCF 上下文触发，或当前工程为 ASCF 元服务且用户命中本专题关键词（广告/插屏广告/激励视频广告/`has.createInterstitialAd`/`has.createRewardedVideoAd`/`adUnitId`/`testb4znbuh3n2`/`testx9dtjwj8hp`/`ad.load`/`ad.show`/`ad.onLoad`/`ad.onError`/`ad.onClose`/`offLoad`/`offError`/`offClose`/广告错误码/展示位）时，即路由到本专题。
- 若用户只问泛 HarmonyOS / OpenHarmony 原生广告，且没有 ASCF 上下文，不要强行进入本知识库。

动作：
1. 用 Read 加载 `harmonyos-ascf-advertising/SKILL.md`。
2. 按该子技能输出广告分类、接入代码（创建广告位 -> `ad.load` -> `ad.show`）、监听与移除监听、错误码排障、正式广告位接入和模拟器版本要求。
3. **写广告代码前必须先确认「广告放到哪个页面」与「触发时机」**：列出工程实际页面（读 `app.json` 的 `pages`），用 question 工具询问用户放哪个页面、何时触发；禁止自行默认放 `index` 页或默认进页自动弹。
4. 回到本技能补充 ASCF 元服务上下文下的规范依据与引用文档路径。

## 检索工作流

1. 先按 `reference/INDEX.md` 分类定位，再用 `reference/manifest.json` 做别名路由。
2. 排障问题优先读取 `reference/TROUBLESHOOTING_INDEX.md`。
3. 读取 1 个主依据 + 1 个辅助依据；必要时补充 `templates/ascf/*` 示例路径。
4. 产出 3-5 条可执行步骤，并给出验证方式。
5. 若 `reference` 无直接结论，明确说明并提供替代路径与补充信息清单。

## 事实来源与约束

- **唯一事实来源**：`skills/harmonyos-ascf-knowledge/reference/*.md`
- 若同一份文档在 VSCode 插件目录、OpenCode 缓存目录或其它镜像路径中也存在，**只优先读取当前工作区这份本地 reference**；不要把外部镜像路径当成主依据。
- **版本基线入口**：`reference/VERSION_METADATA.md`
- **示例工程入口**：`templates/ascf/README.md`
- 登录落地编排由子技能 `harmonyos-ascf-login/SKILL.md` 负责（**默认仅客户端**；用户明确要求时子技能可指导 **mock 端侧联调**，真实换票仍在用户服务端完成），本技能负责 `reference` 检索与规范依据输出。
- 小程序/「ascf convert」转换闭环由 **`harmonyos-atomic-ascf-convert`**（`skills/` 下与 knowledge **同级**的技能包，**非** `harmonyos-atomic-service-filing`）负责；本技能只做依据与回指。
- 隐私生态接入编排由 `harmonyos-ascf-privacy/SKILL.md` 负责，当前范围为本包文档支持的隐私托管、授权查询和变化监听，不推定覆盖其他隐私能力。
- 消息订阅与推送接入由 `harmonyos-ascf-message-subscription/SKILL.md` 负责，区分模板订阅、Token 获取和服务动态，不混用凭据或发送契约。
- 专项技能只负责编排，不替代 reference 原文；冲突时以 reference 为准。
- 若用户提供的是页面点击报错、`xxx is not defined`、按钮触发失败这类运行时问题，必须先检查对应页面的 `.hxml` 与 `.js` 是否成对匹配，再用 `reference/常用事件使用方式.md`、`reference/button.md`、`reference/Page.md` 核对事件绑定语法和 Page 方法定义；不要凭 DOM 经验直接假设 `onclick`。

## 输出与质量闸

- 输出模板：见 `SKILL_OUTPUT_TEMPLATE.md`
- 回复前检查：见 `SKILL_QUALITY_GATE.md`


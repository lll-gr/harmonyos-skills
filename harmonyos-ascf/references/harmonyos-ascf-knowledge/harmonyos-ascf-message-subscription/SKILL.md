---
name: harmonyos-ascf-message-subscription
description: >-
  Sub-skill for integrating account-based Push Kit messages into ASCF atomic services,
  covering template-based subscription notifications for reminders and service timeline
  messages for ongoing tasks and order progress. Provides guidance on HarmonyOS开发者中心 setup,
  notification templates and service timeline entitlements, account identification,
  subscription authorization, timeline code acquisition, card activation and status updates,
  server-side message delivery, device verification, and troubleshooting.
  Used within harmonyos-ascf-knowledge for ASCF projects, not as a standalone entry point.
---

# Skill: harmonyos-ascf-message-subscription

本技能是 `harmonyos-ascf-knowledge` 的子技能，与 `harmonyos-ascf-login`、`harmonyos-ascf-privacy` 同级。

## 能力范围

本技能并列支持两种基于账号的消息推送方式：

| 类型 | 适用业务 | 云侧准备 | 端侧与发送链路 |
| --- | --- | --- |----------------------------------------------|
| 基于账号的服务通知订阅消息 | 按获批通知模板发送提醒 | Push Kit、服务通知、获批模板 ID | openID → 真机端授权消息订阅（accept）→ 服务侧发送 → 真机接收验证 |
| 基于账号的服务动态消息 | 同一服务进程中持续变化的关键节点、订单进度 | Push Kit、企业账号/团队、服务动态权益、场景模板 | openID + 支付订单号或按钮 code → 首次激活卡片 → 更新状态 |

服务动态帮助用户聚焦正在进行的任务，快速查看和即时处理。例如打车可呈现呼叫车辆中、司机接驾中、司机到达上车点、前往目的地中、待支付、已支付等状态；优惠券过期提醒、话费充值提醒不具备这种变化性，不属于服务动态消息。具体支持的场景与状态以平台开放模板为准。

先读 [向用户推送信息](../reference/向用户推送信息.md) 与 [账号](../reference/账号.md)。选择服务通知后再读 [消息订阅](../reference/消息订阅.md)；选择服务动态后再读 [服务动态场景说明](references/service-timeline-scenes.md) 与 [服务动态推送接口](references/service-timeline-send.md)。账号推送不要求先获取 Push Token，服务动态不能套用订阅消息接口、模板 ID 或订阅授权结果。通知模板类型、次数与有效期以获批模板及官方规则为准，不承诺长期订阅。

本文件使用 ASCF 原生 `has.*` API，不使用 Taro 导入、类型扩展或 `TARO_ENV` 判断。若用户实际维护的是 Taro 源工程，应回到对应 Taro 技能，不修改其生成产物。

## 工作流

### 第零步：介绍两种方式并选择消息类型

加载本技能后、询问前置条件前，先简洁说明：

> 我可以帮你接入两种基于账号的消息推送：服务通知订阅消息适合按模板发送提醒，需要在 HarmonyOS开发者中心 申请通知模板，并由用户同意订阅；服务动态消息适合订单进度等持续变化的任务，需要企业开发者账号或团队申请服务动态权益，并按场景模板接入，通过支付订单号或业务按钮取得 code 后激活、更新卡片。两种方式都需要先开通 Push Kit，并取得目标用户的 openID。

介绍后调用 `question`，使用单选（`multiple: false`）：

- 题目：“本次需要接入哪种消息推送方式？”
- 选项“基于账号的服务通知订阅消息”：按获批模板发送提醒，用户需同意订阅。
- 选项“基于账号的服务动态消息”：持续更新服务进度，需企业账号/团队、动态权益及场景模板。

收到选择后再询问该分支的前置条件；用户已明确选择时直接复用，不重复询问。若用户要求两种都接入，分别记录两条流程的配置和验收结果；若暂不确定，先通过 `question` 了解业务是否存在持续变化的服务进程，再协助选择。仅排障且类型明确时直接检查对应链路。

### 第一步：确认开发准备，按缺项引导

通过 `question` 按所选分支核查准备情况。共同确认项目/appId、Push Kit 开通和签名/Profile；服务通知额外确认服务通知开通、模板申请及获批 ID；服务动态额外确认企业账号/团队、服务场景、权益获批状态、`sceneId`/`subSceneId` 和 code 获取方式，使用图片时确认图片资源托管。已提供的信息直接复用，仅对缺项展开指引，不向服务动态用户索取通知模板 ID。

本流程或联动隐私流程需要索取隐私协议链接时，使用[隐私协议链接问卷格式](../harmonyos-ascf-privacy/SKILL.md#隐私协议链接问卷格式)：题目明确提示“有链接请选【其他】，并直接填写在【其他】后面的输入栏中；没有链接请选择【没有链接】”。使用单选，普通 `options` 只传“没有链接”，【其他】使用卡片自动附加的输入项，不重复添加。选择“没有链接”时终止本轮，返回隐私配置步骤交由主 Agent 展示；主 Agent 直接执行时自行展示。提交后按隐私流程相应规则校验，已确认有效的链接直接复用。

**云侧未配置时终止：**用户反馈当前分支必需的云侧服务未开通、通知模板未获批，或服务动态企业资质/权益未满足、场景未明确时，停止本轮，不进入第二步，不继续写客户端代码、编译、安装或发送测试，也不轮询配置或审核进度。返回当前消息类型与工程、缺失项、已完成阶段和下列对应配置步骤（控制台入口、操作顺序、官方链接）。服务通知要求完成后反馈开通状态与获批模板 ID；服务动态要求反馈企业账号/团队、权益审核结果、场景模板及 `sceneId`/`subSceneId`，带图时还需图片资源托管状态。不能只返回文档路径或一句“请先配置”。子代理交回主 Agent 完整展示，主 Agent 直接执行时直接展示后结束本轮，待用户完成再核验继续。服务账号密钥只在所选分支需要时列为前置项，不索取密钥内容；仅缺工程签名时沿用既有签名配置流程。

#### 1.1 两种方式共用的准备

1. 打开 [HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/home/)，选择“应用管理”。
2. 点击应用名称栏，选择切换至项目，选择项目名称（包含需要配置推送服务参数的元服务）
3. 在左侧导航栏选择“推广运营 > 增长运营 > 推送服务”，点击“立即开通”，在弹出的提示框中点击“确定”。至此，您已开通推送服务。配置细节核对 [推送开发准备](https://developer.huawei.com/consumer/cn/doc/atomic-guides/push-as-prepare)。
4. 开通所选分支的能力（见 1.2 或 1.3）后，核对工程签名与 Profile 是否已更新，以及 DevEco 中的 Push Kit 能力配置；按 [签名与 Push Kit 配置](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/push-config-setting) 补齐。
5. 使用自有服务端或 Java Demo 调用消息发送接口时，需要准备当前 HarmonyOS开发者中心 项目的服务账号密钥，用于后续生成 JWT token，并在发送请求的 `Authorization: Bearer <JWT token>` 请求头中携带该令牌完成鉴权。服务通知的 HarmonyOS开发者中心 自助测试按控制台要求准备，无需为该测试方式额外准备服务账号密钥。

需要服务账号密钥时，按 [API Console 服务账号密钥](https://developer.huawei.com/consumer/cn/doc/start/api-0000001062522591#section3554194116341) 核对 API 服务开通、开发者级凭证与服务账号密钥创建。由有权限人员在本机生成并保管密钥，核对 JSON 中的 project_id 与 HarmonyOS开发者中心 项目 ID 一致；不要求粘贴私钥到聊天、写入 ASCF 客户端或提交仓库。

以上控制台指引沿用用户指定的接入参考资料；执行具体配置时需核对对应官方说明和当前页面，不能将参考菜单当作已核实的当前界面。缺少所选分支的模板、权益或场景等必要信息时按上述门禁处理，不以“先完成不依赖该信息的工作”为由继续接入，也不用空 ID 或虚构值冒充真实配置。

#### 1.2 服务通知：开通服务通知并申请模板 ID

在“服务分发增长 → 服务通知”开通服务通知，从“模板库”申请业务所需模板，在“我的模板”确认获批并记录模板 ID。核对 [服务通知与模板](https://developer.huawei.com/consumer/cn/doc/atomic-guides/push-as-service-noti)，页面名称以实际控制台为准。

**消息模板 ID 问卷格式（仅服务通知分支）：**

通过 `question` 索取模板 ID 时，使用单选（`multiple: false`）；已提供且确认属于当前元服务的获批模板 ID 直接复用。

- **题目必须写明**：“请提供消息模板ID：有模板ID请选【其他】，并直接在【其他】后面的输入栏中填写一个或多个模板ID，多个ID用逗号分隔；尚未申请请选择【未申请模板ID】。”
- 用户可见的两项为 **【未申请模板ID】** 和 **【其他】（输入一个或多个模板ID）**。普通 `options` 只传“未申请模板ID”，【其他】使用卡片自动附加的自由输入项，不重复添加同名普通选项，也不用“已申请”代替实际 ID 输入。
- 选择【未申请模板ID】时，按云侧未配置分支终止，将服务通知开通、模板申请、获批确认与记录模板 ID 的步骤及官方链接交由主 Agent 展示；主 Agent 直接执行时自行展示。不继续客户端接入或测试发送。
- 通过【其他】提交后，按英文或中文逗号拆分，去除首尾空白和重复项，保留 ID 原文；空输入、仅表示“已申请”或占位值不能视为已取得 ID。核对当前元服务及获批状态后再用于 `tmplIds`，未获批仍按前置未完成处理。
- 允许收集多个 ID，但第 2.2 节单次订阅 1～3 个不同有效模板 ID 的约束不变；超过三个时先确认本次使用的模板，不静默截取或丢弃用户提供的 ID。

#### 1.3 服务动态：明确场景并申请权益

服务动态必须使用企业开发者账号/团队。个人账号可能看不到 HarmonyOS开发者中心 中的申请入口，应先解决企业认证或切换到符合条件的企业团队，不能以服务通知开通代替服务动态权益。

1. 先明确服务场景，阅读 [服务动态场景说明](references/service-timeline-scenes.md)，查询平台开放的场景模板，记录 `sceneId`、`subSceneId`、支持的 code 来源、卡片状态和事件有效期；端侧按钮和服务端发送均依赖这份映射。
2. 登录 [HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/home/)，选择“开发与服务”，在项目列表中选择目标项目及应用。
3. 进入“项目设置 → 开放能力管理”，找到“服务动态”，点击“申请”（企业认证后才能看到相应入口）。
4. 如需推送带图片的服务动态，同时申请“图片资源托管”子能力，用于消息卡片右侧展示的图片资源托管。
5. 参照申请页模板填写信息，提交运营经理审核；通常在 1～3 个工作日内完成，实际以审核结果为准。权益配置完成后才可正式调用服务动态能力。

申请流程参考 [基于账号的服务动态消息](https://developer.huawei.com/consumer/cn/doc/doccenter-atomic-service/push-as-timeline#section14481552115811)。服务动态选用的是**场景模板**，不是服务通知的 `templateId`。

**场景 ID 问卷格式（仅服务动态分支）：**

通过 `question` 索取场景 ID 时，使用单选（`multiple: false`）；已提供且确认适用于当前元服务的 `sceneId`、`subSceneId` 直接复用。业务场景和权益审核状态仅询问尚未明确的信息，不能用“权益已申请”代替实际 ID 输入。

- **题目必须写明**：“请提供服务动态场景ID：已有场景ID请选【其他】，并直接在【其他】后面的输入栏中填写场景ID（sceneId）和子场景ID（subSceneId），格式为 sceneId=实际场景ID, subSceneId=实际子场景ID；尚未确定请选择【尚未确定场景ID】。”
- 用户可见的两项为 **【尚未确定场景ID】** 和 **【其他】（输入 sceneId 和 subSceneId）**。普通 `options` 只传“尚未确定场景ID”，【其他】使用卡片自动附加的自由输入项，不重复添加同名普通选项，也不用“已确定”或“已申请”代替实际 ID 输入。
- 选择【尚未确定场景ID】时，按前置缺项分支终止，将场景模板查询、确认场景与子场景对应关系、企业资质及权益申请步骤和官方链接交由主 Agent 展示；主 Agent 直接执行时自行展示。不继续客户端接入或测试发送。
- 通过【其他】提交后，分别提取 `sceneId` 和 `subSceneId`，去除首尾空白并保留 ID 原文；空输入、仅表示“已申请”、占位值或缺少任一 ID 都不能视为信息完整。仅追问缺失或不明确的字段，不猜测或用示例 ID 补齐。
- 核对两个 ID 属于同一场景模板、适用于当前业务和元服务，并确认服务动态权益已获批后，再用于端侧与服务端配置；权益未获批仍按前置未完成处理。端侧 `activity-type` 使用 `subSceneId`，不能与 `sceneId` 混用。

### 第二步：客户端登录与按类型接入

#### 2.1 获取目标账号 openID

先读取现有 ASCF 源码并联动 [华为账号登录子技能](../harmonyos-ascf-login/SKILL.md)：

- **已接入登录**：复用现有成功回调中的 `res.openID`，不重复新建登录函数或再次发起登录。
- **未接入登录**：按登录子技能完成前置核查与静默登录接入，使用下方 `has.login` 示例获取 openID。

**元服务登录无需额外提供 clientID：**本流程中的 ASCF 元服务接入华为账号登录时，不需要用户再提供 `clientID`。联动登录子技能时也不重复索取，不将缺少 `clientID` 作为登录接入的阻塞条件。

先确认隐私声明已同意；隐私接入缺失时联动 [隐私子技能](../harmonyos-ascf-privacy/SKILL.md)，完成后返回本步骤。登录、订阅或动态按钮代码写入 `ascf/ascf_src` 下真实源码，保留已有 App/Page 生命周期和业务逻辑。

以下函数仅示范尚未接入登录时的调用，需在满足隐私前置后使用：

```javascript
/**
 * 获取账号消息推送联调所需的华为账号标识。
 * @param {function(string): void} onReady 获取成功后的业务回调
 */
function obtainAccountOpenId(onReady) {
  has.login({
    success(res) {
      const openID = res && res.openID
      if (typeof openID !== 'string' || !openID.trim()) {
        console.warn('未返回有效 openID，请核对账号接入配置')
        return
      }
      onReady(openID)
    },
    fail() {
      console.error('静默登录失败，请按账号资料排查错误码及配置')
    }
  })
}
```

`onReady` 是调用方传入的业务回调函数，不是华为 API；例如调用 `obtainAccountOpenId((openID) => { /* 在此使用取得的账号标识 */ })` 时，传入的函数就是 `onReady`。登录成功且 `res.openID` 校验通过后，`onReady(openID)` 才会执行，将账号标识交给调用方继续处理；它不会自动打印、上传 openID 或申请订阅。仅定义 `obtainAccountOpenId` 不会发起登录，使用时需传入回调并调用该函数；登录失败或未返回有效 openID 时，不执行此回调。

从回调对象读取 openID，不从日志字符串截取，也不从 code 猜测或转换。发送侧 `toOpenId` 使用该 `openID` 原值，与 `code`、`unionID`、Push Token 不同。默认不新增账号上传接口；正式后台绑定复用用户既有契约。联调可通过本地调试器取得完整 openID，普通日志不输出完整凭据。

#### 2.2 服务通知：授权消息订阅

仅服务通知分支执行本节，完成后直接进入第三步；服务动态分支在完成 2.1 后进入 2.3 和 2.4。

在实际业务订阅入口调用 `has.requestSubscribeMessage`，传入已获批模板 ID；不要在每次 `App.onShow` 时自动请求订阅。页面事件绑定先核对 [常用事件使用方式](../reference/常用事件使用方式.md) 和 [Page](../reference/Page.md)。

先在真机端授权消息订阅，允许接收对应模板的推送消息，再由服务端发送。业务入口（例如“开启提醒”）调用 `has.requestSubscribeMessage`，对应模板返回 `accept` 即确认该模板的订阅授权成功，可继续服务侧发送与真机接收验证。接入说明与验收步骤不添加“订阅卡片弹出 → 选择允许”环节，也不自行新增确认弹窗；无弹窗不作为异常。这里的接收授权指模板消息订阅授权，不等同于首次进入时的隐私协议同意或系统通知设置开关。

下方示例传入 1～3 个不同的有效模板 ID，并逐模板交付结果。两个函数分别对应登录信息取得和业务订阅操作，不应把登录成功自动等同于用户要求订阅。

```javascript
/** 当前订阅请求是否正在执行，防止连续点击重复请求。 */
let subscriptionPending = false

/**
 * 发起模板订阅并逐项返回授权结果。
 * @param {string[]} templateIds 已获批的模板 ID
 * @param {function(Object): void} onResult 逐模板结果回调
 */
function requestSubscription(templateIds, onResult) {
  if (subscriptionPending) return
  if (!Array.isArray(templateIds) || templateIds.length < 1 ||
      templateIds.length > 3 || templateIds.some(id => typeof id !== 'string' || !id.trim()) ||
      new Set(templateIds).size !== templateIds.length) {
    console.warn('请提供 1～3 个不同的已获批模板 ID')
    return
  }
  const requestedIds = templateIds.slice()
  subscriptionPending = true
  try {
    has.requestSubscribeMessage({
      tmplIds: requestedIds,
      success(res) {
        const results = {}
        requestedIds.forEach(id => {
          const state = res && res[id]
          const known = ['accept', 'reject', 'ban', 'filter'].includes(state)
          results[id] = known ? state : 'unknown'
          if (!known) console.warn('订阅接口返回缺失或未知模板状态')
        })
        onResult(results)
      },
      fail() {
        console.error('消息订阅请求失败，请核对模板及运行时错误码')
      },
      complete() {
        subscriptionPending = false
      }
    })
  } catch (err) {
    subscriptionPending = false
    console.error('消息订阅调用异常', err)
  }
}
```

`unknown` 是示例内部用于表示缺失或未知结果的状态，不是平台返回枚举。合入工程时将结果回调接到已有页面反馈，失败回调按工程日志规范记录必要错误码、错误信息并脱敏；上述示例未提供页面 UI，也不代表已通过真机验证。

| 模板状态 | 含义与处理 |
| --- | --- |
| `accept` | 用户同意该模板；可进入对应模板的发送联调 |
| `reject` | 用户拒绝；尊重选择，不循环请求 |
| `ban` | 模板被后台封禁；核对云侧模板状态 |
| `filter` | 模板因标题同名被后台过滤；核对模板选择 |

接口 `success`、`errMsg` 为 `requestSubscribeMessage:ok` 或 `complete` 均不代表所有模板获准。混合结果逐项反馈，缺失或未知状态不当作同意，不能显示“全部订阅成功”。

#### 2.3 服务动态：明确 code 获取方式

通过 `question` 确认采用“华为支付订单号”还是“服务动态授权码 Button”，已明确则直接复用。`code` 在本次服务进程中唯一，首次激活及后续状态更新都使用同一个 code；不能替换为登录 code、手机号授权 code、通知模板 ID 或 Push Token。

| 获取方式 | 接入要求 |
| --- | --- |
| 华为支付订单号 | 用户在当前元服务内调用华为支付收银台支付，取得 `sysTransOrderNo` 作为 code；仅支持当前元服务的华为支付订单号。待支付状态可使用商户订单号 `mercOrderNo` 查询该笔订单的支付状态，但不能将 `mercOrderNo` 当成 code |
| 服务动态授权码 Button | 从 HarmonyOS 6.0 开始支持前端场景化按钮获取 code，仅适用于平台允许该方式的场景；ASCF 还需基础库 1.0.20 或以上，使用前核对运行环境与场景要求 |

支付路径参考 [支付接入技能](../../huawei-payment-integration-release/SKILL.md) 核对当前工程；不为已有支付链路重复搭建收银台。

**按钮路径区分原生与 ASCF 写法：**原生 ArkTS 的场景化 Button 将 `openType` 设置为 `functionalButtonComponentManager.OpenType.REQUEST_SUBSCRIBE_MESSAGE`；ASCF 源工程使用 [button](../reference/button.md) 提供的 `open-type="liveActivity"`、`activity-type`、`bindcreateliveactivity` 和 `binderror`，不能直接复制原生枚举，也不能调用 `has.requestSubscribeMessage` 替代动态按钮。

ASCF 的 `activity-type` 填所选场景的 `subSceneId`，不是 `sceneId`；按 [场景说明](references/service-timeline-scenes.md) 保持端侧与服务端配置一致。成功回调从 `evt.detail.code` 读取并校验非空字符串，失败回调处理 `evt.detail.errCode`/`errMsg` 并向用户反馈，不能把失败当成已授权。按钮必须绑定实际服务动作，不以无关或诱导按钮获取 code。复用既有后台契约关联本次业务、目标 openID 与 code，日志不输出完整凭据。

#### 2.4 服务动态：首次激活与更新卡片(服务端后台发送)

取得 code 不等于已激活卡片。首次激活与后续更新都调用服务端 `send`，请求字段、鉴权和示例统一见 [服务动态推送接口](references/service-timeline-send.md)，在第四步完成服务端联调。

- **支付订单号路径**：支付完成后调用 `send`，传入场景允许的初始化卡片状态及相关字段，首次激活 code 后才能继续更新。
- **按钮 code 路径**：获取后 **24 小时内**调用 `send`，传入初始化卡片状态及相关字段；超过 24 小时未激活，不允许再使用该 code 创建服务动态。
- **后续状态更新**：code 激活后，通过同一个 code 调用 `send`，传入要更新的状态和相关字段。更新必须在子场景的事件有效期内，且符合模板允许的状态流转；超过有效期或已无下一状态（例如“订单已完成”）时，不再允许更新。

按钮 code 的 24 小时首次激活期限与子场景事件有效期是不同约束，不能把 24 小时作为所有卡片的更新有效期，也不将按钮激活期限套用到支付订单号路径。

### 第三步：构建、安装真机并验证端侧分支

ASCF 源码修改后，在实际 ASCF 工程根目录按 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`） 的环境检查与构建流程执行构建；需要清理旧产物时先执行 `devecocli build clean`，成功后再构建：

```bash
devecocli build
```

通过工程已有安装运行方式将最新产物部署到真机，确认设备已登录目标华为账号：

- 服务通知：先在真机通过业务入口（例如“开启提醒”）授权消息订阅，以回调中对应模板的 `accept` 确认接收授权成功，再由服务侧发送对应模板的消息并验证真机接收；无需等待订阅卡片或额外选择“允许”。拒绝或状态待确认时先处理当前状态，不能仅凭点击或接口 `success` 判定授权成功。
- 服务动态：使用符合要求的 Phone/Tablet，核对系统、基础库与场景配置。支付路径核对当前元服务的订单及支付完成状态；按钮路径触发真实业务按钮并取得有效 code，记录获取时间以判断首次激活期限。取得 code 后继续第四步，不按通知模板的 `accept` 状态验收。

不照搬 Taro 的 `npm run build:ascf` / `dev:ascf` / `run:ascf`，不修改 rawfile 等生成业务产物。这里只修改技能文档时无需构建元服务。

### 第四步：选择服务侧联调方式

#### 4.1 服务通知发送

仅服务通知分支确认用户采用自有服务端、Java Demo 还是 HarmonyOS开发者中心 自助测试，已有答案直接复用。

| 方式 | 准备与操作 |
| --- | --- |
| 自有服务端 | 使用同项目服务账号凭据，按既有契约取得第 2.1 节的 openID，携带有效鉴权向订阅消息发送接口发起请求 |
| Java Demo | 参考官方 Java/Maven 示例在本机生成服务账号令牌，再用 Postman 等工具向目标 openID 发送测试请求；生成令牌本身不等于发送通知 |
| HarmonyOS开发者中心 自助测试 | 进入对应元服务的服务通知自助测试，填写已获批且真机订阅返回 `accept` 的模板、目标 openID 与模板参数 |

服务端请求契约核对 [推送基于账号的订阅消息](https://developer.huawei.com/consumer/cn/doc/atomic-guides/push-as-send-sub-noti)，鉴权核对 [Push Kit JWT 说明](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/push-jwt-token)，Java 分支使用 [官方 Java/Maven 示例](https://developer.huawei.com/consumer/cn/doc/HMSCore-Examples/server-sample-code-0000001057110387)。读取对应正文后再提供具体请求字段或 JWT 实现，不从账号登录 code 构造服务账号令牌。

核对 projectId、appId、templateId 和目标 openID 属于本次接入，模板参数与获批模板一致。

#### 4.2 服务动态发送（服务端 或者 Postman模拟发送）

读取 [服务动态推送接口](references/service-timeline-send.md)，通过服务端调用 `POST /v1/[projectId]/service_timeline/send`。使用 JWT Bearer 鉴权，传入 `toOpenId`、`appId`、`sceneId`、`subSceneId`、`code` 和 `content`；`content` 必须匹配所选场景、状态及字段要求。

先按 2.4 的 code 来源和时限首次激活，再在有效期内验证合法状态更新。核对请求 JSON 的 UTF-8 字节数不超过 4096Bytes，带图时确认图片资源托管权益和资源配置。服务通知的 HarmonyOS开发者中心 自助测试不能默认用于服务动态；未核实动态测试入口时，通过自有服务端或按官方接口构造测试请求。

#### 4.3 两种方式共用的联调要求

客户端不携带服务账号密钥或令牌调用发送接口。用户仅要求客户端接入时，提供对应分支的服务侧交接事项；要求端到端且已有后端工程时，继续完成授权范围内的后台工作。

实际发送前确认用户已明确授权测试发送，并核对接收账号及内容；只要求编写接入代码不等于授权向真实用户发消息。mock、令牌获取或发送接口成功，均不能代替设备接收验收。

### 第五步：验收与排障

| 现象 | 检查与下一步 |
| --- | --- |
| 点击订阅入口后未取得有效模板结果 | 先核对源码事件绑定、接口是否调用及回调错误，再检查服务开通、签名/Profile、基础库方法、模板获批和最新安装产物；没有弹窗本身不作为失败依据 |
| 调用成功但不能推送 | 对应模板是否返回 `accept`、目标账号及授权次数是否已消耗 |
| 鉴权失败 | 服务账号所属项目、令牌生成方式、有效期和本机时间 |
| 参数错误 | appId/projectId/templateId、模板字段以及第 2.1 节取得的 openID |
| 请求成功但未显示 | 保留请求标识，核对设备网络、账号、通知设置，用 HarmonyOS开发者中心 自助测试缩小范围 |

以上模板授权与 HarmonyOS开发者中心 自助测试排障仅针对服务通知；服务动态另按下表检查，鉴权、设备账号和网络检查可共用。

| 服务动态现象 | 检查与下一步 |
| --- | --- |
| HarmonyOS开发者中心 看不到权益入口 | 企业认证、当前登录账号/团队、目标项目与应用 |
| 按钮无法获取 code | HarmonyOS 版本、ASCF 基础库、权益、场景是否支持按钮、`activity-type` 与子场景映射、错误回调 |
| 首次激活失败 | code 来源及归属；支付是否完成，或按钮 code 是否超过 24 小时未激活；初始化状态与必填字段 |
| 已激活但无法更新 | 是否复用本次进程的 code、子场景事件有效期、当前状态与允许的下一状态，是否已经结束 |
| 返回 82600005 | 请求消息体是否超过 4096Bytes，按 UTF-8 字节数检查而非字符数 |
| 图片未展示 | 图片资源托管权益、场景图片字段与托管资源标识 |

服务通知检查空模板、超过 3 个、重复模板、重复点击、混合/未知结果及失败后的重试。服务动态检查 code 获取失败、首次激活、合法更新、过期未激活、超出事件有效期、终态后更新和消息体超限；时间相关边界可用模拟校验，需标明未做真实超时验证。两种消息均记录发送响应、目标真机实际接收、内容和点击后的业务去向；动态还需记录卡片状态是否按预期更新，不承诺即时送达。

收尾列出实际改动文件、云侧与服务端待办、已验证和未验证项，并回到主技能汇总引用。静态检查、模拟回调或尚未发送时，不标记为“已验证推送成功”。

## 按需扩展：Push Token

### Push Token 路径

仅在用户消息类型或后端契约需要 Token 时调用 `has.getPushToken`。`success` 返回对象中的字段为 `pushToken`，确认是非空字符串后再交给工程的业务绑定流程；不要按字符串回调盲目 `JSON.parse`。

如确需 AAID，`has.getAAID` 成功对象的字段是大写 `AAID`。获取 Token 不等于已订阅模板，也不证明通知可展示或消息已送达。

`has.deletePushToken` / `has.deleteAAID` 仅用于明确的删除或重置需求，不作为获取失败时的默认重试动作，也不能替代模板取消订阅。没有文档依据时不编造 Token 刷新监听、消息接收事件或通知权限 API。

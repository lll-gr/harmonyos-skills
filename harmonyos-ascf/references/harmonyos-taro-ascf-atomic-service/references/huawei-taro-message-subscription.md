# 华为消息订阅与推送接入（Taro → ASCF 元服务）

## 能力范围

本资料重点编排基于账号的服务通知订阅消息：HarmonyOS开发者中心 开通与模板准备 → Taro 客户端登录和订阅 → 真机同意 → 服务端或 HarmonyOS开发者中心 自助测试 → 接收验收。

| 消息类型 | 作用与场景 | 接入边界 |
| --- | --- | --- |
| 基于账号的服务通知订阅消息 | 华为账号用户同意后，按模板发送取餐、物流订单、活动提醒等通知 | 下述客户端与发送示例针对此链路 |
| 基于账号的服务动态消息 | 基于订单推送外卖、酒店入住、航班等关键进度 | 识别后查阅专项资料，不套用订阅消息接口 |

提供材料同时提到“当前仅支持一次性”和“可申请长期模板”。以目标元服务实际可申请、已获批模板及官方规则为准，不承诺所有元服务支持长期订阅。模板审核进度以控制台和站内信为准。

## 接入工作流

### 第零步：触发开场

加载本资料后、询问前置条件前，先简洁说明：

> 我可以帮你接入元服务消息订阅：先在 HarmonyOS开发者中心 开通 Push Kit 并准备通知模板，再在 Taro 客户端申请订阅。用户同意后，开发者服务端才能向该账号发送对应消息；调试也可以通过 HarmonyOS开发者中心 自助测试验证。

仅排障时，简要说明将检查开通、签名、订阅授权和发送结果，随后进入第一步。

### 第一步：确认开发准备，按缺项引导

本流程及其联动隐私流程需要索取隐私协议链接时，必须使用[隐私协议链接问卷格式](huawei-taro-privacy.md#隐私协议链接问卷格式)：题目明确提示“有链接请选【其他】，并直接填写在【其他】后面的输入栏中；没有链接请选择【没有链接】”。卡片使用单选，普通 `options` 只传“没有链接”，【其他】使用卡片自动附加的自由输入项，不重复添加。用户选择“没有链接”时终止本轮接入，向主 Agent 返回隐私资料中获取协议链接的云侧配置步骤；提交链接后按隐私资料校验，已确认有效的链接直接复用。

先通过 `question` 询问用户是否已完成推送开通、服务通知开通、模板申请和签名更新；已提供的信息直接复用，只询问尚未明确的状态。仅对未完成项展开以下指引：

**云侧未配置时终止：**用户在前置问卷中反馈当前接入分支必需的云侧服务未开通、模板未申请或尚未获批时，终止本轮接入，不进入第二步，不继续写客户端代码、编译、安装或发送测试消息，也不轮询配置或审核进度。向主 Agent 返回“云侧前置未完成”、当前能力与工程、用户反馈的缺失项、已完成阶段，以及下列对应缺失项的云侧配置步骤（保留控制台入口、操作顺序和官方链接），说明完成后需反馈开通状态与获批模板 ID；不能只返回文档路径或一句“请先配置”。主 Agent 向用户展示后结束本轮，待配置完成再重新委派核验。服务账号密钥仅在所选分支需要时列为前置项，不要求用户提交密钥内容；仅缺工程签名时仍按既有签名交接处理。

1. 打开 [HarmonyOS开发者中心 ](https://developer.huawei.com/consumer/cn/hdc-console#/home/)，选择“应用管理”，选择对应元服务 appId 所属项目。
2. 点击应用名称栏，选择切换至项目，选择项目名称（包含需要配置推送服务参数的元服务）
3. 在左侧导航栏选择“推广运营 > 增长运营 > 推送服务”，点击“立即开通”，在弹出的提示框中点击“确定”。至此，您已开通推送服务。参考：[推送开发准备](https://developer.huawei.com/consumer/cn/doc/atomic-guides/push-as-prepare)。
3. 打开 [HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/home/)，进入与当前工程 `appId` 对应的元服务。
4. 在“服务分发增长 → 服务通知”开通服务通知；从“模板库”申请业务所需公共模板，在“我的模板”确认获批并记录模板 ID。页面名称以实际控制台为准。参考：[开通服务通知](https://developer.huawei.com/consumer/cn/doc/atomic-guides/push-as-service-noti#section193527731012)
5. 开通 Push Kit 后更新工程签名与 Profile，在 DevEco 核对 Push Kit 能力配置。参考：[签名与 Push Kit 配置](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/push-config-setting)。
6. 若采用服务端直接对接或 Java Demo，准备元服务所属项目的服务账号密钥；HarmonyOS开发者中心 自助测试分支按控制台要求准备，不把服务端密钥放入客户端。

服务账号密钥准备：

- 在 API Console“管理中心 → API服务 → API库”确认消息推送已开通。
- 具有该元服务管理员或开发者权限的人员，在“凭证”中选择开发者级凭证，创建“服务账号密钥”。
- 按页面指引生成公私钥、上传公钥并保管私钥，创建并下载 JSON。参考：[API Console 服务账号密钥](https://developer.huawei.com/consumer/cn/doc/start/api-0000001062522591#section3554194116341)。
- 核对密钥文件 project_id 与 HarmonyOS开发者中心“项目设置”的项目 ID 一致。该密钥用于服务器到服务器的应用级认证；不要求用户将密钥内容贴入聊天、写入 Taro 或提交仓库。

#### 消息模板 ID 问卷格式

需要通过 `question` 向开发者索取消息模板 ID 时，使用以下单选问卷；已提供且确认属于当前元服务的获批模板 ID 直接复用，不重复询问。

- **题目必须写明**：“请提供消息模板ID：有模板ID请选【其他】，并直接在【其他】后面的输入栏中填写一个或多个模板ID，多个ID用逗号分隔；尚未申请请选择【未申请模板ID】。”
- 用户可见的两项为 **【未申请模板ID】** 和 **【其他】（输入一个或多个模板ID）**。使用单选（`multiple: false`）；普通 `options` 只传“未申请模板ID”，【其他】使用卡片自动附加的自由输入项，不重复添加同名普通选项，也不用“已申请”代替实际 ID 输入。
- 选择【未申请模板ID】时，按本节云侧未配置分支终止本轮接入，将服务通知开通、模板申请、获批确认及记录模板 ID 的操作步骤返回主 Agent，由主 Agent 展示给用户；不继续客户端接入或测试发送。
- 通过【其他】提交后，按英文或中文逗号拆分，去除各项首尾空白和重复项，保留 ID 原文；空输入、仅表示“已申请”或占位值不能视为已取得模板 ID。核对当前元服务及模板获批状态后，再用于后续 `tmplIds`；未获批仍按前置未完成处理。
- 允许收集多个模板 ID，但第 2.2 节单次订阅最多三个模板的约束仍须遵守；超过三个时先确认本次使用的模板，不静默截取或丢弃开发者提供的 ID。

### 第二步：Taro 客户端登录与订阅

#### 2.1 获取目标账号 openID

联动 [华为账号登录](huawei-taro-account-login.md)，先检查 Taro 源工程是否已经接入 ASCF 分支的华为账号静默登录，再按实际情况处理：

- **已接入**：直接复用现有登录逻辑，从其成功回调对象中读取 openID 并供订阅联调使用；不要为了获取 openID 再新增一套登录函数或重复发起登录。
- **未接入**：先按账号登录文档完成前置核查与静默登录接入，再从 Taro.login 成功回调中读取 openID。下方示例仅用于此场景，不直接叠加到已有登录逻辑中。

从回调对象读取 openID，不从日志字符串截取。用户实测返回包含 code、openID、unionID；类型扩展仅辅助编译，不会注入运行时字段。

发送请求的 toOpenId 使用 openID；它与 code、unionID、Push Token 不同，不可混用。默认不新增账号标识上传接口，正式后台绑定按既有契约处理。

~~~ts
import Taro from '@tarojs/taro'

type AccountLoginResult = { openID?: string }

const obtainAccountOpenId = (onReady: (openID: string) => void) => {
  if (process.env.TARO_ENV !== 'ascf') return
  Taro.login({
    success(res) {
      const openID = (res as AccountLoginResult).openID
      if (!openID) {
        console.warn('未返回 openID，请核对账号接入配置')
        return
      }
      onReady(openID)
    },
    fail() {
      console.error('静默登录失败，请按账号资料排查')
    }
  })
}
~~~

本地调试器可用于取得完整 openID，供自助测试或后台指定接收账号；普通日志不输出完整账号凭证。

#### 2.2 请求订阅卡片授权

在实际业务订阅入口调用，传入已获批模板 ID。按提供材料，tmplIds 一次最多三个模板。以下代码与上方 Taro 导入配合使用，仅在 ASCF 分支执行：

~~~ts
type SubscribeMessageResult = {
  errMsg?: string
  [key: string]: unknown
}

type AscfTaro = typeof Taro & {
  requestSubscribeMessage?: (option: {
    tmplIds: string[]
    success?: (res: SubscribeMessageResult) => void
    fail?: (err: unknown) => void
    complete?: (res: unknown) => void
  }) => void
}

const requestSubscription = (templateIds: string[]) => {
  if (process.env.TARO_ENV !== 'ascf') return
  if (templateIds.length < 1 || templateIds.length > 3 ||
      templateIds.some(id => !id.trim())) {
    console.warn('请提供 1～3 个已获批模板 ID')
    return
  }
  const ascfTaro = Taro as AscfTaro
  if (typeof ascfTaro.requestSubscribeMessage !== 'function') {
    console.warn('当前运行时未提供 requestSubscribeMessage')
    return
  }
  ascfTaro.requestSubscribeMessage({
    tmplIds: templateIds,
    success: (res) => {
      console.info('requestSubscribeMessage success', JSON.stringify(res))
      // 按官方返回定义逐模板确认授权，不直接把回调成功当作同意。
    },
    fail: (err) => {
      console.error('requestSubscribeMessage fail', err)
    },
    complete: () => {
      console.info('requestSubscribeMessage complete')
    }
  })
}

// 在业务入口调用，并替换为 HarmonyOS开发者中心“我的模板”的实际 ID。
// requestSubscription(['<APPROVED_TEMPLATE_ID>'])
~~~

对照 [ASCF 消息订阅接口](https://developer.huawei.com/consumer/cn/doc/atomic-ascf/apis-message-subscription) 确认各模板授权结果，不虚构枚举，不将 success 或 complete 等同于用户允许。上线前清理或脱敏调试日志。

### 第三步：构建、推送真机并同意订阅

在 Taro 源工程根依次执行：

~~~bash
npm run build:ascf
npm run dev:ascf
npm run run:ascf
~~~

确认真机已安装最新代码、登录目标华为账号，触发订阅卡片并选择允许。核对模板及授权结果后，才能进行第四步发送；拒绝、取消或授权待确认时，先处理当前状态。

Taro 业务修复后重新执行上述链路，不编辑生成的 ASCF 业务产物。隐私前置参照 [华为隐私能力](huawei-taro-privacy.md)。

### 第四步：选择服务侧联调方式

先询问用户是已有服务端、希望用 Java Demo，还是仅需 HarmonyOS开发者中心 自助测试。已有答案直接复用。本技能提供服务端配置、参数和联调指导，不搭建业务后台，不在 Taro 中实现服务账号鉴权。

| 方式 | 所需条件 | 目标 |
| --- | --- | --- |
| 自有服务端 | 服务账号密钥、项目/应用 ID、模板、目标账号 | 正式后台按文档对接 |
| Java Demo | 同一项目的密钥、本地 Java/Maven 环境 | 模拟鉴权并测试发送 |
| HarmonyOS开发者中心 自助测试 | 已获批模板、openID、真机已同意 | 快速验证端侧与平台链路 |

#### 4.1 Java Demo：手动获取 JWT Token 和 openID

运行 Java Demo 生成 JWT Token，再取得第 2.1 节端侧 `Taro.login` 成功回调里的 `res.openID`。将这两个值填入第 4.3 节的公共请求示例，在 Postman 中手动发送 POST 请求。

缺少密钥时返回第一步。下载 [官方 Java/Maven 示例](https://developer.huawei.com/consumer/cn/doc/HMSCore-Examples/server-sample-code-0000001057110387)，指导用户在本机修改 Account-Server-Java-Demo/src/main/java/com/huawei/jwtcreatedemo/JWTGenerateDemo.java：

| 常量 | 密钥文件字段 | 作用 |
| --- | --- | --- |
| KID | key_id | JWT Header 的 kid |
| ISS | sub_account | JWT Payload 的 iss |
| PRIVATE_KEY | private_key | 按 Demo 要求去掉 PEM 首尾标识和换行，保留密钥正文，仅本地临时调试使用 |

Header 使用 typ: JWT、alg: PS256；Payload 的 aud 为 https://oauth-login.cloud.huawei.com/oauth2/v3/token，iat/exp 使用本次生成的时间，不能照抄历史时间戳。材料按一小时有效期调试，实际以当前官方规则和 exp 为准。

使用官方 Demo 完成编码与签名，JWT 使用 Base64URL，不手写普通 Base64 替代。取得令牌后，按 [Push Kit JWT 鉴权说明](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/push-jwt-token) 确认其适用于 REST 调用，再使用下方请求。账号登录 code 不能替代服务账号令牌。
官方 Demo 配置参考资料：[端云调试生成鉴权令牌](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/push-jwt-token#%E7%A4%BA%E4%BE%8B%E4%BB%A3%E7%A0%81)

#### 4.2 自有服务端：生成 JWT Token 并接收端侧 openID

服务端实现 JWT Token 生成后，端侧将第 2.1 节 `Taro.login` 成功回调里的 `res.openID` 通过业务接口传给自有服务端。服务端将这个值填入请求体的 `toOpenId`，携带服务端生成的 JWT Token，按第 4.3 节发送 POST 请求。

向后台提供 [服务端 Push JWT 参考](push-jwt-server.md)、[JWT 鉴权及 REST 调用](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/push-jwt-token) 和 [推送基于账号的订阅消息](https://developer.huawei.com/consumer/cn/doc/atomic-guides/push-as-send-sub-noti)。后台负责密钥保管、有效令牌、接收账号与订阅匹配、响应处理。

#### 4.3 公共步骤：取得 JWT Token 和 openID 后发送 POST 请求

第 4.1 节 Java Demo 和第 4.2 节自有服务端都必须执行这一步，生成 JWT Token 本身不会发送通知。两种方式使用相同的 URL、请求头和请求体：Java Demo 联调时在 Postman 中手动发送；自有服务端接入时由服务端代码发送。

将 `<SERVICE_ACCOUNT_JWT>` 替换为上述方式生成的 JWT Token；请求体的 `toOpenId` 填入第 2.1 节从端侧 `Taro.login` 成功回调中获取的 `res.openID` 原值。发送前应已完成第三步的真机订阅授权。

~~~http
POST https://push-api.cloud.huawei.com/v1/<PROJECT_ID>/service_notification/send
Content-Type: application/json
Authorization: Bearer <SERVICE_ACCOUNT_JWT>
~~~

~~~json
{
  "msgId": "<UNIQUE_MESSAGE_ID>",
  "appId": "<ATOMIC_SERVICE_APP_ID>",
  "toOpenId": "<SUBSCRIBED_ACCOUNT_OPEN_ID>",
  "templateId": "<APPROVED_TEMPLATE_ID>",
  "templateParams": {
    "thing_0": "N0001"
  }
}
~~~

`toOpenId` 就是第 2.1 节从端侧 `Taro.login` 成功回调中获取的 `res.openID`。Java Demo 联调时手动复制到 Postman；自有服务端接入时使用端侧传来的这个值。

`projectId` 为元服务所属的 HarmonyOS开发者中心 项目 ID，需与服务账号密钥文件中的 `project_id` 一致；`appId` 为该项目下元服务的 APP ID；`msgId` 为本次消息的唯一标识。`templateId` 使用第 2.2 节申请订阅、并在第三步获用户同意的模板 ID。`templateParams` 的字段名、类型和数量必须匹配模板，`thing_0` 和 `N0001` 只是示例。一次性订阅按授权次数与平台规则发送；不得在 Taro 客户端直接携带服务账号令牌调用此接口。

用户提供的成功响应形态：

~~~json
{
  "code": "80000000",
  "msg": "Success",
  "requestId": "<REQUEST_ID>"
}
~~~

保留 requestId 用于定位。接口成功与真机实际展示分别验收，不承诺即时送达。

#### 4.4 HarmonyOS开发者中心 自助测试

打开 [HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/)，进入“应用管理”页面，选中目标元服务； 左侧栏点击选中“服务分发增长 → 服务通知 → 自助测试”。

填写同一模板、目标 openID 和模板参数，确认真机已允许订阅后测试。此方式用于快速验证端侧，无需另建业务服务端。

### 第五步：验收与排障

三种方式均需在目标真机核对消息实际接收、模板内容和对应账号。

| 现象 | 检查与下一步 |
| --- | --- |
| 未出现订阅卡片 | 检查 ASCF 分支、运行时方法、开通后签名、模板是否获批、最新安装产物 |
| 调用成功但不能推送 | 核对逐模板授权、真机允许操作及一次性授权是否已消耗 |
| 鉴权失败 | 检查项目、KID/ISS/私钥对应关系、PS256、有效期和本机时间 |
| 参数错误 | 检查 appId/projectId/templateId、模板字段及 toOpenId |
| 请求成功但未显示 | 保留 requestId，核对设备网络、账号、通知设置，用 HarmonyOS开发者中心 自助测试缩小范围 |

## 资料依据

本文按用户提供的接入记录整理，官方链接用于核对版本差异。本次官方网页未返回可核对的接口正文，因此 Java 鉴权实现保留官方 Demo 下载与参数指导，未伪造从官方正文抽取的代码。动态消息、长期订阅等扩展应先核对对应能力资料。

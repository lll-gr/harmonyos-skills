# 华为隐私生态能力接入（ASCF 元服务）

## 能力范围

本资料用于指导 Taro 工程接入 ASCF 元服务的隐私权限能力。已验证的主链路是：先在 HarmonyOS开发者中心 云侧配置所需的设备权限，再在 `ascf-project/entry/src/main/module.json5` 声明与云侧完全一致的权限；随后在 Taro 源码入口调用隐私组件，按调试或上架目标完成核验，最后重新构建和推送真机。

本资料只约束客户端侧配置、Taro 源码接入与验证，不实现隐私托管后台、审核材料代办或业务服务端。不得直接改动构建产物中的 ASCF 业务代码。

## 核心规则

- 云侧“设备权限调用”配置与 `module.json5` 中声明的权限必须保持一致；运行时会校验两者，不一致时不得继续按“已接入”处理。
- 隐私组件应从 Taro 源工程的 `src/app.ts` 或其他真实入口文件接入；不得把最终修复写入生成的 `ascf/ascf_src`、rawfile 或其他构建输出目录。
- 应在用户同意隐私声明后，再进入需要处理个人信息或申请敏感权限的业务逻辑。
- Taro 源码变更后必须重新执行 `npm run build:ascf` → `npm run dev:ascf` →（真机验证时）`npm run run:ascf`。

## 接入工作流

### 第一步：开场、HarmonyOS开发者中心 云侧权限配置与门禁

建议欢迎词：

> 您好，欢迎进入 Taro 框架的华为隐私权限生态能力接入阶段。我可以协助您完成 Taro → ASCF 元服务的隐私权限接入，并将依次核对 HarmonyOS开发者中心 云侧权限、工程权限声明、源码入口调用和真机/上架验证。请先对照以下步骤，确认是否已在 HarmonyOS开发者中心 平台完成当前元服务所需的隐私权限配置，并一次性反馈各项状态：“已满足 / 未满足 / 待确认”。

以下两条仅规定 **HarmonyOS开发者中心 云侧隐私权限申请与配置步骤的呈现方式**，不替代步骤本身的技术内容，也不等同于后续依据用户自检结果进行的前置门禁判断。

- **必须**先在正文中展示欢迎词，再将下列步骤**逐项完整呈现给用户**（含官方指导链接），之后才能询问配置状态或是否继续接入隐私权限。**严禁**将步骤清单放入 `question` 的 `options` / `description` 中代替正文展示。
- 每项步骤须独立成段，标明序号，并附对应官方链接。无论用户是否已配置，开场都须完整展示；不得等用户回答“未满足”或“待确认”后才补充步骤。

#### HarmonyOS开发者中心 平台隐私权限申请与配置步骤（开场须逐项原样展示）

1. **进入当前元服务。**打开 [HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/)，进入“应用管理”页面，选择与当前工程 `appId` 对应的元服务。

2. **配置设备权限调用协议。**在左侧导航选择 **元服务上架 → 协议服务 → 新建协议**，将协议类型设为 **设备权限调用**，并按实际业务填写需要声明的权限。官方指导：[配置隐私政策（元服务）](https://developer.huawei.com/consumer/cn/doc/doccenter-submission/agc-help-privacy-policy-atomic-0000002317135133)。

3. **保存配置并记录协议链接。**保存并生成协议链接，将其作为后续调试与交付核验的依据。链接形态例如：`https://agreement-drcn.hispace.dbankcloud.cn/index.html?lang=zh&agreementId=xxxxxxx`。官方指导：[配置隐私政策（元服务）](https://developer.huawei.com/consumer/cn/doc/doccenter-submission/agc-help-privacy-policy-atomic-0000002317135133)。

配置的权限必须来自真实业务场景；不申请暂未使用的敏感权限、受限开放权限或冗余权限。权限使用理由应准确反映实际用途，参见[权限使用理由文案规范](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/declare-permissions#权限使用理由的文案内容规范)。

#### 自检结果与前置门禁

完整展示上述内容后，再通过 `question` 请用户一次性反馈各步骤的“已满足 / 未满足 / 待确认”状态。

- 用户确认配置完成后，必须通过 `question` 向用户索取 HarmonyOS开发者中心 生成的隐私协议链接，使用下文[隐私协议链接问卷格式](#隐私协议链接问卷格式)；并另行询问配置了哪些协议及其中具体声明的设备权限（权限名称或 `ohos.permission.*` 标识、业务用途），用于后续填写 `ascf-project/entry/src/main/module.json5` 中的 `module.requestPermissions`。已提供的内容直接复用，缺少链接或具体权限清单时继续补问，不能仅凭“已配置”进入第二步。
- 校验用户提交的 HarmonyOS开发者中心 隐私协议链接：实际 URL 必须以 `https://agreement-drcn.hispace.dbankcloud.cn/index.html` 为前缀。用户以 Markdown 链接提交时，应检查链接目标地址，而非显示文字；不能仅凭地址中包含该域名判定通过。
- 链接不符合上述前缀要求时，明确提示“请提供 HarmonyOS开发者中心 生成的、以 `https://agreement-drcn.hispace.dbankcloud.cn/index.html` 开头的隐私协议链接”，等待用户重新提交并再次校验；校验通过前不得进入第二步。此规则仅针对本步骤收集的 HarmonyOS开发者中心 协议链接。
- 用户确认全部满足、具体权限清单已取得且协议链接前缀校验通过时，简要记录已配置的权限清单与协议链接，进入第二步。
- 用户在前置 `question` 问卷中反馈任一必需云侧配置“未配置 / 未满足”时，终止本轮接入流程，不进入第二步，不继续修改工程、编译或安装，也不反复询问是否已配置。待确认项不能视为已满足。
- 终止前向主 Agent 返回“云侧前置未完成”的报告：当前能力与工程、用户反馈的缺失项、已完成阶段，以及本节中对应缺失项的云侧配置步骤（保留控制台入口、操作顺序和官方链接）。隐私配置步骤需包含进入当前元服务、创建设备权限调用协议、保存并记录协议链接；说明配置完成后需提供协议链接和具体权限清单。不能只返回文档路径或一句“请先配置”。主 Agent 据此向用户展示，待用户完成配置后重新委派核验。
- 当用户个人信息处理或敏感权限调用等场景发生变动时，请及时更新隐私政策。如实际情况与本隐私政策中内容不符，您将承担由此产生的法律责任及风险。

补充参考：[元服务隐私声明托管](https://developer.huawei.com/consumer/cn/doc/app/agc-help-privacy-policy-atomic-0000002317135133)。

#### 隐私协议链接问卷格式

在隐私、广告或消息订阅/推送流程中，凡需要向开发者索取隐私协议链接，均使用以下单选问卷；不要用“有链接”选项代替实际链接输入，也不要将权限清单混入同一个链接问题。

- **题目必须写明**：“请提供 HarmonyOS开发者中心 生成的隐私协议链接：有链接请选【其他】，并直接填写在【其他】后面的输入栏中；没有链接请选择【没有链接】。”
- 用户可见的两项为 **【没有链接】** 和 **【其他】（自由输入链接）**。当前 Question Card 自动附加带输入框的【其他】，因此 `question` 的 `options` 中只传“没有链接”，不要再添加一个同名普通选项；使用单选（`multiple: false`）。
- 用户选择【没有链接】时，按上文云侧前置未完成分支终止本轮接入，将获取协议链接的云侧配置步骤返回主 Agent；不能把“没有链接”当作 URL 或继续写入工程配置。
- 用户通过【其他】提交链接后，按上文 URL 规则校验；无效链接按同一问卷格式补问，不能跳过校验。已提供且校验通过的链接直接复用。

#### 设备权限参考表（按需查阅，不主动展示）

本表是 HarmonyOS开发者中心“设备权限调用”与 `ascf-project/entry/src/main/module.json5` 对照时的参考索引。**不应在开场或普通回复中主动罗列整表**；仅当用户提及某项权限、询问权限标识，或需要新增/核对配置字段时，检索对应行并给出必要信息。

| 分类 | 权限用途 | 权限标识 |
| --- | --- | --- |
| 位置 | 获取设备模糊位置信息 | `ohos.permission.APPROXIMATELY_LOCATION` |
| 位置 | 获取设备位置信息 | `ohos.permission.LOCATION` |
| 位置 | 在后台运行时获取设备位置信息 | `ohos.permission.LOCATION_IN_BACKGROUND` |
| 音乐和音频 | 修改用户公共目录的音频文件 | `ohos.permission.WRITE_AUDIO` |
| 音乐和音频 | 读取用户公共目录的音频文件 | `ohos.permission.READ_AUDIO` |
| 设备发现和连接 | 不同设备间的数据交换 | `ohos.permission.DISTRIBUTED_DATASYNC` |
| 设备发现和连接 | 允许接入并使用星闪功能 | `ohos.permission.ACCESS_NEARLINK` |
| 设备发现和连接 | 接入蓝牙并使用蓝牙能力 | `ohos.permission.ACCESS_BLUETOOTH` |
| 相机 | 使用相机 | `ohos.permission.CAMERA` |
| 通讯录 | 读取联系人数据 | `ohos.permission.READ_CONTACTS` |
| 通讯录 | 添加、移除或更改联系人数据 | `ohos.permission.WRITE_CONTACTS` |
| 图片和视频 | 读取用户公共目录的图片或视频文件 | `ohos.permission.READ_IMAGEVIDEO` |
| 图片和视频 | 允许应用保存图片、视频到用户公共目录 | `ohos.permission.SHORT_TERM_WRITE_IMAGEVIDEO` |
| 图片和视频 | 修改用户公共目录的图片或视频文件 | `ohos.permission.WRITE_IMAGEVIDEO` |
| 图片和视频 | 访问用户媒体文件中的地理位置信息 | `ohos.permission.MEDIA_LOCATION` |
| 文件夹（仅 2in1 设备可申请） | 允许应用访问公共目录下的 Documents 目录 | `ohos.permission.READ_WRITE_DOCUMENTS_DIRECTORY` |
| 文件夹（仅 2in1 设备可申请） | 允许应用访问公共目录下 Download 目录及子目录 | `ohos.permission.READ_WRITE_DOWNLOAD_DIRECTORY` |
| 文件夹（仅 2in1 设备可申请） | 允许应用访问公共目录下 Desktop 目录及子目录 | `ohos.permission.READ_WRITE_DESKTOP_DIRECTORY` |
| 截屏 | 允许应用获取屏幕图像 | `ohos.permission.CUSTOM_SCREEN_CAPTURE` |
| 麦克风 | 使用麦克风 | `ohos.permission.MICROPHONE` |
| 剪切板 | 允许应用读取剪贴板 | `ohos.permission.READ_PASTEBOARD` |
| 日历 | 读取所有的日历信息 | `ohos.permission.READ_WHOLE_CALENDAR` |
| 日历 | 读取日历信息 | `ohos.permission.READ_CALENDAR` |
| 日历 | 添加、移除或更改日历活动 | `ohos.permission.WRITE_CALENDAR` |
| 运动数据 | 读取用户当前的运动状态 | `ohos.permission.ACTIVITY_MOTION` |
| 跨应用关联 | 读取开放匿名设备标识符 | `ohos.permission.APP_TRACKING_CONSENT` |
| 身体传感器 | 读取用户的健康数据 | `ohos.permission.READ_HEALTH_DATA` |
| 其他权限 | 发送短信 | `ohos.permission.SEND_MESSAGES` |
| 其他权限 | 接收和处理短信 | `ohos.permission.RECEIVE_SMS` |
| 其他权限 | 接听来电 | `ohos.permission.ANSWER_CALL` |

### 第二步：声明工程侧同一组设备权限

第一步门禁通过后，在 Taro 工程的 `ascf-project/entry/src/main/module.json5` 中，检查并通过 **`module.requestPermissions`** 声明与 HarmonyOS开发者中心 “设备权限调用”**完全相同**的权限集合。

- 以第一步取得的已确认清单确定每个声明项的 `name`，结合真实用途与现有工程规范核对所需的理由资源及使用场景字段；修改前展示“HarmonyOS开发者中心 权限 → 权限标识 → 业务用途 → 工程已有/待新增/存在差异”的逐项对照。信息不足时回到第一步补问，不凭协议 HTTPS 地址推断权限。
- 逐项核对权限名称；云侧已配置而工程漏配、工程多配或名称不一致，都应先修正一致性后再运行。
- 同步核对每项权限的真实使用理由与隐私材料；不能以泛化文案掩盖实际用途。
- 此处的 `ascf-project` 是 Taro 工程维护的工程配置；不应在 `npm run build:ascf` 生成的业务目录中补写同类配置来规避问题。

#### 示例：向 `module.requestPermissions` 注入权限声明

以下以定位权限为例，展示声明在 `ascf-project/entry/src/main/module.json5` 中的嵌套位置。权限声明的 `name` 应根据用户在第一步确认的权限名称，查阅上方“设备权限参考表（按需查阅，不主动展示）”取得对应权限标识；示例中的 `ohos.permission.LOCATION` 来自表中“获取设备位置信息”条目。仅在确认 HarmonyOS开发者中心 已配置该权限且业务确实需要时使用，其他权限同样按已确认清单查询对应条目，不默认套用定位权限，也不主动展示整张参考表。

```json5
{
  "module": {
    "requestPermissions": [
      {
        "name": "ohos.permission.LOCATION",
        "reason": "$string:reason_location",
        "usedScene": {
          "abilities": [
            "EntryAbility"
          ],
          "when": "inuse"
        }
      }
    ]
  }
}
```

- 将权限对象合并到现有 `module.requestPermissions` 数组中；字段不存在时在 `module` 下新增。按 `name` 核对已有声明，避免重复添加；不要用示例覆盖整个 `module.json5` 或现有权限数组。
- `reason` 引用的 `reason_location` 必须在 entry 模块的字符串资源中存在，文案应说明实际业务使用定位权限的理由。
- `usedScene.abilities` 应填写工程中实际使用该权限的 Ability 名称；`EntryAbility` 和 `when: "inuse"` 是本示例的使用场景，应按实际工程核对。

### 第三步：在 Taro 源码入口接入隐私组件

在 `./src/app.ts` 或经用户确认的其他应用入口文件中，增加对应隐私组件的 `componentDidMount` 接入逻辑。

#### 已验证示例：在 `src/app.ts` 监听隐私状态

以下示例来自已验证的 Taro React 应用入口。它仅在 ASCF 分支注册隐私状态监听，保留其他端原有逻辑：

```tsx
import React from 'react'
import Taro from '@tarojs/taro'
import './app.scss'

type PrivacyStateResult = {
  resultType?: string
  appIndex?: number
  [key: string]: unknown
}

type AscfTaro = typeof Taro & {
  onPrivacyStateChanged?: (
    callback: (res: string | PrivacyStateResult) => void
  ) => void
}

class App extends React.Component {
  componentDidMount() {
    if (process.env.TARO_ENV === 'ascf') {
      const ascfTaro = Taro as AscfTaro
      console.info(
        '[privacy] onPrivacyStateChanged type:',
        typeof ascfTaro.onPrivacyStateChanged
      )

      if (typeof ascfTaro.onPrivacyStateChanged !== 'function') {
        console.warn('[privacy] ASCF runtime 未注入 onPrivacyStateChanged')
        return
      }

      ascfTaro.onPrivacyStateChanged(this.handlePrivacyStateChanged)
      console.info('[privacy] onPrivacyStateChanged 已注册')
    }
  }

  handlePrivacyStateChanged = (res: string | PrivacyStateResult) => {
    try {
      const resObj: PrivacyStateResult =
        typeof res === 'string' ? JSON.parse(res) : res

      console.info('onPrivacyStateChanged:', JSON.stringify(resObj))

      // 仅建议调试阶段保留；上线时避免每次状态变化都打断用户。
      Taro.showModal({
        title: '隐私状态已变化',
        content: `resultType=${resObj.resultType ?? ''}\nappIndex=${resObj.appIndex ?? ''}`,
        showCancel: false
      })
    } catch (err) {
      console.error('onPrivacyStateChanged fail', err)
    }
  }

  render() {
    return this.props.children
  }
}

export default App
```

- 示例中的 `Taro.showModal` 仅用于调试观察状态变化；上架前应移除或替换为不打扰用户的业务处理。
- `PrivacyStateResult` 仅声明当前示例需要观察的字段；用户需要依赖其他字段时，应以实测返回值与对应知识库原文为准。
- 保持现有应用生命周期、页面逻辑和多端分支不受影响；如仅需 ASCF 平台，应使用 `process.env.TARO_ENV === 'ascf'` 包裹 ASCF 专属逻辑。
- 先根据用户实际需要的权限和现有工程结构确认组件参数与调用时机，再一次只改一个调用链路节点。
- 用户未提供已验证的组件 API、参数或现有代码时，不凭记忆编造实现；先请求其补充代码或检索对应知识库原文。
- 隐私同意前不得抢先进行账号、支付、预下单或其他处理个人信息的调用。

- 参考链接：https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/store-privacy#%E6%9C%AA%E4%B8%8A%E6%9E%B6%E5%BA%94%E7%94%A8%E6%8E%A5%E5%85%A5%E9%9A%90%E7%A7%81%E7%AE%A1%E7%90%86%E6%9C%8D%E5%8A%A1

### 第四步：按调试或上架目标核验权限卡片

完成前三步后，先检查用户在此前会话中是否已明确当前目标为“调试”或“上架”：已明确时，直接进入对应分支，不再向用户重复询问；只有此前未说明或目标仍不明确时，才通过 `question` 询问用户。无论目标是否已明确，都必须先完成第一步 HarmonyOS开发者中心 配置及具体权限清单确认。

#### 调试：预置隐私链接信息

对于尚未上架应用市场的应用或元服务，可通过手动预置隐私链接信息模拟接入隐私托管与隐私管理服务。**这组 URL 与 `module.metadata` 配置仅用于本机 Debug 调试。**预置完成后，打开应用会弹出统一隐私弹框，并可用于调试隐私链接查询、隐私签署状态查询及撤销同意记录等能力。

此时才通过 `question` 补问尚缺的真实隐私协议 HTTPS 地址及按需使用的用户协议地址。索取调试隐私协议链接时，沿用前文单选格式，但题目明确写为：“本地调试需要真实隐私协议 HTTPS 地址：有链接请选【其他】，并直接填写在【其他】后面的输入栏中；没有链接请选择【没有链接】。”普通 `options` 只传“没有链接”，【其他】使用卡片自动附加的输入项。已提供并核验有效的地址直接复用。

**本地调试缺少真实地址时必须终止：**用户在 `question` 中选择本地调试，但在链接问卷中选择“没有链接”，或回答后仍未提供真实隐私协议 HTTPS 地址时，立即停止本轮后续接入，不填写调试 `metadata`，不继续构建、安装或验证，不反复等待用户补配。空值、非 HTTPS 地址、示例域名（如 `https://www.example.com/`）、占位地址，以及仅表示“有链接”但未提交 URL 的回答，均不满足此条件；不得用示例链接或自行编造的地址继续执行。可选用户协议地址未提供，不单独触发本条终止条件。

**终止后的主子代理交接：**子代理保留未执行待办的未完成状态，向主 Agent 返回“本地调试前置未完成：缺少真实隐私协议 HTTPS 地址”，说明当前工程与已完成阶段，并返回可操作的隐私协议配置指引：

1. 进入 [HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/)，与工程 `appId` 对应的元服务，核对实际业务的隐私说明与协议配置。
2. 按[配置隐私政策（元服务）](https://developer.huawei.com/consumer/cn/doc/app/agc-help-privacy-policy-atomic-0000002317135133)完成所需配置，取得真实隐私协议 HTTPS 地址；设备权限调用协议也缺失时，同时返回第一步的创建、保存和记录链接步骤。
3. 配置完成后，请开发者通过【其他】输入栏提交用于本地调试的真实隐私协议 HTTPS 地址，并说明协议用途。主 Agent 必须将以上操作步骤及官方链接展示给用户后结束本轮，不能只回复“缺少链接”；待开发者补齐后，再重新委派子代理核验并继续。

调试链接用于 `module.metadata`，HarmonyOS开发者中心 具体权限清单用于 `module.requestPermissions`，两类资料必须分别核验；取得调试链接不能替代权限清单确认或使第一步门禁自动通过。本节核验的是实际隐私协议 HTTPS 地址，不直接套用第一步设备权限调用协议的 URL 前缀规则，也不能仅因已取得设备权限调用协议链接就自动视为调试隐私协议地址已就绪。

正式上架时，**不要**在 `module.json5` 中复制本节的预置链接字段，也**不要**将第一步 HarmonyOS开发者中心 中生成的“设备权限调用”协议链接复制到这些字段；正式版本应以 HarmonyOS开发者中心 云侧的隐私托管与审核配置为准。

在 `ascf-project` 代码工程中，打开 `type` 为 `entry` 的模块，编辑 `entry/src/main/module.json5`；在 `module` 中添加 `metadata`。四个字段的值均为字符串：

| 字段名称 | 字段解释 | 是否必填 |
| --- | --- | --- |
| `appgallery_privacy_hosted` | 是否启用统一隐私弹框；值为 `1` 表示启用，其他值表示不启用 | 是 |
| `appgallery_privacy_link_privacy_statement` | 隐私协议 HTTPS URL，在隐私弹框中展示 | 是 |
| `appgallery_privacy_link_user_agreement` | 单个用户协议 HTTPS URL，在隐私弹框中展示；由开发者自行部署并填写其 Web 地址，华为平台不生成也不专门提供该地址 | 否 |
| `appgallery_privacy_link_user_agreements` | 多个用户协议的 JSON 文件引用；JSON 存在 entry 模块的 `resources/rawfile` 中 | 否，起始版本 5.0.2(14) |

示例：

```json5
{
  "module": {
    "name": "entry",
    "type": "entry",
    "description": "$string:module_desc",
    // ...
    "metadata": [
      {
        "name": "appgallery_privacy_hosted",
        "value": "1"
      },
      {
        "name": "appgallery_privacy_link_privacy_statement",
        "value": "https://www.example.com/" // 必须为 HTTPS 链接
      },
      {
        "name": "appgallery_privacy_link_user_agreement",
        "value": "https://www.example.com/" // 必须为 HTTPS 链接
      },
      {
        "name": "appgallery_privacy_link_user_agreements",
        "value": "../ets/resources/privacyLinkUserAgreements/link_user_agreements.json"
      }
      // ...
    ]
  }
}
```

多个用户协议时，使用 `appgallery_privacy_link_user_agreements`，并将 JSON 文件放在 entry 模块的 `resources/rawfile` 文件夹；此字段存在时，`appgallery_privacy_link_user_agreement` 的单个协议链接不生效。JSON 内容示例：

```json
{
  "user_agreement_Infos": [
    {
      "name": "用户协议1",
      "url": "https://xxxx"
    },
    {
      "name": "用户协议2",
      "url": "https://xxxx"
    }
  ]
}
```

仅有一个用户协议 URL 时，无需配置 `appgallery_privacy_link_user_agreements`，也无需创建 `link_user_agreements.json`。

真机调试前，确认设备上的华为应用市场可正常使用且网络连通；使用 `hdc` 从本地文件安装应用后，再验证统一隐私弹框和隐私管理服务接口。

#### 上架：以云侧配置为准

核对 HarmonyOS开发者中心 隐私说明、隐私声明托管、用户协议、权限使用理由、软件包权限和实际业务行为一致，并以 HarmonyOS开发者中心 当前审核提示为准。


### 第五步：重新构建、编译与真机验证

在 Taro 源工程根目录依次执行：

```bash
npm run build:ascf
npm run dev:ascf
npm run run:ascf
```

- `npm run build:ascf`：根据最新 Taro 源码和 `ascf-project` 配置重新生成 ASCF 工程。
- `npm run dev:ascf`：重新编译 ASCF 工程。
- `npm run run:ascf`：将最新产物推送真机；调试权限卡片或真实权限调用时必须执行。

如构建或真机校验失败，先回查 HarmonyOS开发者中心 权限与 `module.json5` 是否完全一致、隐私组件是否放在正确入口、以及本轮是否确实重新执行了三条命令。

## 排查顺序

1. 先核对 HarmonyOS开发者中心 “设备权限调用”的已配置权限清单。
2. 再逐项对照 `ascf-project/entry/src/main/module.json5` 的权限声明。
3. 再检查 `src/app.ts` 或指定入口的 `componentDidMount` 是否在 ASCF 分支和正确生命周期中执行。
4. 按调试/上架目标核验权限卡片或 HarmonyOS开发者中心 隐私材料。
5. 重新执行构建、编译、推送真机全链路后复测。

## 安全与边界

- 不复制其他产品的隐私政策，不在技能包、日志或示例中写入真实用户个人信息。
- 业务、数据处理或权限发生变化时，必须同步更新 HarmonyOS开发者中心 配置、工程声明与隐私材料。
- 发布规则与 HarmonyOS开发者中心 页面可能更新，正式提交前以华为官方最新文档和 HarmonyOS开发者中心 实际提示为准。

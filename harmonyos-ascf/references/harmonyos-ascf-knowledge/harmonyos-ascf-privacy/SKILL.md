---
name: harmonyos-ascf-privacy
description: >-
  Sub-skill：ASCF 框架元服务接入华为隐私生态能力，涵盖 HarmonyOS开发者中心 云侧设备权限配置、工程权限声明、ASCF 源码入口接入隐私组件、调试/上架核验以及 devecocli build 编译验证。适用于隐私托管、隐私协议弹窗、has.getPrivacySetting、has.onPrivacyStateChanged、needAuthorization 等问题。仅由 harmonyos-ascf-knowledge 在 ASCF 上下文中通过 Read 加载，不单独作为顶层入口。不扩展到无文档依据的其他隐私能力或泛原生 HarmonyOS 接入。
---

# Skill: harmonyos-ascf-privacy

**Sub-skill of `harmonyos-ascf-knowledge`。** 由主技能在命中 ASCF 隐私权限专题后加载本文件。

ASCF 元服务隐私生态接入按以下 **五步工作流** 执行：

1. **第一步：开场与 HarmonyOS开发者中心 云侧设备权限配置门禁** — 确认 HarmonyOS开发者中心“设备权限调用”已配置本元服务所需权限；未配置先引导配置，禁止跳过门禁。
2. **第二步：声明工程侧同一组设备权限** — 在 ASCF 工程 `entry/src/main/module.json5` 声明与云侧完全一致的权限集合。
3. **第三步：在 ASCF 源码入口接入隐私组件** — 在 `ascf/ascf_src/app.js` 等真实入口直接调用 `has.getPrivacySetting` / `has.onPrivacyStateChanged`，完成授权查询、变化监听和同意后的业务衔接。
4. **第四步：按调试或上架目标核验权限卡片** — 调试目标在 `module.json5` 预置隐私链接 `metadata`；上架目标以 HarmonyOS开发者中心 隐私托管与审核配置为准。
5. **第五步：重新构建、编译与真机验证** — 在 ASCF 工程根目录执行 `devecocli build` 编译，并推送真机验证隐私弹框与授权链路。

## 能力范围

本技能指导 ASCF 原生工程接入隐私权限能力。已验证的主链路：先在 HarmonyOS开发者中心 云侧配置所需的设备权限，
再在 ASCF 工程 `entry/src/main/module.json5` 声明与云侧完全一致的权限；随后在 ASCF 源码入口
调用隐私组件，按调试或上架目标完成核验，最后执行 `devecocli build` 编译并推送真机。

本技能只约束客户端侧配置、ASCF 源码接入与验证，不实现隐私托管后台、审核材料代办或业务服务端。
不得直接改动构建产物中的 ASCF 业务代码。

## 核心规则

- 云侧“设备权限调用”配置与 `module.json5` 中声明的权限必须保持一致；运行时会校验两者，不一致时不得继续按“已接入”处理。
- 隐私组件应从 ASCF 源码入口（`ascf/ascf_src/app.js` 或其他真实入口文件，详见 `reference/App.md` / `reference/Page.md`）接入；不得把最终修复写入构建产物（如 `entry/src/main/resources/rawfile`）或会被覆盖的生成目录。
- 应在用户同意隐私声明后，再进入需要处理个人信息或申请敏感权限的业务逻辑；平台负责隐私协议弹窗，不新增自定义隐私弹窗或重复弹窗。
- ASCF 源码变更后必须重新执行 `devecocli build`（详见第五步）。

## 接入工作流

### 第一步：开场、HarmonyOS开发者中心 云侧权限配置与门禁

建议欢迎词：

> 您好，欢迎进入 ASCF 框架的华为隐私权限生态能力接入阶段。我可以协助您完成 ASCF 元服务的隐私权限接入，并将依次核对 HarmonyOS开发者中心 云侧权限、工程权限声明、ASCF 源码入口调用和真机/上架验证。请先对照以下步骤，确认是否已在 HarmonyOS开发者中心 平台完成当前元服务所需的隐私权限配置，并一次性反馈各项状态：“已满足 / 未满足 / 待确认”。

以下两条仅规定 **HarmonyOS开发者中心 云侧隐私权限申请与配置步骤的呈现方式**，不替代步骤本身的技术内容，也不等同于后续依据用户自检结果进行的前置门禁判断。

- **必须**先在正文中展示欢迎词，再将下列步骤**逐项完整呈现给用户**（含官方指导链接），之后才能询问配置状态或是否继续接入隐私权限。**严禁**将步骤清单放入 `question` 的 `options` / `description` 中代替正文展示。
- 每项步骤须独立成段，标明序号，并附对应官方链接。无论用户是否已配置，开场都须完整展示；不得等用户回答“未满足”或“待确认”后才补充步骤。

#### HarmonyOS开发者中心 平台隐私权限申请与配置步骤（开场须逐项原样展示）

1. **进入当前元服务。**登录 [HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/)，进入“应用管理”页面，左上角筛选要发布的元服务。

2. **配置设备权限调用协议。** 在左侧导航选择 **元服务上架 → 协议服务**，点击**新建协议**按钮，将协议类型设为 **设备权限调用**，并按实际业务填写需要声明的权限。官方指导：[配置隐私说明](https://developer.huawei.com/consumer/cn/doc/doccenter-submission/agc-help-privacy-policy-atomic-0000002317135133)。

3. **保存配置并记录协议链接。 **保存并生成协议链接，将其作为后续调试与交付核验的依据。链接形态例如：`https://agreement-drcn.hispace.dbankcloud.cn/index.html?lang=zh&agreementId=xxxxxxx`。官方指导：[配置隐私说明](https://developer.huawei.com/consumer/cn/doc/doccenter-submission/agc-help-privacy-policy-atomic-0000002317135133)。

配置的权限必须来自真实业务场景；不申请暂未使用的敏感权限、受限开放权限或冗余权限。权限使用理由应准确反映实际用途，参见[权限使用理由文案规范](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/declare-permissions#权限使用理由的文案内容规范)。

#### 自检结果与前置门禁

完整展示上述内容后，再通过 `question` 请用户一次性反馈各步骤的“已满足 / 未满足 / 待确认”状态。

- 用户确认配置完成后，必须通过 `question` 向用户索取 HarmonyOS开发者中心 生成的隐私协议链接，并询问配置了哪些协议及其中具体声明的设备权限（权限名称或 `ohos.permission.*` 标识、业务用途），用于后续填写 `entry/src/main/module.json5` 中的 `module.requestPermissions`。已提供的内容直接复用，缺少链接或具体权限清单时继续补问，不能仅凭“已配置”进入第二步。
- 校验用户提交的 HarmonyOS开发者中心 隐私协议链接：实际 URL 必须以 `https://agreement-drcn.hispace.dbankcloud.cn/index.html` 为前缀。用户以 Markdown 链接提交时，应检查链接目标地址，而非显示文字；不能仅凭地址中包含该域名判定通过。
- 链接不符合上述前缀要求时，明确提示“请提供 HarmonyOS开发者中心 生成的、以 `https://agreement-drcn.hispace.dbankcloud.cn/index.html` 开头的隐私协议链接”，等待用户重新提交并再次校验；校验通过前不得进入第二步。此规则仅针对本步骤收集的 HarmonyOS开发者中心 协议链接。
- 用户确认全部满足、具体权限清单已取得且协议链接前缀校验通过时，简要记录已配置的权限清单与协议链接，进入第二步。
- 用户在前置 `question` 中确认必需云侧配置“未配置 / 未满足”时，终止本轮接入，不进入第二步，不继续修改工程、编译或安装，不反复等待配置完成；待确认项不能视为已满足。
- 终止时保留未执行待办的未完成状态，返回当前能力与工程、用户反馈的缺失项、已完成阶段及对应云侧配置步骤，保留控制台入口、操作顺序、官方链接，以及配置完成后需反馈的协议链接与权限清单。由子代理执行时，必须交回主 Agent 完整展示；由主 Agent 直接执行时，直接展示给用户后结束本轮。不能只返回文档路径或一句“请先配置”；用户完成配置后再核验继续。
- 当用户个人信息处理或敏感权限调用等场景发生变动时，请及时更新隐私政策。如实际情况与本隐私政策中内容不符，您将承担由此产生的法律责任及风险。

补充参考：[元服务隐私声明托管](https://developer.huawei.com/consumer/cn/doc/app/agc-help-privacy-policy-atomic-0000002317135133)。

#### 隐私协议链接问卷格式

需要通过 `question` 索取隐私协议链接时，使用单选（`multiple: false`），并将链接与具体权限清单分开询问；已提供且核验有效的链接直接复用。

- **题目必须写明**：“请提供 HarmonyOS开发者中心 生成的隐私协议链接：有链接请选【其他】，并直接填写在【其他】后面的输入栏中；没有链接请选择【没有链接】。”
- 用户可见的两项为 **【没有链接】** 和 **【其他】（自由输入链接）**。普通 `options` 只传“没有链接”，【其他】使用卡片自动附加的输入项，不重复添加同名普通选项，也不用“有链接”代替实际 URL 输入。
- 选择【没有链接】时，按上文云侧前置未完成分支终止本轮，将进入当前元服务、创建设备权限调用协议、保存并记录链接的操作步骤及官方链接交由主 Agent 展示；主 Agent 直接执行时自行展示。提交链接后按本步骤 URL 规则校验，无效链接按同一格式补问，校验通过前不继续。
- 本地调试所需的隐私协议 HTTPS 地址使用相同选项与输入方式，但题目和校验规则遵循第四步，不把设备权限调用协议链接与调试隐私协议地址混为一谈。

#### 设备权限参考表（按需查阅，不主动展示）

本表是 HarmonyOS开发者中心“设备权限调用”与 `entry/src/main/module.json5` 对照时的参考索引。**不应在开场或普通回复中主动罗列整表**；仅当用户提及某项权限、询问权限标识，或需要新增/核对配置字段时，检索对应行并给出必要信息。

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

第一步门禁通过后，在 ASCF 工程（入口模块 `type` 为 `entry`）的 `entry/src/main/module.json5` 中，检查并通过 **`module.requestPermissions`** 声明与 HarmonyOS开发者中心 “设备权限调用”**完全相同**的权限集合。

- 以第一步取得的已确认清单确定每个声明项的 `name`，结合真实用途与现有工程规范核对所需的理由资源及使用场景字段；修改前展示“HarmonyOS开发者中心 权限 → 权限标识 → 业务用途 → 工程已有/待新增/存在差异”的逐项对照。信息不足时回到第一步补问，不凭协议 HTTPS 地址推断权限。
- 逐项核对权限名称；云侧已配置而工程漏配、工程多配或名称不一致，都应先修正一致性后再运行。
- 同步核对每项权限的真实使用理由与隐私材料；不能以泛化文案掩盖实际用途。
- 此处的 `entry/src/main/module.json5` 是开发者维护的工程配置；不应在构建生成目录中补写同类配置来规避问题。

#### 示例：向 `module.requestPermissions` 注入权限声明

以下以定位权限为例，展示声明在 `entry/src/main/module.json5` 中的嵌套位置。权限声明的 `name` 应根据用户在第一步确认的权限名称，查阅上方“设备权限参考表（按需查阅，不主动展示）”取得对应权限标识；示例中的 `ohos.permission.LOCATION` 来自表中“获取设备位置信息”条目。仅在确认 HarmonyOS开发者中心 已配置该权限且业务确实需要时使用，其他权限同样按已确认清单查询对应条目，不默认套用定位权限，也不主动展示整张参考表。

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

### 第三步：在 ASCF 源码入口接入隐私组件

在 `ascf/ascf_src/app.js`（或经用户确认的其他 ASCF 应用入口文件）中，通过 `App()` 注册时接入隐私状态监听与查询。`ascf/ascf_src` 是 ASCF 框架源码目录，编译后会打包进 rawfile 产物；只改源码，不改产物。

#### 参考实现：一次注册监听，回前台查询状态

以下示例依据本地 `reference/App.md`、`reference/隐私.md` 编写，只做 JavaScript 模拟验证，不代表已通过 ASCF 编译或真机验证。合入现有 `App()`，保留原有生命周期逻辑，不新增第二次 `App()` 注册。业务方法是明确的接入位置，需替换为工程实际逻辑。

```javascript
// 在 ascf/ascf_src/app.js 的现有 App 中合入
App({
  // 当前是否已确认隐私同意
  privacyAgreed: false,
  // 监听注册标记，避免重复注册
  privacyListenerRegistered: false,
  // 查询和事件的顺序标记，忽略过时查询
  privacyRevision: 0,
  // 本次应用实例是否已启动业务初始化
  privacyBusinessStarted: false,

  onLaunch() {
    this.registerPrivacyStateChanged()
  },
  onShow() {
    this.queryPrivacySetting()
  },
  // 应用实例内只注册一次监听
  registerPrivacyStateChanged() {
    if (this.privacyListenerRegistered) return
    has.onPrivacyStateChanged((res) => {
      console.info('onPrivacyStateChanged:', res);  
      this.privacyRevision += 1
      let resObj
      try {
        // API 文档约定返回 JSON 字符串
        resObj = JSON.parse(res)
        if (!resObj || typeof resObj.resultType !== 'number') {
          throw new Error('隐私事件缺少有效的 resultType')
        }
      } catch (err) {
        this.applyPrivacyState(false)
        console.error('隐私事件解析失败', err)
        return
      }
      this.applyPrivacyState(resObj.resultType === 1)
    })
    this.privacyListenerRegistered = true
  },
  // 首次显示及回到前台时刷新状态
  queryPrivacySetting() {
    const revision = ++this.privacyRevision
    this.applyPrivacyState(false)
    has.getPrivacySetting({
      success: (res) => {
        console.info('getPrivacySetting success', res);  
        if (revision !== this.privacyRevision) return
        if (!res || typeof res.needAuthorization !== 'boolean') {
          this.applyPrivacyState(false)
          console.error('隐私查询缺少有效的 needAuthorization')
          return
        }
        this.applyPrivacyState(res.needAuthorization === false)
      },
      fail: (err) => {
        console.error('getPrivacySetting fail', err)
        if (revision === this.privacyRevision) this.applyPrivacyState(false)
      },
      complete: (res) => {
        console.info('getPrivacySetting complete', res);
      }
    })
  },
  // 统一更新状态，同一应用实例只启动一次业务初始化
  applyPrivacyState(agreed) {
    this.privacyAgreed = agreed
    if (!agreed || this.privacyBusinessStarted) return
    this.privacyBusinessStarted = true
    this.startPrivacyBusiness()
  },
  // 接入工程实际初始化逻辑；异步失败和重试沿用业务自身处理
  startPrivacyBusiness() {
    // 在此衔接用户需要的登录或业务初始化
  }
})
```

- `onLaunch` 在 ASCF 初始化完成时全局触发一次，适合集中注册监听；`onShow` 在首次显示及回前台时触发，适合刷新查询。文档未规定只能在 `onShow` 注册；若实际工程选择 `onShow` 注册，先调用带注册标记的 `registerPrivacyStateChanged()`，再查询，避免每次回前台重复注册。监听跨前后台的实际行为仍需真机验证。
- `onPrivacyStateChanged` 的回调按 API 文档是 **JSON 字符串**，应先 `JSON.parse(res)`；不能描述为“通常已经是对象、偶尔才是字符串”。只有目标运行时证据表明存在对象返回时，才增加兼容分支。
- 查询负责覆盖“此前已经同意”的状态，监听负责后续变化；仅监听并打印日志不是完整业务接入。`complete` 在查询失败时也会执行，不能以字段取反推定已同意。
- `privacyRevision` 防止旧查询覆盖新事件或新查询；`privacyBusinessStarted` 只防止本实例重复启动初始化，不代表后续一直有授权。每次发起依赖同意的操作前都需检查 `privacyAgreed`；状态变为未同意时，现有持续业务需按实际能力停止，不能只靠此初始化示例完成停止或重试。
- `has.getEnterOptionsSync()` 读取启动/进入参数（见 `reference/生命周期.md`），不是隐私监听前置。若结果没有使用，示例无需调用。
- 用户提供的 `has.showModal` 用于显示调试结果，不是平台隐私托管弹窗，也不能代替授权。正式接入示例不添加该调试弹窗；调试时展示对象应使用 `JSON.stringify(resObj)`，直接字符串拼接对象会得到 `[object Object]`。
- 当前文档未给出取消监听接口，不臆造 `has.offPrivacyStateChanged`。业务回调使用箭头函数以保留 App 的 `this`；普通 `function` 回调仅打印结果时没有这一问题，但不能据此假设其中的 `this` 就是 App。

依据：[App 生命周期](../reference/App.md)、[隐私 API](../reference/隐私.md)、[隐私托管](../reference/隐私托管.md)、[启动参数](../reference/生命周期.md)。

### 第四步：按调试或上架目标核验权限卡片

先确认用户当前目标是“调试”还是“上架”；已明确的目标直接复用，尚未明确时通过 `question` 询问。两种分支都必须先通过第一步 HarmonyOS开发者中心 配置及具体权限清单门禁。

#### 调试：预置隐私链接信息

先通过 `question` 索取尚缺的真实隐私协议 HTTPS 地址。题目必须写明：“本地调试需要真实隐私协议 HTTPS 地址：有链接请选【其他】，并直接填写在【其他】后面的输入栏中；没有链接请选择【没有链接】。”使用单选，普通 `options` 只传“没有链接”，保留卡片自动附加的【其他】输入项；已提供且核验有效的地址直接复用。

**缺少真实地址时必须终止：**用户选择本地调试，但选择“没有链接”或回答后仍未提供真实隐私协议 HTTPS 地址时，立即停止后续接入，不填写调试 `metadata`，不继续构建、安装或验证，不反复等待补配。空值、非 HTTPS 地址、示例或占位地址，以及仅表示“有链接”但未提交 URL 的回答均不满足条件；不得自行编造链接继续。可选用户协议地址未提供不单独触发本条终止。

**终止时必须返回配置操作流程：**说明“本地调试前置未完成：缺少真实隐私协议 HTTPS 地址”、当前工程与已完成阶段，保留未执行待办，并返回以下指引。子代理将指引交回主 Agent 完整展示，主 Agent 直接执行时直接展示给用户后结束本轮，不能只回复“缺少链接”：

1. 进入 [HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/)，与工程 `appId` 对应的元服务，核对实际业务的隐私说明与协议配置。
2. 按[配置隐私政策（元服务）](https://developer.huawei.com/consumer/cn/doc/app/agc-help-privacy-policy-atomic-0000002317135133)完成所需配置，取得真实隐私协议 HTTPS 地址；设备权限调用协议也缺失时，同时返回第一步的创建、保存和记录链接步骤。
3. 配置完成后通过【其他】提交用于调试的真实隐私协议 HTTPS 地址及协议用途，再由 Agent 核验继续；不立即重新委派或轮询。

调试链接用于 `module.metadata`，权限清单用于 `module.requestPermissions`，两者分别核验。本节不直接套用第一步设备权限调用协议的 URL 前缀规则，也不能把已取得该协议链接自动视为调试隐私协议地址已就绪。

对于尚未上架应用市场的元服务，可在 ASCF 工程 `entry/src/main/module.json5` 的 `module` 节点添加 `metadata` 预置隐私链接信息，模拟接入隐私托管与隐私管理服务。**这组 URL 与 `module.metadata` 配置仅用于本机 Debug 调试。** 正式上架时不要保留这些预置字段。字段说明见下表：

| 字段名称 | 字段解释 | 是否必填 |
| --- | --- | --- |
| `appgallery_privacy_hosted` | 是否启用统一隐私弹框；值为 `1` 表示启用 | 是 |
| `appgallery_privacy_link_privacy_statement` | 隐私协议 HTTPS URL，在隐私弹框中展示 | 是 |
| `appgallery_privacy_link_user_agreement` | 单个用户协议 HTTPS URL | 否 |
| `appgallery_privacy_link_user_agreements` | 多个用户协议的 JSON 文件引用（放 entry 模块 `resources/rawfile`） | 否，起始版本 5.0.2(14) |

真机调试前，确认真机上之前的本地调试元服务已经卸载。

**每一次隐私权限调试，推包前必须通过 CLI 卸载元服务：**Agent 将 `{deviceId}` 替换为当前调试真机的设备 ID，将 `{bundleName}` 替换为当前工程的实际包名，执行以下命令。首次调试、重复调试和失败后重新推包均需执行，不能复用上一轮的卸载结果。

```text
hdc -t {deviceId} shell bm uninstall -n {bundleName}
```

命令不限定 Shell。返回 `uninstall bundle successfully.` 后继续推包安装；执行失败时报告实际结果，不按卸载成功处理。

#### 上架：以云侧配置为准

核对 HarmonyOS开发者中心 隐私说明、隐私声明托管、用户协议、权限使用理由、软件包权限和实际业务行为一致，并以 HarmonyOS开发者中心 当前审核提示为准。

### 第五步：重新构建、编译与真机验证

在 **ASCF 工程根目录**按 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`） 的环境检查与构建流程执行编译；需要清理旧产物时先执行 `devecocli build clean`，成功后再构建：

```bash
devecocli build
```

- `devecocli build`：根据最新 ASCF 源码和工程配置编译并构建元服务产物；源码变更后必须重新执行。发布正式包时使用 `devecocli build --product default --build-mode release`，其中 `default` 替换为工程实际 product，详细说明见 [发布元服务](../reference/发布元服务.md) 与 共享技能 `deveco-cli`（`harmonyos-shared-skills/deveco-cli/SKILL.md`）。
- 真机验证：每一次隐私权限调试均按“构建完成 → CLI 卸载元服务 → 推包并安装 → 启动验证”的顺序执行，卸载命令见第四步；每次重新推包前都必须重新执行卸载。验证隐私协议托管弹窗、授权状态查询与变化监听是否按预期工作；调试权限卡片或真实权限调用时必须真机验证。

如构建或真机校验失败，先回查 HarmonyOS开发者中心 权限与 `module.json5` 是否完全一致、隐私组件是否放在正确入口（确认是 `ascf/ascf_src` 下源码而非构建产物）、以及本轮是否确实重新执行了 `devecocli build`。

## 排查顺序

若问题是“接入后真机调试看不到隐私弹窗”，先检查本轮推包前是否实际执行第四步的 CLI 卸载命令；重新推包复测时仍须完整执行第五步的固定顺序。仍未恢复时，继续以下排查：

1. 先核对 HarmonyOS开发者中心 “设备权限调用”的已配置权限清单。
2. 再逐项对照 `entry/src/main/module.json5` 的权限声明。
3. 再检查 `ascf/ascf_src/app.js` 或指定入口是否符合本技能第三步的接入位置与判断逻辑。
4. 按调试/上架目标核验权限卡片或 HarmonyOS开发者中心 隐私材料。
5. 重新在 ASCF 工程根执行 `devecocli build` 后复测。

## 与其他专题协作

- 需要实现静默登录时，回到主技能账号专题，加载 `harmonyos-ascf-login/SKILL.md`，将登录入口接在确认隐私同意之后；已有登录逻辑则复用，不额外引入后端对接。
- 需要定位能力时，回到主技能位置与地图专题，继续处理具体权限和定位 API。仅询问隐私接入时不主动增加登录或定位功能。
- 登录子技能要求补齐隐私接入时，本技能完成隐私部分后返回原登录步骤，不反复加载彼此。

## 验收与输出

根据实际环境验证下列场景；不能运行时明确列出未验证项：

| 场景 | 预期结果 |
|---|---|
| 首次进入、仍需授权 | 等待平台隐私流程，不提前启动依赖同意的业务，不重复弹窗 |
| 用户同意、事件返回有效 JSON | 解析成功，依赖同意的业务按预期启动 |
| 已同意用户再次进入 | 查询确认无需授权后继续，无需等待新的同意事件 |
| 查询失败、字段缺失、JSON 无效或非同意事件 | 不误判同意，错误可诊断，后续依赖同意的操作被阻止 |
| 查询和事件先后交错、重复通知、页面重新进入 | 不重复初始化、不使用过时状态覆盖新事件、不累积重复监听 |

收尾列出用户工程改动文件、平台配置待办、已验证结果和未验证项，并回到主技能输出引用依据与质量检查结果。引用本节主依据时使用实际读取的 `reference/` 文档路径；不要把知识库路径写成用户工程的改动位置。

## 安全与边界

- 不复制其他产品的隐私政策，不在技能包、日志或示例中写入真实用户个人信息。
- 业务、数据处理或权限发生变化时，必须同步更新 HarmonyOS开发者中心 配置、工程声明与隐私材料。
- 发布规则与 HarmonyOS开发者中心 页面可能更新，正式提交前以华为官方最新文档和 HarmonyOS开发者中心 实际提示为准。

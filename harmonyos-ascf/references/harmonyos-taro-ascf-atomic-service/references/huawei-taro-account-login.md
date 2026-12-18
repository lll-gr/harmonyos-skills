# 华为账号静默登录（ASCF 元服务）

## 能力范围

本资料只覆盖 **Taro 源工程编译为 ASCF 元服务后的华为账号静默登录**：用户无需点击“登录”按钮。业务代码必须在 Taro 源工程中调用 `Taro.login`；执行 `npm run build:ascf` 后，由 Taro 生成可用于 ASCF 元服务的登录实现，从而在元服务中获取文档所述的身份相关字段，例如 `openID`、`unionID`，以及可能返回的 `code`。

本资料采用固定编排：**前置条件确认 → Taro 源码开发 → 后置验收**。具体 API 参数、字段、错误码和版本约束必须以 [ASCF 知识库索引](../../harmonyos-ascf-knowledge/reference/INDEX.md) 和 [结构化路由清单](../../harmonyos-ascf-knowledge/reference/manifest.json) 指向的知识库原文为准。

**不在本资料范围内**：交互式登录 UI、`getPhoneNumber`、手机号授权、`has.getUserRiskLevel` 及其他账号能力。遇到这些诉求时，主技能必须先按上述 `INDEX.md` 和 `manifest.json` 检索对应资料，再给出有据可查的实现与说明。


## 账号相关设计语言的统一口径

| 设计语言统一口径 | 定义说明 | 使用场景 | 使用方法和建议 |
| --- | --- | --- | --- |
| 登录 | 使用任意元服务时，用户设备必须先登录华为账号。元服务开发者需要构建用户体系时，应使用华为官方能力获取用户身份标识，并创建元服务用户。 | 用户打开元服务后完成静默登录。 | 用户首次进入元服务并同意隐私声明后调用登录 API，获取 UnionID/OpenID 等身份标识以开展服务。界面避免出现“登录”字样，相关场景使用“关联”。 |
| 退出登录 | 元服务开发者不得操作退出华为账号登录；系统仅提供通过系统设置等方式退出华为账号的能力。用户退出华为账号后，所有元服务均无法继续访问使用。 | 用户通过系统设置退出华为账号。 | 元服务仅执行静默登录，界面避免出现“退出登录”。需要断开开发者账号关系时，使用“退出关联”。 |
| 授权手机号 | 仅有 UnionID/OpenID 无法满足部分服务履约时，开发者可向用户申请手机号授权；必须经用户同意后才能获得平台验证后的手机号。 | 外卖、网约车、支付、关联开发者账号等确有必要的业务场景。 | 用户索要敏感信息时天然更谨慎；仅在真实业务意图发生且该权限为服务所必需时申请。本资料不实现该能力，应按知识库路由处理。 |
| 关联 XX 账号/会员 | 通过手机号将开发者账号体系的账号与华为账号 UnionID 建立关联，以同步其他平台或客户端的用户数据资产。 | 需要建立开发者账号与华为账号关联，例如关联会员账号。 | 在必要的业务环节或“我的”页面，使用官方场景化手机号授权组件申请手机号，再按业务需要建立关联。 |
| 退出关联 | 用户断开华为账号下已关联的开发者账号。 | 用户不再使用已关联的开发者账号。 | 退出后不再展示该开发者账号的数据资产和会员权益；重新关联后方可恢复。 |
| 切换 XX 账号 | 用户已关联开发者账号 1，需改关联开发者账号 2。 | 切换关联账号的场景。 | 先解除当前关联，再关联新的开发者账号；必要时通过官方手机号授权场景化组件申请所需手机号。 |

元服务的华为账号体系中，开发者必须规范账号相关界面用语，避免使用“注册”“登录”“退出”等字样，避免用户混淆多个账号体系。应使用“创建”（例如“创建 XX 会员账号”）、“关联”（例如“关联 XX 会员”）和“退出关联”等用语。

## 默认范围：仅客户端静默登录

当用户**未明确要求对接后台**时，必须只完成客户端侧工作：

1. 确认用户首次进入元服务时已同意隐私声明，再在合适的应用生命周期中发起 `Taro.login` 静默登录。
2. 按 Taro 与 ASCF 知识库原文实现成功、失败与完成回调；在开发调试中以脱敏、可观测的方式确认字段是否返回，包括 `openID`、`unionID`，以及若返回的 `code`。构建后仅检查 `ascf/ascf_src` 中是否已生成本次登录改动，不得直接编辑该产物。
3. 登录接入代码必须修改在 Taro 源码工程中；不得直接编辑生成的 `<ASCF工程根>/ascf/ascf_src` 业务代码。
4. 源码修改后执行 `npm run build:ascf`，再执行 `npm run dev:ascf` 完成 ASCF 编译验证；随后自动检测真机，按第三步在前置就绪时由 Agent 执行 `npm run run:ascf` 安装验证，不在仅编译成功时结束。

默认范围的硬性限制：

- **禁止**新增 `Taro.request` 或其他 HTTP 请求来提交 `code`。
- **禁止**编写服务端“获取用户级凭证”“解析凭证”或任何换票逻辑。
- **禁止**把 `code`、`openID`、`unionID` 或用户身份数据持久化到日志、仓库、前端长期存储或测试快照中。


## 扩展范围：用户明确要求后台联调

只有用户明确要求“对接后台”“联调后端”或等价诉求时，才可在默认范围之上增加**端侧 mock 联调**：在 Taro 源码中使用 `Taro.request` 将 `Taro.login` 返回的 `code` **原样** POST 给 mock 占位后端 URL，并处理 mock 响应以验证端侧闭环。

端侧 mock 代码必须满足：

- URL 必须是明显的 mock 占位地址，并紧邻 `// todo:` 注释，标明需要用户提供真实服务端地址与请求契约。
- 请求体仅透传当前回调得到的 `code`，不得在客户端拼接、换取、伪造或缓存用户级凭证。
- mock 响应仅用于联调展示；不得将其视为真实身份校验或正式登录态。
- 本资料仍然**禁止**实现真实华为“获取用户级凭证 / 解析凭证”的服务端逻辑。用户需要该能力时，只能依据知识库与官方文档另行开展受控服务端工作。

## 工作流

### 第零步（触发开场，硬性）

本文件一旦被加载，在 **`AskQuestion` / 前置条件门禁**之前，Agent 必须先用 **2～4 句**、约 80～160 字向用户简要介绍 ASCF 元服务中的华为账号**静默登录**能力，再立即进入「第一步」。介绍应结论导向、口语化，并按用户问题选择说明下列相关要点，不必机械罗列术语：

| 能力 | 一句话角色                                                                 |
| --- |-----------------------------------------------------------------------|
| 本次编排范围（默认） | 仅客户端侧 `Taro.login` 静默登录；不写后端对接；`code` 仅可脱敏、短时可观测。                     |
| 对接后台（须用户明确要求） | 仅支持 Taro 源端 mock 联调：以 `Taro.request` 将 `code` 提交到占位 URL；收尾须列出真实环境需要补齐的修改清单。 |
| `Taro.login`（静默） | 在 Taro 源码无显式登录按钮场景下调用；构建后生成元服务登录实现，可按知识库原文在回调中获取 `openID`、`unionID` 等字段。                    |
| 与手机号 code 区分 | `getPhoneNumber` 与 `Taro.login` 的 `code` 含义不同、不可混用；本资料不展开手机号链路。       |

若用户**仅咨询排障**，例如 Taro 源码工程已存在静默登录逻辑而非要求新增能力，开场可压缩为 **1～2 句**：说明将按知识库核对 Taro 源码 `Taro.login` 的构建产物、签名和配置后排查；随后直接进入「第一步」或对应排障资料。

### 第一步：前置条件（静默登录 · `Taro.login`）

本步所列项为**硬前置**：**禁止**在前置未落实时进入「第二步：Taro 源码开发」编写或改动业务侧调用代码；此时仅允许给出官方引用链接、检查清单与排障指引。

1. **签名是否已配置（须先检查）**：在核对指纹、编写接入代码前，须确认工程侧**应用签名已配置**。若未配置或用户无法确认，须优先使用 `setup_signing` 工具帮助用户完成签名配置；若工具不可用，再明确提醒用户前往 **HarmonyOS Developer Suite** 的「**设置 → 关联应用 → 添加签名**」完成签名配置。待配置完成后，才能继续本步其余项；**禁止**在签名未配置时进入第二步。
2. **签名与指纹**：在已具备签名的前提下，引导用户在 HarmonyOS Developer Suite 中完成与指纹相关的应用签名设置：优先使用 `setup_signing` 工具；工具不可用时，进入「**设置（Settings）→ 关联应用（Associated Apps）→ 应用签名（App Signing）**」，或从「**关联应用 → 添加签名**」按界面完成。细则与账号侧要求以[配置签名和指纹](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/account-sign-fingerprints)为准。
3. **元服务身份与新版登录口径**：确认真实元服务 appId 与当前工程一致，不得使用占位 appId。按当前已升级的登录接入口径，`client_id` metadata 不再是静默登录的必填前置；不得仅因 `entry/src/main/module.json5` 缺少该字段，或 HarmonyOS开发者中心 Client ID 与 appId 不一致而阻塞接入、要求补填。已有配置不主动删除；如旧运行时实际报错涉及该字段，再依据具体版本及错误排查，不套用旧文档的必填门禁。
4. **隐私声明与调用时机**：确认用户首次进入元服务已同意隐私声明，且 Taro 源码中的 `Taro.login` 将在同意之后调用；未满足时不得提前调用。
5. **范围确认**：确认用户是否明确要求后台联调。未明确时，严格采用“仅客户端静默登录”范围；不得自行增加 `Taro.request`、后端 URL 或服务端换票逻辑。
6. **工程可构建性**：确认 ASCF 工程完整路径不含中文，且签名配置已实际参与当前构建；完成前置后，才可进入第二步开发。

### 第二步：Taro 源码开发

```js
// 脱敏日志工具：仅打印回调字段的返回情况，不输出字段值，防止泄露 code/openID/unionID 等敏感数据
const summarizeResult = (res) => {
  const keys = Object.keys(res || {})
  return keys.map((key) => `${key}=${res[key] === null || res[key] === undefined ? 'null' : '<returned>'}`).join(', ')
}

const handleLogin = () => {
  if (process.env.TARO_ENV === 'ascf') {
    Taro.login({
      success(res) {
        // ASCF 客户端静默登录：仅观察返回值，不向自有后端提交 code。
        // 脱敏输出：仅记录字段是否返回，禁止 JSON.stringify 完整回调对象；调试完成后按项目隐私规范删除或脱敏，勿长期记录 code/openID/unionID。
        console.info(`login success => ${summarizeResult(res)}`)
      },
      fail(err) {
        // 仅输出错误描述 errMsg，不序列化整个错误对象
        console.error(`login fail => ${err && err.errMsg ? err.errMsg : 'unknown error'}`)
      },
      complete(res) {
        // 脱敏输出，与 success 相同：不打印完整回调对象与敏感字段值
        console.info(`login complete => ${summarizeResult(res)}`)
      }
    })
  }
}

// 实现静默登录
useLoad(() => {
  console.info('Page loaded. Start silent login.')
  handleLogin()
})
```

代码必须写在 Taro 源工程中。执行 `npm run build:ascf` 后，仅检查生成产物是否已包含本次登录改动；不得直接修改 `ascf/ascf_src`、rawfile 或其他构建输出目录。调试日志仅用于开发期可观测性；交付前必须按项目隐私与日志规范做脱敏或移除，禁止长期记录 `code`、`openID`、`unionID` 或完整回调对象。
#### 用户明确要求后台联调时：ASCF 专属 mock 代码

仅当用户明确要求“对接后台”“联调后端”或等价诉求时，才可使用以下 Taro 源码示例。`process.env.TARO_ENV === 'ascf'` 是硬性分支：同一份 Taro 源码还可能编译到微信等其他小程序平台，不能让 ASCF 专属联调逻辑在其他目标中执行。

```js
const handleMockBackendLogin = () => {
  if (process.env.TARO_ENV === 'ascf') {
    Taro.login({
      success: (res) => {
        const code = res.code
        if (!code) {
          console.error('login success but no code', JSON.stringify(res))
          return
        }

        Taro.request({
          url: 'https://example.com/mock/auth/login', // todo: 替换为自有后端登录 HTTPS 地址（勿使用 example.com）
          method: 'POST',
          header: { 'Content-Type': 'application/json' },
          data: {
            code: code // todo: 若后端字段名非 code，按契约修改；值仍为 Taro.login 原样 code
          },
          success: (resp) => {
            const data = typeof resp.data === 'string' ? JSON.parse(resp.data) : resp.data
            // todo: 按真实接口解析 sessionToken / openID 等
            console.info('mock backend login ok', JSON.stringify(data))
          },
          fail: (err) => {
            console.error('mock backend login fail', JSON.stringify(err))
          }
        })
      },
      fail: (err) => {
        console.error(`login fail, err = ${JSON.stringify(err)}`)
      }
    })
  }
}
```

该示例中的 `example.com`、响应字段与日志仅供 mock 联调。收尾必须列出真实环境修改清单：替换 URL、确认请求/响应字段、在服务端另行实现凭证处理，并在交付前脱敏或移除完整回调和响应日志。
### 第三步：后置验收

#### 真机检测与自动安装（接入任务默认执行）

用户要求接入或修复本能力时，真机验证属于交付流程；除非用户明确只要示例/仅编译或禁止装机，不能在 build:ascf、dev:ascf 成功后直接结束。

1. 编译成功后由 Agent 执行 `hdc list targets`，确认可用真机；HDC 不可用时按 [转换工作流](conversion-workflow.md) 的设备检查指引处理。
2. 有可用真机且目标明确、真实 appId 与有效签名已就绪时，**Agent 自动从 Taro 工程根执行 `npm run run:ascf` 安装到真机**；pnpm 工程执行 `pnpm run run:ascf`。无需再次询问“是否安装”，不得仅给出命令让用户自行执行，也不得改用 `ascf_build` 或直接执行 `ascf build assembleHap`。
3. 多台设备且目标未明确时，先确认目标设备；无设备、签名未就绪、设备未授权或安装失败时，报告具体阻塞与已完成阶段，不宣称能力接入验证完成。
4. `npm run run:ascf 2>&1`（pnpm 工程使用对应命令）退出成功且输出确认安装成功后，即完成本子 Agent 的“真机验证（安装到真机）”阶段。立即返回结果并结束子任务，不继续启动应用、抓取业务日志、轮询设备或等待用户操作；真实登录/支付效果由用户在手机上运行确认。`2>&1` 仅合并输出，不改变成功判定。
5. 收尾使用：“**真机验证**：已成功安装到真机，请在手机上运行并确认登录/支付效果。”按实际能力替换文案，简要报告构建与安装结果后立即结束。此处完成的是安装阶段，不宣称登录或交易业务已验证成功。



- `npm run build:ascf` 成功后，确认最新 Taro 代码已生成到 ASCF 产物目录。
- `npm run dev:ascf` 成功，且编译前签名与 appId 核验未被跳过。
- 用户在真机上自行验证（不作为子 Agent 继续执行的条件）：Taro 源码 `Taro.login` 构建后的静默登录成功、失败和无网络/未登录华为账号等可预期异常路径；输出中只保留脱敏诊断信息。
- 如启用 mock 后台联调，交付用户自行验证 `code` 被原样 POST 至 mock URL 且 mock 响应仅影响联调展示；确认项目中不存在真实服务端换票、解析凭证、密钥或真实用户数据。
- mock 联调收尾必须给出“真实环境修改清单”：列明带 `// todo:` 的 mock URL 所在 Taro 源文件、待替换的真实后端 URL 与请求契约、服务端须另行实现的换票/解析凭证责任；不得在本资料中代写该服务端逻辑。

## 上架审核要求

华为账号提供的登录能力方便元服务获取用户的身份标识，快速建立账号体系。提交至华为应用市场的HarmonyOS 元服务，需要遵循如下规范：
（1）如果您的元服务内需要构建账号体系时，必须使用华为账号**静默登录**能力。
（2）如果您需要将用户与已注册账号关联时，为用户同步历史数据资产，可以向用户申请**获取手机号**。
（3）**元服务内不允许出现显性登录页面（含提示语等），即不允许出现“登录/注册”等字样**

---

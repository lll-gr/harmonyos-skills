# 华为支付（ASCF 元服务）

## 能力概览

本资料用于 Taro 框架编译为 ASCF 元服务后的**华为支付客户端接入**，负责：

1. 识别并路由**基础支付、混合支付、三方支付**三类场景；
2. 在 Taro 源工程中实现 ASCF 专属的 `Taro.requestPayment(option)` 客户端调用；
3. 对支付接入问题按错误现象、错误码或链路阶段给出可能原因、修复动作和下一步检查点。

本资料**只覆盖支付客户端侧**。商户预下单、预签约、商户服务端搭建、订单签名、回调验签、幂等与对账均为服务端前置条件，不在本技能编写或交付范围内；它们未就绪时只能给出核查项和官方资料，不得编造服务端实现。

Taro 框架当前不支持以微信/支付宝等小程序的通用能力方式跳转支付。因此不得把微信/支付宝支付跳转代码作为元服务支付的兼容方案；三方支付仍须按华为支付对应的 `option` 参数与官方资料实现。

官方入口：[Payment Kit（华为支付服务）](https://developer.huawei.com/consumer/cn/sdk/payment-kit/)。

## Taro 源码与生成产物的单向关系（硬性）

- 支付入口、`Taro.requestPayment(option)`、支付结果处理与业务 UI 都必须修改在 Taro 源工程。
- 支付逻辑必须受 `process.env.TARO_ENV === 'ascf'` 保护，避免同一份 Taro 源码编译到微信等其他小程序平台时执行元服务专属支付逻辑。
- 每次支付源码或参数适配修改后，必须执行 `npm run build:ascf` 生成最新产物，再执行 `npm run dev:ascf`；随后自动检测真机，前置就绪时由 Agent 执行 `npm run run:ascf` 安装验证，不在仅编译成功时结束。
- 不得直接编辑 `ascf/ascf_src`、`entry/src/main/resources/rawfile/`、`ascf/ascf_build/`、`entry/build/` 或其他构建输出目录来修复支付问题。

## 客户端与服务端职责边界

| 层级 | 职责 |
| --- | --- |
| 本技能 / Taro 客户端 | 识别支付类型、检查前置、在 ASCF 专属分支调用 `Taro.requestPayment(option)`、处理端侧过程结果、真机验证和客户端排障 |
| 商户服务端（前置，不在本技能实现） | 预下单/预签约、生成订单数据、商户侧签名、回调验签、订单状态、幂等与对账 |
| 禁止项 | 在客户端拼接或 mock 真实订单数据、保存商户私钥、把客户端回调作为最终支付成功依据、编写或交付商户服务端实现、直接编辑 ASCF 生成产物 |

## 接入工作流

### 第一步：欢迎说明、前置核查与一次性自检（硬性）

根据用户理解程度调整开场说明：

- 用户完全不了解支付接入时，先用简明但详细的语言解释：支付需要商户侧前置条件，当前工作只处理 Taro → ASCF 的客户端接入，后续再按所选支付类型开发和真机验证。
- 用户已经明确需求，或工程中已有微信/支付宝等支付代码时，用简要说明指出：将先核对支付类型和服务端前置，再把客户端逻辑迁移/适配到 `Taro.requestPayment(option)` 的 ASCF 专属分支；不得复用微信/支付宝跳转支付能力。

建议欢迎词：

> 您好，欢迎进入 Taro 框架的华为支付接入阶段。我可以协助识别基础支付、混合支付、三方支付场景，完成 Taro 转 ASCF 元服务的客户端代码接入，并进行前置核查与质量评估。请先对照下方清单，一次性标注每项为“已满足 / 未满足 / 待确认”。

以下两条**仅是“前置核查清单的呈现规则”**：它们规定 Agent 如何向用户展示清单，不替代清单本身的技术内容，也不等同于后续依据用户自检结果进行的前置门禁判断。

- **必须**在调用 `question` **之前**，将下列「必查项」**一项一项**完整呈现给用户（含官方指导链接）；**严禁**把清单塞进 `question` 的 `options` / `description` 里代替正文展示。
- 呈现格式：每条独立成段，标明序号，附对应官方链接；可提示用户对照标注 **已满足 / 未满足 / 待确认**。

#### 前置核查清单（开场须逐项原样展示）

1. 是否完成企业实名认证与华为支付商户入网。
   - 企业实名认证：<https://developer.huawei.com/consumer/cn/doc/start/edrna-0000001062678489>
   - 商户接入：<https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/payment-merc-regist-apply>

2. 是否成功申请商户号 `mercNo`，且商户状态正常。
   - 指导文档：<https://developer.huawei.com/consumer/cn/doc/pay-docs/hwzf-shanghuhao-0000001725982508>

3. 是否 HarmonyOS开发者中心 开通对应支付能力，并完成应用绑定。
   - 指导文档：<https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/payment-config-agc>

4. 是否已确认 `appId` 与商户号绑定关系正确。
   - 指导文档：<https://developer.huawei.com/consumer/cn/doc/pay-docs/hwzf-appidguanli-0000001757041165>

5. 是否完成商户证书准备——商户公私钥，商户公钥已上传并拿到 `authId`。

6. 是否完成华为证书准备——下载华为支付公钥或支付证书，用于应答验签与回调验签。
   - 指导文档：<https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/payment-certificates-config>

7. 是否确认 `callbackUrl` 为公网可访问的 HTTPS 地址。

8. 是否明确使用沙盒还是生产环境，并准备对应环境的证书、账号和域名。

清单展示完毕后，若用户尚未一次性提供答案，使用**一次** `question` 收集进入第二步前必须明确的三组信息：

1. **八项自检状态**：八项均须明确为“已满足”；任一项为“未满足”或“待确认”时，先协助完成或确认，不得进入第二步。
2. **支付类型选择**：用户必须在**基础支付、混合支付、三方支付**中明确选择当前要接入的一类；未选择时不得猜测 `option` 参数或商户模型。
3. **商户服务端准备情况**：用户须确认对应商户服务端已准备好预下单/预签约、订单数据、签名、回调验签与幂等处理等前置能力。本技能不实现这些服务端能力，但其未就绪时不得进入第二步改动支付客户端代码。

只有以上三组信息全部明确且满足，才能进入第二步修改 Taro 支付客户端代码。

### 第二步：Taro 源码客户端开发

第二步的客户端链路统一为：**调用商户预下单接口 → 获取服务端返回的 `orderStr` → 将 `orderStr` 传给 `Taro.requestPayment(option)`**。预下单接口、请求体和响应契约必须由已准备好的商户服务端提供；客户端只能消费返回的 `orderStr`，不得本地拼接、签名、mock 为真实订单数据。

以下所有示例均须写在 Taro 源工程，且仅在 `process.env.TARO_ENV === 'ascf'` 分支中执行。`prepayUrl` 与 `prepayPayload` 是用户提供的商户服务端契约，不得替换为看似真实的硬编码订单数据。

#### 代码输出约束/注意点

- 每次优先解决一个接口或一个链路节点，避免一次堆入过多不相关代码。
- 端侧必须使用 `Taro.requestPayment(...)`，不得与其他端侧 Payment Kit 调用方式混用。
- 若需从**用户服务端 URL**拉取预下单结果再得到 `orderStr`，Taro 源工程必须使用 **`Taro.request`** 发起 HTTP 请求；不得使用 **`Taro.fetch`** 等与当前 ASCF 元服务转译约定不符的接口。
- 小程序端用 `Taro.request` 在转换为 ASCF 元服务工程后，对用户 **HTTPS 预下单 URL** 发起请求（常为 **POST**）时，真机联调必须在手机 **设置**中开启 **「开发中元服务豁免管控」**；否则开发中版本可能被网络管控策略拦截，无法访问业务服务端。具体菜单位置以当前系统与官方开发者文档为准。
- 涉及混合支付或外部支付跳转时，必须确认 `payload` 的值与支付类型一致：混合支付传入空字符串 `payload: ''`；三方支付（外部支付跳转）传入 `payload: 'AP'`。
- `orderStr` 必须为字符串类型，且只能来自服务端预下单结果；`orderStr` / `contractStr` 均必须由服务端生成，客户端不得本地拼接签名串。
- 
#### 2.1 基础支付示例代码

以下代码位于 Taro 源工程。它先请求商户服务端预下单接口，再将服务端返回的 `orderStr` 用于 `Taro.requestPayment`。`PREPAY_URL`、`PAYMENT_CALLBACK_URL`、商户号和授权标识均为占位信息，必须按真实契约替换，且不得提交敏感值到公开仓库。

```ts
const PREPAY_URL = 'https://your-domain.example.com/api/payment/prepay'
const PAYMENT_CALLBACK_URL = 'https://your-domain.example.com/api/payment/callback'

type PrepayResponse = {
  orderStr?: string
}

const handlePayment = async () => {
  // todo: 按实际订单与接口字段生成。
  const mercOrderNo = `ORD${Date.now()}${Math.random().toString(36).slice(2, 11)}`
  const tradeSummary = 'ASCF Taro 支付测试'

  try {
    const response = await Taro.request<PrepayResponse>({
      // todo: 替换为商户服务端真实的预下单 HTTPS 地址。
      url: PREPAY_URL,
      method: 'POST',
      header: {
        'Content-Type': 'application/json'
      },
      data: {
        // todo: 按商户/华为侧约定填写实际环境值。
        env: 'prod',
        // todo: 替换为真实商户号，勿提交到公开仓库。
        mercNo: '<MOCK_MERC_NO>',
        // todo: 替换为真实授权/应用标识，勿提交到公开仓库。
        authId: '<MOCK_AUTH_ID>',
        mercOrderNo,
        tradeSummary,
        // todo: 替换为实际订单金额，格式以服务端约定为准。
        totalAmount: '1',
        // todo: 替换为自有服务端支付结果回调 HTTPS 地址。
        callbackUrl: PAYMENT_CALLBACK_URL
      }
    })

    const result = typeof response.data === 'string'
      ? JSON.parse(response.data) as PrepayResponse
      : response.data
    const orderStr = result?.orderStr

    if (!orderStr) {
      console.error('预下单失败：服务端未返回 orderStr', result)
      return
    }

    if (process.env.TARO_ENV === 'ascf') {
      Taro.requestPayment({
        orderStr,
        success(res) {
          console.info(`Taro.requestPayment success, res = ${JSON.stringify(res)}`)
        },
        fail(err) {
          console.error(`Taro.requestPayment fail, err = ${JSON.stringify(err)}`)
        },
        complete(res) {
          console.info(`Taro.requestPayment complete, res = ${JSON.stringify(res)}`)
        }
      })
      return
    }

    console.warn(`当前平台未配置支付参数：${process.env.TARO_ENV}`)
  } catch (err) {
    console.error('预下单请求失败', err)
  }
}
```

配套的 `types/ascf-payment.d.ts`：

```ts
import Taro = require('@tarojs/taro')

declare module '@tarojs/taro' {
  namespace requestPayment {
    interface AscfOption {
      orderStr: string
      payload?: string
      success?: (res: TaroGeneral.CallbackResult) => void
      fail?: (res: TaroGeneral.CallbackResult) => void
      complete?: (res: TaroGeneral.CallbackResult) => void
    }
  }

  interface TaroStatic {
    requestPayment(
      option: requestPayment.AscfOption
    ): Promise<TaroGeneral.CallbackResult>
  }
}
```


#### 2.2 混合支付示例代码

混合支付与基础支付的预下单和 `orderStr` 处理完全一致；**唯一支付调用差异**是在 `Taro.requestPayment` 的参数中增加 `payload: ''`。以下代码位于 Taro 源工程。

```ts
const PREPAY_URL = 'https://your-domain.example.com/api/payment/prepay'
const PAYMENT_CALLBACK_URL = 'https://your-domain.example.com/api/payment/callback'

type PrepayResponse = {
  orderStr?: string
}

const handleMixedPayment = async () => {
  // todo: 按实际订单与接口字段生成。
  const mercOrderNo = `ORD${Date.now()}${Math.random().toString(36).slice(2, 11)}`
  const tradeSummary = 'ASCF Taro 混合支付测试'

  try {
    const response = await Taro.request<PrepayResponse>({
      // todo: 替换为商户服务端真实的混合支付预下单 HTTPS 地址。
      url: PREPAY_URL,
      method: 'POST',
      header: {
        'Content-Type': 'application/json'
      },
      data: {
        // todo: 按商户/华为侧约定填写实际环境值。
        env: 'prod',
        // todo: 替换为真实商户号，勿提交到公开仓库。
        mercNo: '<MOCK_MERC_NO>',
        // todo: 替换为真实授权/应用标识，勿提交到公开仓库。
        authId: '<MOCK_AUTH_ID>',
        mercOrderNo,
        tradeSummary,
        // todo: 替换为实际订单金额，格式以服务端约定为准。
        totalAmount: '1',
        // todo: 替换为自有服务端支付结果回调 HTTPS 地址。
        callbackUrl: PAYMENT_CALLBACK_URL
      }
    })

    const result = typeof response.data === 'string'
      ? JSON.parse(response.data) as PrepayResponse
      : response.data
    const orderStr = result?.orderStr

    if (!orderStr) {
      console.error('预下单失败：服务端未返回 orderStr', result)
      return
    }

    if (process.env.TARO_ENV === 'ascf') {
      Taro.requestPayment({
        orderStr,
        payload: '',
        success(res) {
          console.info(`Taro.requestPayment success, res = ${JSON.stringify(res)}`)
        },
        fail(err) {
          console.error(`Taro.requestPayment fail, err = ${JSON.stringify(err)}`)
        },
        complete(res) {
          console.info(`Taro.requestPayment complete, res = ${JSON.stringify(res)}`)
        }
      })
      return
    }

    console.warn(`当前平台未配置支付参数：${process.env.TARO_ENV}`)
  } catch (err) {
    console.error('预下单请求失败', err)
  }
}
```
#### 2.3 三方支付示例代码

三方支付与基础支付、混合支付的差异有两点：

1. `Taro.requestPayment` 必须传入 `payload: 'AP'`。
2. 商户服务端返回的 `orderStr` 为三方支付订单字符串，其结构不同于基础/混合支付的订单字符串。客户端不得解析后重组、修改或复用前两类结构，而应原样传给 `Taro.requestPayment`。

基础支付和混合支付的 `orderStr` 常见字段形态为 `app_id`、`merc_no`、`prepay_id`、`timestamp`、`noncestr`、`sign`、`auth_id`；三方支付则由服务端返回类似下列的字符串：

```json
{
  "nextAction": "L",
  "linkUrl": "https://www.***.pay.com/h5pay?prepay_id=***&sign=***",
  "scheme": "",
  "clientToken": "***"
}
```

上例仅用于说明三方 `orderStr` 的结构差异；真实字符串只能由商户服务端生成并返回。

三方支付的预下单请求体同样**不得沿用**基础/混合支付示例中的 `mercNo`、`authId`、`mercOrderNo`、`tradeSummary`、`totalAmount`、`callbackUrl` 等字段模板。其字段完全由商户服务端与三方支付平台的契约决定，未提供契约时不得猜造字段。

```ts
const THIRD_PARTY_PREPAY_URL = 'https://your-domain.example.com/api/payment/third-party/prepay'

type ThirdPartyPrepayResponse = {
  // 服务端返回的三方支付订单字符串；客户端必须原样透传。
  orderStr?: string
}

type ThirdPartyPrepayPayload = Record<string, unknown>

const handleThirdPartyPayment = async (
  thirdPartyPrepayPayload: ThirdPartyPrepayPayload
) => {
  if (process.env.TARO_ENV !== 'ascf') return

  try {
    const response = await Taro.request<ThirdPartyPrepayResponse>({
      // todo: 替换为商户服务端真实的三方支付预下单 HTTPS 地址。
      url: THIRD_PARTY_PREPAY_URL,
      method: 'POST',
      header: {
        'Content-Type': 'application/json'
      },
      // todo: 按商户服务端与三方支付平台的真实契约填充；不得复用基础/混合支付字段模板。
      data: thirdPartyPrepayPayload
    })

    const result = typeof response.data === 'string'
      ? JSON.parse(response.data) as ThirdPartyPrepayResponse
      : response.data
    const orderStr = result?.orderStr

    if (!orderStr) {
      console.error('三方支付预下单失败：服务端未返回 orderStr', result)
      return
    }

    Taro.requestPayment({
      // 三方 orderStr 必须原样传入，禁止解析后重组。
      orderStr,
      payload: 'AP',
      success(res) {
        console.info(`Taro.requestPayment success, res = ${JSON.stringify(res)}`)
      },
      fail(err) {
        console.error(`Taro.requestPayment fail, err = ${JSON.stringify(err)}`)
      },
      complete(res) {
        console.info(`Taro.requestPayment complete, res = ${JSON.stringify(res)}`)
      }
    })
  } catch (err) {
    console.error('三方支付预下单请求失败', err)
  }
}
```

在用户提供三方预下单服务端的完整 HTTPS URL、HTTP 方法、请求体字段与成功响应约定后，再将 `ThirdPartyPrepayPayload` 收敛为精确类型和字段；不得在客户端实现三方支付服务端签名、订单生成或回调验签。
调用结果仅表示客户端支付流程状态。任何成功、取消、失败或异常结果均应按当前场景显示可恢复提示；最终交易状态必须以商户服务端验签、回调和幂等处理后的订单状态为准。

不得在 `ascf/ascf_src` 修改生成的业务代码，不得为演示或联调在客户端构造真实订单数据、商户签名、私钥或成功回调。
### 第三步：构建与真机验收

#### 真机检测与自动安装（接入任务默认执行）

用户要求接入或修复本能力时，真机验证属于交付流程；除非用户明确只要示例/仅编译或禁止装机，不能在 build:ascf、dev:ascf 成功后直接结束。

1. 编译成功后由 Agent 执行 `hdc list targets`，确认可用真机；HDC 不可用时按 [转换工作流](conversion-workflow.md) 的设备检查指引处理。
2. 有可用真机且目标明确、真实 appId 与有效签名已就绪时，**Agent 自动从 Taro 工程根执行 `npm run run:ascf` 安装到真机**；pnpm 工程执行 `pnpm run run:ascf`。无需再次询问“是否安装”，不得仅给出命令让用户自行执行，也不得改用 `ascf_build` 或直接执行 `ascf build assembleHap`。
3. 多台设备且目标未明确时，先确认目标设备；无设备、签名未就绪、设备未授权或安装失败时，报告具体阻塞与已完成阶段，不宣称能力接入验证完成。
4. `npm run run:ascf 2>&1`（pnpm 工程使用对应命令）退出成功且输出确认安装成功后，即完成本子 Agent 的“真机验证（安装到真机）”阶段。立即返回结果并结束子任务，不继续启动应用、抓取业务日志、轮询设备或等待用户操作；真实登录/支付效果由用户在手机上运行确认。`2>&1` 仅合并输出，不改变成功判定。
5. 收尾使用：“**真机验证**：已成功安装到真机，请在手机上运行并确认登录/支付效果。”按实际能力替换文案，简要报告构建与安装结果后立即结束。此处完成的是安装阶段，不宣称登录或交易业务已验证成功。

支付确认、身份认证等操作由用户完成；自动安装不代表授权 Agent 自动确认真实扣款。未获实际支付验证证据时，不宣称交易成功。



1. 在 Taro 工程根执行 `npm run build:ascf`，确认最新支付改动已进入生成产物。
2. 在 Taro 工程根执行 `npm run dev:ascf`，确认 ASCF 编译成功，且真实元服务 appId、工程签名与 `build-profile.json5` 的有效 `app.signingConfigs` 已核验。
3. Agent 从 Taro 工程根执行 `npm run run:ascf`（pnpm 工程用 `pnpm run run:ascf`）安装到已确认的真机，成功后返回并结束子任务；支付拉起、取消、失败及返回前台由用户在手机上自行验证，模拟器结果不能作为支付有效结论。
4. 服务端必须验签并幂等处理支付回调；客户端过程回调不可作为最终支付成功依据。

## 支付问题排查

根据问题所处阶段收集最小证据，再给出可能原因、修复动作和下一步检查点：

| 链路阶段 | 首要检查点 |
| --- | --- |
| 前置开通/绑定 | 商户入网、`mercNo` 状态、HarmonyOS开发者中心 开通、appId/商户绑定、证书和环境是否齐全 |
| 预下单/订单数据 | 服务端订单数据来源、签名和 HTTPS 回调地址；本技能只报告缺口，不编写服务端实现 |
| 客户端拉起失败 | 支付类型是否匹配、`option` 是否依据对应官方文档、是否运行在 ASCF 专属分支和真机 |
| 返回结果异常 | 记录已脱敏错误现象/错误码，区分用户取消、参数错误、环境错误与服务端订单问题 |
| 构建/安装失败 | Taro 源码是否已重新 `build:ascf`、签名/appId 是否有效、ASCF 工程路径是否含中文、真机是否连接 |

排障输出必须包含：用户可见现象或已脱敏错误码、已检查证据、可能原因、最小客户端修复动作、需要用户或商户服务端完成的事项，以及下一步验证命令/真机检查点。

## 后续补充位置

后续录入基础支付、混合支付与三方支付的具体 `option` 时，必须分别说明：适用商户模型、Taro 源码落点、参数来源、客户端过程结果、服务端前置、真机联调和上线核查。不得写入真实商户号、私钥、证书、订单数据或生产用户数据。

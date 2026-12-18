---
name: harmonyos-ascf-advertising
description: |-
  Sub-skill：ASCF 广告接入编排（插屏广告 has.createInterstitialAd、激励视频广告 has.createRewardedVideoAd、
  测试广告位 ID、ad.load/ad.show、onLoad/onError/onClose 监听、offXXX 移除监听、广告错误码、正式广告位接入、模拟器支持）。
  触发后先判断用户要的是插屏广告、激励视频广告、监听/移除监听、错误码排障、正式广告位还是模拟器支持；
  测试广告位：插屏 testb4znbuh3n2、激励视频 testx9dtjwj8hp。
  仅由 harmonyos-ascf-knowledge 在广告专题路由经 Read 加载；事实来源为本文件及所附官方文档链接；不单独作为顶层 Skill 对外入口。
---

# Skill: harmonyos-ascf-advertising

**Sub-skill of `harmonyos-ascf-knowledge`。** 由主技能在命中 ASCF 广告专题后加载本文件。

面向 **ASCF 元服务**中的广告接入，覆盖**插屏广告**与**激励视频广告**。执行时优先做 **需求分类 -> 广告位创建 -> 加载与显示 -> 监听与清理 -> 验收**；API 入参、测试广告位、错误码与正式广告位流程以本文件及官方文档为准，不臆造。

## 事实来源（必读）

| 主题 | 来源 |
|------|------|
| 广告能力总体介绍、支持的广告分类 | [广告服务介绍](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/ads-introduction) |
| 插屏广告 API 与测试广告位 | [插屏广告](https://developer.huawei.com/consumer/cn/doc/atomic-ascf/apis-interstitial-ad) |
| 激励视频广告 API 与测试广告位 | [激励视频广告](https://developer.huawei.com/consumer/cn/doc/atomic-ascf/apis-rewarded-ad) |
| 广告错误码 | [广告错误码](https://developer.huawei.com/consumer/cn/doc/harmonyos-references/errorcode-ads) |
| 接入正式广告位（开通/创建展示位） | [广告接入官网](https://developer.huawei.com/consumer/cn/monetize)、[展示位创建](https://developer.huawei.com/consumer/cn/doc/monetize/zhanshiweichuangjian-0000001132700049) |

## 第零步：先判断用户是哪一类需求

先把需求归到最接近的一类，再决定 API 与流程：

| 用户目标 | 首选能力 |
|------|------|
| 游戏/媒体开启、暂停、过关、跳转、加载、退出时弹出图片或视频广告 | `has.createInterstitialAd`（插屏广告） |
| 游戏通关、复活、获取道具、积分、继续机会、人物技能升级时展示视频广告 | `has.createRewardedVideoAd`（激励视频广告） |
| 用户要求「进页自动弹」「启动自动展示」广告 | **拒绝自动弹出方案**（违反设计规范，见「页面归属与触发时机确认」第 2 条），引导改为按钮点击或业务事件触发 |
| 广告加载成功/失败/关闭后的业务处理 | `ad.onLoad` / `ad.onError` / `ad.onClose` 监听 |
| 不再需要监听时释放回调 | `ad.offLoad` / `ad.offError` / `ad.offClose` 移除监听 |
| 广告加载/显示失败，需要定位原因 | 对照「2.4 广告错误码」及官方错误码文档排查 |
| 测试联调通过后上线正式广告位 | 按「第三步：接入正式广告位」在华为广告平台创建展示位并替换测试广告位 ID |

若用户要的是泛 HarmonyOS / OpenHarmony 原生广告（非 ASCF `has.*` 链路），不应套用本子技能的实现细节。

## 页面归属与触发时机确认（接入代码前必做）

**广告放到哪个页面必须由用户决定，禁止自行默认。** 接入前先完成以下确认，未确认前不写代码：

1. **放哪个页面**：先列出用户工程实际存在的页面（读 `app.json` 的 `pages` 字段或工程目录），用 question 工具让用户指定广告放在哪个页面；工程只有一个页面时也要明示该页面。禁止因为「首页最常见」或「某个页面是模板页」就默认放 `index`。
2. **触发时机（禁止提供「自动弹出」选项）**：**「进入页面自动弹出」在元服务中一律不提供、不询问、不作为选项**——元服务启动/进页自动弹出即开屏/扑脸广告，违反设计规范（见 reference/开发指南.md「遵循设计规范」：**元服务启动时不允许使用开屏界面、扑脸广告，打断用户正常使用流程**），将被平台拒审或下架。用 question 工具确认触发时机时，**只提供合规选项**：
   - **页面内按钮/入口点击触发**（如「领券」「查看更多」按钮点击后展示）——最稳妥，默认推荐
   - **特定业务事件触发**（如跳转、过关、退出、下单成功后展示）
   - **禁止**在 question 选项中提供「进页自动弹」「页面加载后自动弹出」「启动时弹出」等任何自动弹出选项；也**禁止**让用户在「自动弹出 vs 手动触发」之间做选择。若用户主动要求自动弹出，说明该行为违反设计规范将被拒审/下架，引导改为按钮点击或业务事件触发。
3. **页面与广告位对应**：若用户要求多个页面接广告，逐一确认每页使用的 adUnitId（联调可同用测试 ID，正式接入时再替换为各页对应正式 ID）。

只有用户确认页面与触发时机后，才进入「第二步：接入说明」写代码。

## 第一步：支持的广告分类

### 1.1 插屏广告

- **展示形式**：图片、视频
- **应用场景**：游戏或流媒体开启、暂停、过关、跳转、加载、退出时弹出
- **支持设备**：Phone、Tablet、PC/2in1

### 1.2 激励视频广告

- **展示形式**：视频
- **应用场景**：游戏通关、复活、获取道具、积分、继续机会、人物技能升级时展示
- **支持设备**：Phone、Tablet、PC/2in1

## 第二步：接入说明

### 2.1 插屏广告

- 参考文档：[插屏广告](https://developer.huawei.com/consumer/cn/doc/atomic-ascf/apis-interstitial-ad)
- 测试广告位 ID：`testb4znbuh3n2`

### 2.2 激励视频广告

- 参考文档：[激励视频广告](https://developer.huawei.com/consumer/cn/doc/atomic-ascf/apis-rewarded-ad)
- 测试广告位 ID：`testx9dtjwj8hp`

### 2.3 接入说明

**1. 创建广告位**

以下分别展示两种广告的创建方式，实际使用时请根据需求选择其中一种；若需在同一页面同时接入两种广告，请使用不同变量名分别存储（如下所示）。

```javascript
// 插屏广告
const interstitialAd = has.createInterstitialAd({ adUnitId: 'testb4znbuh3n2' });

// 激励视频广告
const rewardedVideoAd = has.createRewardedVideoAd({ adUnitId: 'testx9dtjwj8hp' });
```

**2. 显示广告**

先加载广告，加载完成后才能调用显示方法：

```javascript
ad.load();  // ad.load(): Promise<void>
```

```javascript
ad.show();  // ad.show(): Promise<void>，须在 load 完成之后调用
```

**3. 增加监听事件**

事件类型：`onLoad`、`onError`、`onClose`。

```javascript
ad.onLoad(function callback);
ad.onError(function callback);
ad.onClose(function callback);
```

**4. 移除监听函数**

使用 `offXXXX(function callback)`，参数非必须；若传入参数，需确保与监听时使用的是同一个函数（同一引用）。

```javascript
ad.offLoad(function callback);   // 参数可省略
ad.offError(function callback);
ad.offClose(function callback);
```

**完整接入示例（含加载、显示与监听清理）**

```javascript
const ad = has.createInterstitialAd({ adUnitId: 'testb4znbuh3n2' });

// 增加监听事件（回调建议命名函数，便于后续 off 时传入同一引用）
function onAdLoad() {
  console.info('广告加载完成');
  // show() 返回 Promise，需捕获拒绝（如展示频率超限、内容加载失败），避免 unhandled rejection
  ad.show().catch((err) => {
    console.error(`广告展示失败: ${JSON.stringify(err)}`);
  });
}
function onAdError(err) {
  console.error(`广告错误: ${JSON.stringify(err)}`);
}
function onAdClose() {
  console.info('广告关闭');
  // 此处恢复业务场景（如继续游戏、发放奖励）
}
ad.onLoad(onAdLoad);
ad.onError(onAdError);
ad.onClose(onAdClose);

// 先加载广告（异步操作：加载/显示/关闭结果均通过上面注册的回调异步返回）
ad.load();

// 移除监听不要紧跟 ad.load() 同步执行，否则会在异步回调触发前移除监听器，
// 导致 onLoad/onError/onClose 永不触发。应在页面销毁（onUnload / onDestroy）
// 或业务不再需要时移除，例如封装如下函数后挂到页面生命周期中调用：
function removeAdListener() {
  // 参数可省略；若传参需与监听时是同一个函数（同一引用）
  ad.offLoad();
  ad.offError();
  ad.offClose();
}
```

### 2.4 错误码

- 参考文档：[广告错误码](https://developer.huawei.com/consumer/cn/doc/harmonyos-references/errorcode-ads)
- 广告加载/显示失败时，从 `onError` 回调中取错误码与错误信息，按官方错误码表排查，不臆造错误码含义。

## 第三步：接入正式广告位

1. 在[华为广告接入官网](https://developer.huawei.com/consumer/cn/monetize)完成开发者相关开通与配置。
2. 按[展示位创建](https://developer.huawei.com/consumer/cn/doc/monetize/zhanshiweichuangjian-0000001132700049)创建正式展示位，获取正式 `adUnitId`。
3. 将代码中的测试广告位 ID（`testb4znbuh3n2` / `testx9dtjwj8hp`）替换为正式 `adUnitId`。
4. 正式环境验证：广告可正常加载、展示、关闭，并核对收益与展示数据。

## 第四步：运行环境限制

- **开发兼容模式**（reference/开发兼容模式元服务.md「接口能力差异说明」）当前不支持广告能力（广告：×）；如需使用广告，请确认项目已切换为非兼容模式后再接入。
- 从 **6.0.0(20) Beta5** 版本开始支持广告能力。
- 若用户环境模拟器版本低于该版本，需先升级模拟器/运行时后再验证广告接入。

## 第五步：输出要求

1. 所有 API 名称、测试广告位 ID、错误码结论都要能回指到本文件「事实来源」中的官方文档。
2. 不臆造 `has.createInterstitialAd` / `has.createRewardedVideoAd` 之外的广告 API、参数或错误码。
3. 代码续写时遵循用户现有代码风格；如果用户没给代码，再提供可插入的最小片段。
4. 广告场景强制先 `ad.load()` 再 `ad.show()`，不提供跳过加载直接显示的错误示例。
5. `ad.show()` 返回 `Promise<void>`，续写代码时必须 `.catch()` 或 try/await 捕获展示失败，不允许丢弃返回的 Promise。
6. 若用户同时需要激励奖励发放（复活/道具/积分），引导在 `onClose` 回调里做业务发放，并提示以服务端校验防刷。
7. 写入广告代码前必须先确认「放哪个页面」与「触发时机」，并回述用户确认结果；未确认不得自行选页或自行定触发时机。触发时机确认时**禁止提供「自动弹出」选项**，只提供按钮点击 / 业务事件触发等合规选项。
8. 确认项目运行模式；若为开发兼容模式，需提示广告暂不可用，并建议切换为非兼容模式后再接入。

## 第六步：收尾验收

回复前至少自检下面这些点：

- [ ] 已判断用户需求属于插屏广告还是激励视频广告，并选对 `has.createInterstitialAd` / `has.createRewardedVideoAd`
- [ ] 已列出工程实际页面并询问用户广告放在哪个页面；未自行默认页面
- [ ] 已询问并确认广告触发时机，question 选项中**未提供「进页自动弹 / 自动弹出」选项**，只提供按钮点击 / 业务事件触发等合规选项；未在元服务启动场景使用开屏/扑脸广告（违反设计规范将被拒审）
- [ ] 测试广告位 ID 使用正确：插屏 `testb4znbuh3n2`、激励视频 `testx9dtjwj8hp`
- [ ] 广告流程遵循「先 `ad.load()`，加载完成后 `ad.show()`」
- [ ] 已覆盖 `onLoad` / `onError` / `onClose` 三个事件或按需补齐
- [ ] 移除监听 `offXXX` 传入的参数与监听时是同一函数引用（若传参）
- [ ] 错误码排查指向官方错误码文档，未臆造错误码含义
- [ ] 正式环境接入提醒替换测试广告位 ID，并回指展示位创建文档
- [ ] 模拟器场景已核对版本 ≥ 6.0.0(20) Beta5
- [ ] 已确认项目运行模式；开发兼容模式下已提示广告暂不可用并建议切换非兼容模式
- [ ] 收尾列出本次修改了哪些文件；若未改代码，也要明确说明

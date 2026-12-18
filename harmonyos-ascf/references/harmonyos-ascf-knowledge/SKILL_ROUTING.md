# Routing Rules

## 触发规则

- 触发：出现 `ASCF` / `ascf` / `ascf-toolkit` / `@atomicservice/ascf-toolkit` / “ascf 元服务”
- 不触发：仅出现“元服务”，且无 ASCF 相关上下文
- 澄清：若出现 DevEco、Toolkit、Plugin、`ascf convert`、HAP、`hdc`，先追问是否指 ASCF

## 一级分类

1. API/组件能力
2. 架构/配置
3. 排障
4. 迁移差异
5. 系统能力集成（位置权限、当前位置、经纬度、隐私生态接入、消息推送、广告变现等）

## 二级路由

1. 账号专题（`has.login`、`openID`、`unionID`、`getPhoneNumber`、`11000101`）  
   -> 优先用 Read 加载 `harmonyos-ascf-login/SKILL.md`，并回到 knowledge 输出 `reference` 依据
2. 排障专题（明显报错、构建/运行失败、白屏、调试失败）  
   -> 加载 `harmonyos-ascf-troubleshooting/SKILL.md`
3. 小程序/uniapp 转换专题（`ascf convert`、`__ascfConvertReport`）  
   -> 联动 **`@harmonyos-atomic-ascf-convert`**（与 `skills/harmonyos-ascf-knowledge` **同级**的 **`harmonyos-atomic-ascf-convert`**；勿与 `harmonyos-atomic-service-filing` 等其它技能混淆）
4. 位置与地图专题（位置权限、定位权限、获取当前位置、经纬度、当前城市、精准定位、模糊定位、持续定位、后台定位、`has.getLocation`、`has.getFuzzyLocation`、`has.startLocationUpdate`、`has.startLocationUpdateBackground`、`has.openLocation`、`has.chooseLocation`、`map`、`has.createMapContext`、`MapContext`）  
   -> 优先用 Read 加载 `harmonyos-ascf-location/SKILL.md`，由该子技能完成权限声明、授权申请、定位/地图 API 续写与验证方式；再回到 knowledge 输出 ASCF 规范依据、引用路径与验证方式
   -> 不默认添加后台定位；除非用户明确要求后台持续定位

5. 隐私生态接入专题（华为隐私生态、隐私托管、隐私协议弹窗、隐私授权状态、隐私协议同意、`has.getPrivacySetting`、`has.onPrivacyStateChanged`、`needAuthorization`）
   -> 在 ASCF 上下文中用 Read 加载 `harmonyos-ascf-privacy/SKILL.md`，读取 `reference/隐私托管.md` 与 `reference/隐私.md`，完成配置检查、查询监听、业务衔接与验证
   -> 同时命中登录或定位且需补齐隐私接入时，先实现隐私部分，再回到对应专题；已有隐私接入且仅排查其他能力时不重复展开
   -> 隐私同意不替代具体权限授权；不添加自定义隐私弹窗

6. 消息订阅与推送专题（消息订阅、订阅消息、消息推送、推送服务、Push Kit、PushKit、`has.requestSubscribeMessage`、`tmplIds`、`has.getPushToken`、服务动态、`liveActivity`）
   -> 在 ASCF 上下文中用 Read 加载 `harmonyos-ascf-message-subscription/SKILL.md`，以 `reference/向用户推送信息.md` 为入口，按场景读取消息订阅或推送服务文档
   -> 区分账号订阅通知、Push Token 与服务动态；隐私接入缺失时先补齐，完成后返回消息专题
   -> 模板逐项判定订阅结果，分开验证端侧接入、发送响应与真机接收
7. 广告专题（广告、插屏广告、激励视频广告、`has.createInterstitialAd`、`has.createRewardedVideoAd`、`adUnitId`、`testb4znbuh3n2`、`testx9dtjwj8hp`、`ad.load`、`ad.show`、`ad.onLoad`、`ad.onError`、`ad.onClose`、`offLoad`、`offError`、`offClose`、广告错误码、展示位）  
   -> 优先用 Read 加载 `harmonyos-ascf-advertising/SKILL.md`，由该子技能完成广告分类判断、广告位创建、加载与显示、监听与清理、错误码排障与正式广告位接入；再回到 knowledge 输出 ASCF 规范依据、引用路径与验证方式
   -> 广告流程强制「先 `ad.load()` 再 `ad.show()`」，不提供跳过加载的错误示例
   -> **写广告代码前先确认「放哪个页面」与「触发时机」**：列出工程实际页面（读 `app.json` 的 `pages`），用 question 工具问用户，禁止自行默认页面

## 检索入口顺序

1. `reference/INDEX.md`
2. `reference/manifest.json`（别名映射）
3. `reference/TROUBLESHOOTING_INDEX.md`（排障类）
4. `templates/ascf/template-manifest.json`（需要示例代码时）
5. 对应专项文档

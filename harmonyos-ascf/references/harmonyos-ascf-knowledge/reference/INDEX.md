# ASCF Knowledge Index

## 文档用途

`reference/INDEX.md` 是 `reference/*.md` 的总索引，用于降低检索成本并提升路由命中率。

使用顺序：
1. 先按「问题分类」定位候选分组。
2. 再按「别名关键词」匹配专项文档。
3. 仍不确定时回退到 `API.md` / `Component.md` / `Page.md` / `开发指南.md`。

## 版本元信息

- knowledge_pack: `harmonyos-ascf-knowledge`
- index_version: `1.0.0`
- index_updated_at: `2026-04-16`
- source_scope: `reference/*.md`
- compatibility_baseline: see `reference/VERSION_METADATA.md`
- structured_routing_manifest: `reference/manifest.json`
- doc_tagging_rules: `reference/doc-tagging.json`
- doc_inventory: `reference/DOC_INVENTORY.txt`
- doc_tagging_template: `reference/TAGGING_TEMPLATE.md`

## 问题分类入口

### 1) API / 组件能力

- 入口文档：`API.md`、`Component.md`、`Page.md`
- 典型专项：
  - `web-view.md`、`button.md`、`camera.md`、`video.md`
  - `WebSocket.md`、`Wi-Fi.md`、`Map.md`
  - `账号.md`、`获取华为账号用户信息.md`

### 2) 架构 / 配置

- 入口文档：`App.md`、`app-json全局配置.md`、`项目json配置.md`、`页面json配置.md`
- 典型专项：
  - `文件结构.md`
  - `ASCF框架概述.md`
  - `ASCF框架与小程序的差异.md`
  - `开发指南.md`

### 3) 排障

- 统一入口：`TROUBLESHOOTING_INDEX.md`
- 典型专项：
  - `has-login接口运行报错.md`
  - `在DevEco-Studio调试运行ASCF元服务的时候报错.md`
  - `转换为ASCF框架后运行白屏或异常.md`
  - `报错ERROR-build-profile-json5-file-not-found.md`

### 4) 迁移 / 转换差异

- 入口文档：
  - `uni-App转换ASCF常见问题.md`
  - `基于三方框架（uniapp等）编译为ASCF范式.md`
  - `格式转换.md`
  - `导入小程序资源.md`
- 注意：转换闭环由 **`@harmonyos-atomic-ascf-convert`** 主导（`skills/harmonyos-atomic-ascf-convert`，与 `harmonyos-ascf-knowledge` 同级目录）。

## 高频别名映射（路由提示）

> 下列映射用于快速定位；参数、约束、错误码仍以目标文档原文为准。

| 用户关键词/别名 | 优先文档 |
|---|---|
| has.login / 静默登录 / openID / unionID / client_id | `账号.md`、`获取华为账号用户信息.md`、`has-login接口运行报错.md` |
| getPhoneNumber / 手机号授权 | `获取华为账号用户信息.md`、`button.md` |
| websocket / ws | `WebSocket.md`、`网络-7.md` |
| wifi / Wi-Fi | `Wi-Fi.md`、`网络.md` |
| tabbar / tab bar | `Tab-Bar.md`、`自定义tabBar.md` |
| app.json / pages 重复 | `app-json全局配置.md`、`app-json配置pages字段重复报错.md` |
| deveco 调试失败 / 热重载 | `在DevEco-Studio调试运行ASCF元服务的时候报错.md`、`在DevEco-Studio无法开启热重载功能.md`、`启用热重载功能修改js-json文件不生效.md` |
| build-profile 缺失 | `报错ERROR-build-profile-json5-file-not-found.md` |
| unknown option --serve | `报错ERROR-unknown-option---serve.md` |
| hxml undefined / createElement 报错 | `报错TypeError-Cannot-read-properties-of-undefined-(reading-hxml-).md`、`报错-Failed-to-execute-createElement-on-Document.md` |
| 画布 / canvas | `canvas.md`、`画布.md`、`画布-0.md`、`画布-5.md` |
| 地图 / map | `Map.md`、`地图.md`、`地图-4.md` |
| 授权 / authorize | `授权.md`、`授权-6.md` |
| 跳转 / navigate / redirect | `跳转.md`、`跳转-2.md`、`navigator.md` |
| 开放能力 | `开放能力.md`、`开放能力-1.md`、`开放接口.md` |

## 文件名歧义说明（数字后缀）

以下文件保留原名以避免外部引用失效。检索时应先读主文件，再读数字后缀补充文件：

- `跳转.md` + `跳转-2.md`
- `画布.md` + `画布-0.md` + `画布-5.md`
- `地图.md` + `地图-4.md`
- `授权.md` + `授权-6.md`
- `开放能力.md` + `开放能力-1.md`
- `网络.md` + `网络-7.md`
- `ASCF-Toolkit.md` + `ASCF-Toolkit-10.md`
- `ASCF-Plugin.md` + `ASCF-Plugin-9.md`
- `ASCF运行时.md` + `ASCF运行时-8.md`

## 检索建议

1. 先读本索引，再读专项文档。
2. 排障问题优先读 `TROUBLESHOOTING_INDEX.md`。
3. 需要结构化映射时读取 `manifest.json`（包含 `query_playbooks`）。
4. 需要示例代码路由时读取 `templates/ascf/template-manifest.json`。
5. 需要全量文档标签时读取 `doc-tagging.json` + `DOC_INVENTORY.txt`。
6. 需要标准化标签输出结构时读取 `TAGGING_TEMPLATE.md`。

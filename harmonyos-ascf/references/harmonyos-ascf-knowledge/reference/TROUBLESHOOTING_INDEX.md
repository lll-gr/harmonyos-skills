# ASCF Troubleshooting Index

## 使用方式

排障必须按以下顺序推进并输出结论：

1. **环境**：DevEco / ASCF 运行时 / Toolkit / Plugin 版本
2. **配置**：`app.json` / 页面配置 / `module.json5` / 权限
3. **代码**：API 调用方式、参数、生命周期时机
4. **工具链**：CLI、convert、build、安装链路

## 错误场景分组

### A. 账号与指纹

- `has-login接口运行报错.md`
- `账号.md`
- `获取华为账号用户信息.md`
- `开发指南.md`

适用关键词：`Fingerprint verification`、`11000101`、`client_id`、`has.login`

### B. DevEco / 本地调试

- `在DevEco-Studio调试运行ASCF元服务的时候报错.md`
- `在DevEco-Studio无法开启热重载功能.md`
- `在DevEco-Studio中找不到创建ASCF元服务项目模板.md`
- `调试时运行时版本过低.md`
- `使用云调试安装包失败.md`
- `模拟器运行问题处理.md`

适用关键词：调试失败、热重载无效、模板缺失、安装失败、运行时版本低

### C. 构建与工程配置

- `报错ERROR-build-profile-json5-file-not-found.md`
- `app-json配置pages字段重复报错.md`
- `项目json配置.md`
- `页面json配置.md`
- `构建元服务.md`
- `编译元服务.md`

适用关键词：build-profile、pages 字段重复、构建失败、编译失败

### D. 运行时 / 页面异常

- `转换为ASCF框架后运行白屏或异常.md`
- `路径不可用报错.md`
- `报错TypeError-Cannot-read-properties-of-undefined-(reading-hxml-).md`
- `报错-Failed-to-execute-createElement-on-Document.md`
- `异步引用主包或本包组件-无法显示.md`

适用关键词：白屏、页面空白、hxml undefined、组件不显示、路径报错

### E. CLI / Toolkit / Plugin

- `使用ASCF命令行工具.md`
- `报错ERROR-unknown-option---serve.md`
- `ASCF-Toolkit.md`
- `ASCF-Plugin.md`
- `获取ASCF插件.md`
- `devtool工具手动安装.md`

适用关键词：`ascf` 命令报错、option 不识别、plugin/toolkit 问题

### F. 迁移与转换

- `uni-App转换ASCF常见问题.md`
- `基于三方框架（uniapp等）编译为ASCF范式.md`
- `转换小程序源码时报错Output-path-is-error.md`
- `格式转换.md`
- `导入小程序资源.md`

适用关键词：uniapp、小程序转换、convert report、output path

## 最小排障输出模板

1. 复现条件（环境/命令/报错原文）
2. 根因判断（映射到 A-F 场景）
3. 修复步骤（3-5 条）
4. 验证方式（构建/运行/真机）
5. 参考文档（至少 2 个）

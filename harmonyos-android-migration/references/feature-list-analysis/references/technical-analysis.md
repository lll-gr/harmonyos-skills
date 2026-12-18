# 版本阶段、技术栈、SDK/SO 与权限分析

## 目录

1. 版本阶段
2. 技术栈
3. SDK 与 SO 依赖
4. Android 权限
5. 证据与置信边界

## 1. 版本阶段

`release_stage` 表示功能在产品能力分层中的建议归属，不等同于 Git 历史中的真实首发版本。除非版本文档、标签或提交记录明确证明，否则不要声称某功能“在某版本首次上线”。

- `mvp`：形成产品最小可用闭环不可缺少的入口、操作或结果。移除后，目标用户无法完成主要价值路径。例如电商应用的商品浏览、购物车、下单和最基本登录。
- `core`：不阻断最小闭环，但显著影响主流使用、信任、留存、效率或常见异常处理。例如搜索、地址管理、订单状态、退款和核心设置。
- `full`：扩展体验、生态入口、运营能力、个性化、低频辅助功能或高级能力。例如贡献者页面、主题颜色、社区入口和非必要第三方登录。
- `uncertain`：缺少产品定位、目标用户或路线图，无法可靠归类。

每条功能填写 `release_stage` 和 `release_rationale`。判定以用户价值链为依据，不按代码复杂度、文件数量或开发成本分类。跨仓对齐后的同一功能共享版本阶段；平台特有功能可独立分类。

## 2. 技术栈

技术栈记录功能的实际实现语言或运行表面，而不是整个仓库使用过的所有语言。允许值：

- `java`
- `kotlin`
- `cpp`
- `react-native`
- `flutter`
- `h5`
- `swift`
- `objective-c`
- `arkts`
- `javascript`
- `typescript`
- `other`
- `unknown`

逐功能沿入口、页面、桥接层和主要效果调用记录 `technology_stack`。混合实现保留多个值，例如 `kotlin + cpp`、`react-native + kotlin`、`kotlin + h5`。WebView 只有在该功能的主要交互内容由 Web 页面承载时才标记 `h5`；仅打开一个外部网页时，不把原生入口本身改判为 H5。

`technology_evidence` 优先引用实现文件、构建配置、桥接注册或 WebView 加载位置。仅凭仓库存在某种文件后缀，不能把该语言归到所有功能。

## 3. SDK 与 SO 依赖

使用 `external_dependencies.status` 表示功能是否依赖第三方 SDK 或原生动态库：

- `present`：已证明存在直接或传递依赖，且功能路径会使用它。
- `none`：完成构建依赖、导入/调用、JNI/动态加载和本地库目录复核后，未发现该功能依赖。
- `uncertain`：依赖由插件、远端配置、动态加载、闭源 AAR/XCFramework 或构建产物引入，无法确认。
- `not-applicable`：该实现不存在或该项不适用。

`items[]` 字段：

- `name`：可识别的 SDK、包、AAR、framework 或 SO 名称。
- `kind`：`sdk` 或 `so`。
- `provenance`：`open-source|closed-source|mixed|unknown`。只有许可证、官方说明或仓库源码能证明开闭源属性；不要根据厂商名猜测。
- `linkage`：`direct|transitive|dynamic|unknown`。
- `required`：该功能主路径是否必须依赖此项。
- `purpose`：该依赖在功能中的作用。
- `evidence`：构建声明、import/调用、桥接、`System.loadLibrary`、`dlopen`、打包配置或实际库文件证据。

`present` 必须同时建立“依赖被引入”和“功能确实调用/桥接/加载它”两段证据。已存在的功能实现不得使用 `not-applicable`；确认无依赖用 `none`，无法静态闭合用 `uncertain`。

人类可读清单必须显示字段名称，不得要求读者记忆括号内字段顺序。例如：`Retrofit / OkHttp【依赖类型：SDK；开闭源属性：待核实（仓库内证据不足）；主流程必要性：主流程必需；链接方式：直接依赖；用途：调用后端业务接口】`。机器字段为 `unknown` 时，不要只显示“未知”。

Android 优先检查 Gradle version catalog、`dependencies`、AAR/JAR、`jniLibs`、CMake/ndkBuild、JNI 注册与 `System.loadLibrary`。iOS 检查 SPM、CocoaPods、XCFramework/framework 与链接配置。RN/Flutter 同时检查 JS/Dart 包和原生插件层。

`none` 必须填写 `negative_searches`，至少记录依赖声明与调用/加载链两类复核；无法排除传递或动态依赖时使用 `uncertain`。

## 4. Android 权限

使用 `android_permissions.status`：

- `present`：功能会读取受权限保护的资源或调用需要权限的 API。
- `none`：复核 Manifest、运行时申请、相关 API 与库调用后，确认无需 Android 权限。
- `uncertain`：权限可能由依赖库、系统 picker、不同 API 级别或动态模块引入。
- `not-applicable`：非 Android 实现或功能未实现。

`items[]` 字段：

- `name`：完整权限名，例如 `android.permission.CAMERA`。
- `requirement`：`install-time|runtime|special|conditional|unknown`。
- `required_when`：触发权限的用户条件或 Android 版本条件。
- `purpose`：权限在功能中的用途。
- `evidence`：Manifest 声明、运行时申请、权限检查和受保护 API 调用。

`present` 至少要有运行时申请/检查或受保护 API 调用证据；只有 Manifest 声明时不能直接判为该功能依赖权限。

Manifest 中声明权限不等于每个功能都依赖该权限。必须把权限申请或受保护 API 调用关联到具体用户路径。使用系统 Photo Picker、SAF、分享面板等不要求应用权限的系统能力时，按实际 API 判定，不要因为“选图/选文件”字样自动标记存储权限。

`none` 必须填写 `negative_searches`，至少覆盖 Manifest/配置与运行时申请/API 调用；仅有 Manifest 声明而找不到功能调用链时标记 `uncertain`。

## 5. 证据与置信边界

- 技术属性证据与功能实现证据分开记录，但都必须使用仓库相对路径和精确行号。
- 构建文件只能证明依赖被打包，不能单独证明某功能实际使用该依赖；还需 import、调用或桥接证据。
- 二进制文件存在只能证明可能被打包。无法追到加载与功能调用时使用 `uncertain`。
- 许可证文件可证明开源属性；营销页、包名印象或厂商声誉不能。
- 权限声明只能证明应用请求过权限；功能级依赖还需权限检查、请求或受保护 API 调用。
- 动态特性、反射、服务端下发、Web 容器和插件体系无法静态闭合时，明确记录待确认原因。

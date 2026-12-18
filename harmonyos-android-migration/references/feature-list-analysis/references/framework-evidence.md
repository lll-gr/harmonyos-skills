# 多平台证据路由

## 目录

1. 通用顺序
2. Android
3. HarmonyOS
4. iOS
5. Flutter
6. React Native 与 Web
7. 技术、依赖与权限证据
8. 负向复核

## 1. 通用顺序

按“入口 → 路由声明 → 可见控件 → 交互回调 → 目标/效果 → 条件”追踪。优先读取发布源码与资源，再用 UI 测试、用户文档和截图补强。

## 2. Android

优先证据：

- `AndroidManifest.xml` 的 MAIN/LAUNCHER Activity、activity alias、deep link。
- Navigation XML 的 destination/action/deepLink。
- Compose `NavHost`、`composable`、`navigation`、`navigate`。
- `startActivity`、Fragment transaction、NavController 调用。
- `res/menu`、preferences XML、layout 的可点击控件与 `android:title/text/contentDescription`。
- `onClick`、`clickable`、`setOnClickListener`、菜单选择分发。
- `res/values/strings.xml` 用于解析资源键，不能单独证明功能。

注意 flavor、manifest merge、`android:enabled/visible`、feature flag、账号态和 legacy/compose 双实现。

## 3. HarmonyOS

优先证据：

- `module.json5` 中 abilities、skills、srcEntry 与 exported。
- `resources/base/profile/main_pages.json` 与 `windowStage.loadContent`。
- `Navigation`、`NavDestination`、`NavPathStack.pushPath*`、`router.pushUrl/replaceUrl`。
- `Tabs`、`TabContent`、`.onClick/.onChange/.onSubmit`。
- `resources/*/element/string.json` 用于解析 `$r('app.string.*')`。
- Want、系统 picker、分享、设置页等外部能力调用。

注意 ArkTS 移植仓常保留大量未接线的 Activity/Fragment 同名类；只有正式 `@Entry`/Ability 页面和实际组件引用能证明 UI 可达。preview、catalog、mock 页面需单独标记。

## 4. iOS

优先证据：

- `@main` App、`WindowGroup`、App/SceneDelegate、Info.plist scene 与 URL types。
- SwiftUI `NavigationStack`、`NavigationLink`、`navigationDestination`、`sheet/fullScreenCover`、Button。
- UIKit storyboard segue、`present`、`pushViewController`、target-action。
- `Localizable.strings/.xcstrings` 与 accessibility label。

注意 Storyboard/XIB 连接、Coordinator、URL scheme 和编译 target membership。

## 5. Flutter

优先证据：

- `MaterialApp/CupertinoApp` 的 home、routes、onGenerateRoute。
- `Navigator.push*`、GoRouter、AutoRoute、RouterDelegate。
- `onTap/onPressed/onSelected/onSubmitted`、BottomNavigationBar、TabBar、Drawer。
- ARB、本地化生成调用与 widget tests。

注意生成路由、条件 import、flavor entrypoint 和 dead widget。

## 6. React Native 与 Web

优先证据：

- NavigationContainer 和 stack/tab/drawer route 声明。
- `navigation.navigate`、router push/replace、Link。
- Pressable/Touchable/Button 与 `onPress/onClick/onSubmit`。
- 路由文件系统、菜单配置、国际化资源和 feature flag。

注意仅注册未挂载的 screen、Storybook、demo route、开发菜单和服务端下发导航。

## 7. 技术、依赖与权限证据

Android：

- 技术栈：功能页面和效果调用所在的 `.kt/.java/.cpp` 文件、Compose/View/XML、JNI 桥接。
- SDK：Gradle/version catalog、AAR/JAR、插件声明，以及对应 import/初始化/调用。
- SO：`jniLibs/**/*.so`、CMake/ndkBuild、JNI 方法、`System.loadLibrary`/`ReLinker`。
- 权限：Manifest `uses-permission`、Activity Result permission contract、`requestPermissions`、权限检查和受保护 API。

iOS：

- 技术栈：Swift/Objective-C/Objective-C++ 页面、Coordinator 与桥接头。
- SDK/二进制：SPM、Podfile/Podfile.lock、framework/XCFramework、link phases、动态加载。
- 权限/能力：Info.plist usage description、entitlements 与实际 API 调用；不写入 `android_permissions`，使用 `not-applicable`。

Flutter / React Native：

- 技术栈：Dart 或 JS/TS 页面加原生插件/桥接层；不能只标跨端框架而遗漏功能实际依赖的 Kotlin/Java/Swift/Objective-C/CPP 层。
- SDK：`pubspec.yaml`、`package.json`、lockfile、plugin registration 与原生包管理配置。
- 权限：Android 侧继续沿 Manifest、运行时申请和插件原生实现追踪到具体功能。

Web/H5：

- 技术栈：路由页面、组件和网络/浏览器 API 调用；原生 WebView 容器与 H5 内容分别记录。
- SDK：包管理清单只能证明项目依赖；需结合 import/调用证明功能使用。
- Android 权限通常 `not-applicable`；若 H5 在 Android WebView 中通过 JS bridge 调用原生受权限能力，则记录在承载该功能的 Android 实现中。

## 8. 负向复核

判定 `absent` 前至少完成：

1. 用目标语言、英文、同义词、资源键和常见动词检索。
2. 检索相关路由、页面类、菜单、设置项和回调。
3. 从正式入口反向确认没有动态注册或条件分支。
4. 检查生成代码、配置文件、feature flag、依赖模块与深链。
5. 检查是否以图标/无障碍标签而非文本呈现。
6. 记录检索项到 `negative_searches`；仍不能排除时标记 `uncertain`。

SDK/SO 与权限的 `none` 还需分别完成 [technical-analysis.md](technical-analysis.md) 规定的构建声明、加载/调用链、Manifest 和运行时申请/API 复核。


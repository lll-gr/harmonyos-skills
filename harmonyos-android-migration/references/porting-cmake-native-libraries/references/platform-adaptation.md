# 平台扫描与能力适配

## 搜索候选

在项目目录使用 `rg --files` 发现源码与构建文件，再搜索以下候选；检查依赖源码、生成配置与宏别名。忽略构建缓存，无法访问的依赖明确标为扫描缺口。

```sh
rg -n '__ANDROID__|__ANDROID_API__|ANDROID_NDK|ANDROID_ABI|CMAKE_SYSTEM_NAME|__linux__|__OHOS__' .
rg -n 'jni\.h|JNIEnv|JavaVM|JNI_OnLoad|Java_|RegisterNatives|napi_|node_api|NAPI_MODULE' .
rg -n 'android/|sys/system_properties|__android_|AAsset|ANativeWindow|ALooper|AHardwareBuffer|AAudio|AMedia|OpenSL|GLES|EGL' .
rg -n 'find_package|find_library|target_link_libraries|IMPORTED|add_subdirectory|FetchContent|ExternalProject|try_run|pkg_check_modules' -g CMakeLists.txt -g '*.cmake' .
```

补查 `#ifdef ANDROID`、自定义 `PLATFORM_*`、`#if !defined(...)`、嵌套/组合条件、CMake `if(ANDROID)`、生成器表达式和 Gradle 传入的 defines。动态加载字符串、硬编码 Android 路径、Bionic 扩展、汇编/CPU 优化、Java 回调及传递依赖也可能形成平台耦合。

扫描还需覆盖 `AndroidBitmap_*`、`AndroidBitmapInfo`、`android/bitmap.h` 等直接 API/类型依赖。平台专用源文件可能完全没有条件宏；报告应分别记录“平台宏命中情况”和“直接平台依赖”，不能相互替代。

不能机械替换 `__ANDROID__` 为鸿蒙宏，或给每个条件都追加 `|| defined(__OHOS__)`。对当前目标以编译器预处理输出和 `compile_commands.json` 验证命中的源文件与分支；对其他配置记录覆盖范围。

## Native 能力候选表

以下是检索方向，不是已验证的一对一替换承诺。按用户目标 SDK/API 查询官方 C API，并在本地头文件和库中核对符号；报告中保存查证链接和 SDK 版本。

| Android 依赖 | 鸿蒙检索方向 | 必须检查的差异 |
| --- | --- | --- |
| `__android_log_*` / `android/log.h` | HiLog Native API | 格式、隐私标记、domain/tag、链接库 |
| `AAssetManager` | Native ResourceManager / RawFile | 资源包语义、管理器初始化、句柄释放；初始化可能依赖上层 |
| `ANativeWindow` / Surface | NativeWindow / NativeBuffer | Surface 来源、像素格式、buffer 生命周期、线程 |
| AAudio / OpenSL ES | OHAudio | 回调模型、低延迟支持、流状态和设备能力 |
| MediaCodec / `AMedia*` | Native AVCodec / AVFormat 等 | 编解码格式、异步回调、缓冲区所有权、最低 API |
| Bitmap / `jnigraphics` | Native Image / PixelMap | 数据布局、stride、alpha、对象来源 |
| EGL / GLES | SDK 提供的 EGL / GLES | 扩展、窗口接口、上下文线程与链接依赖 |
| 属性、Looper、Binder、Bionic 扩展 | 公共 C API / 已支持的 POSIX / 平台抽象 | 可能无公开等价能力，不能依赖内部系统接口 |
| JNI / Java 服务 / N-API | 核心接口拆分与绑定重写清单 | 不在本技能中重写绑定，不提供伪实现 |

优先保持行为与公开 C/C++ 接口。能使用目标 SDK 已支持的标准接口时，不必引入平台专有能力。需要上层提供资源管理器、窗口或上下文的接口，在报告中明确初始化契约；不能凭空构造句柄。

## 图像缓冲区适配

涉及 Bitmap/PixelMap 时，分别核对接口要求的**输入缓冲区格式**与**目标对象格式**，以及 stride、通道顺序、位深、alpha 和字节序；不能从目标格式选项反推输入格式。例如，若选定 SDK 的创建接口要求 BGRA8888 输入，原 RGB565 数据必须先显式转换，不能只设置格式枚举后直接传入。

确认输入缓冲区是否复制、何时可释放、输出句柄由谁释放，以及是否需要可编辑对象。原位锁定/写入改为创建新对象会改变对象身份、分配次数和拷贝成本，应作为行为差异报告并验证。锁定或创建失败后停止使用该资源，传播真实错误；资源转换不等于完成 JNI/N-API 绑定重写。

资料入口：

- [OpenHarmony NDK 构建概述](https://gitcode.com/openharmony/docs/blob/master/zh-cn/application-dev/napi/build-with-ndk-overview.md)
- [华为三方库适配指南](https://developer.huawei.com/consumer/cn/doc/games-guides/games-2dx-adapt-third-library-0000002290527381)

OpenHarmony 文档可用于理解工具链，但不代表用户目标 HarmonyOS SDK 的每个 API 都可用；最终以选定发行版的文档与 SDK 为准。

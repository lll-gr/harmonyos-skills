# 构建配置对照模板：Android ↔ HarmonyOS

用于把 Android 的 native 构建配置平移为鸿蒙构建配置。

## 一、整体配置位置对照

| 关注点 | Android | HarmonyOS |
|--------|---------|-----------|
| 模块构建脚本 | `app/build.gradle`（或 `.kts`） | `entry/build-profile.json5` |
| 包/模块声明 | `build.gradle` 的 `android { }` | `oh-package.json5` |
| 原生构建脚本 | `src/main/cpp/CMakeLists.txt` 或 `jni/Android.mk` | `src/main/cpp/CMakeLists.txt` |
| ABI 过滤 | `android.defaultConfig.ndk.abiFilters` | `buildOption.externalNativeOptions.abiFilters` |
| 预编译 .so 目录 | `src/main/jniLibs/<abi>/` | `entry/libs/<abi>/`（或 CMake IMPORTED） |

## 二、build.gradle → build-profile.json5

### Android（app/build.gradle）

```gradle
android {
    defaultConfig {
        ndk { abiFilters 'arm64-v8a', 'armeabi-v7a' }
    }
    externalNativeBuild {
        cmake {
            path "src/main/cpp/CMakeLists.txt"
            version "3.22.1"
        }
    }
}
```

### HarmonyOS（entry/build-profile.json5）

```json5
{
  "app": { "signingConfigs": [], "products": [{ "name": "default", "signingConfig": "default" }] },
  "modules": [
    {
      "name": "entry",
      "srcPath": "./entry",
      "targets": [
        {
          "name": "default",
          "applyToProducts": ["default"],
          "buildOption": {
            "externalNativeOptions": {
              "path": "./src/main/cpp/CMakeLists.txt",
              "arguments": "",
              "cppFlags": "",
              "abiFilters": ["arm64-v8a", "x86_64"]
            }
          }
        }
      ]
    }
  ]
}
```

## 三、CMakeLists.txt 对照

### Android 版

```cmake
cmake_minimum_required(VERSION 3.18)
project(mylib)

add_library(mylib SHARED native.cpp)

find_library(log-lib log)
target_link_libraries(mylib ${log-lib})
```

### HarmonyOS 版（差异点：日志库、头文件、三元组）

```cmake
cmake_minimum_required(VERSION 3.5.0)
project(mylib)

add_library(mylib SHARED napi_init.cpp)

# 鸿蒙日志库替换 Android 的 liblog
target_link_libraries(mylib PUBLIC libhilog_ndk.z.so)
```

对应头文件替换：

| Android | HarmonyOS |
|---------|-----------|
| `<android/log.h>` + `__android_log_print` | `<hilog/log.h>` + `OH_LOG_Print` |

## 四、Android.mk（ndk-build）→ CMakeLists.txt

### Android.mk（遗留）

```makefile
LOCAL_PATH := $(call my-dir)
include $(CLEAR_VARS)
LOCAL_MODULE := mylib
LOCAL_SRC_FILES := native.cpp
LOCAL_LDLIBS := -llog
include $(BUILD_SHARED_LIBRARY)
```

### 等价 CMakeLists.txt（鸿蒙）

```cmake
cmake_minimum_required(VERSION 3.5.0)
project(mylib)
add_library(mylib SHARED napi_init.cpp)
target_link_libraries(mylib PUBLIC libhilog_ndk.z.so)
```

## 五、预编译 .so 引入对照

### Android（jniLibs 目录，自动打包）

```
app/src/main/jniLibs/arm64-v8a/libfoo.so
```

无需额外配置，Gradle 自动打入 APK。

### HarmonyOS（CMake IMPORTED）

```cmake
add_library(foo SHARED IMPORTED)
set_target_properties(foo PROPERTIES IMPORTED_LOCATION
    ${CMAKE_SOURCE_DIR}/../libs/${CMAKE_ANDROID_ABI}/libfoo.so)  # 注意用 OHOS 变量
target_link_libraries(mylib PUBLIC foo)
```

或将预编译 .so 放 `entry/libs/arm64-v8a/libfoo.so`，在 CMake 里引入。

## 六、交叉编译工具链对照

| 项 | Android NDK | HarmonyOS NDK |
|----|-------------|---------------|
| 编译器 | `$NDK/toolchains/llvm/prebuilt/<host>/bin/aarch64-linux-android<api>-clang` | `$OHOS_SDK/native/llvm/bin/clang` |
| 目标三元组 | `aarch64-linux-android` | `aarch64-linux-ohos` |
| sysroot | `$NDK/toolchains/llvm/prebuilt/<host>/sysroot` | `$OHOS_SDK/native/sysroot` |
| C++ 库 | `libc++`（`-stdlib=libc++` 默认） | `libc++`（默认） |

### 编译命令对照

Android：

```bash
$NDK/toolchains/llvm/prebuilt/darwin-x86_64/bin/aarch64-linux-android21-clang \
  -shared -fPIC -o libmylib.so mylib.c
```

HarmonyOS：

```bash
$OHOS_SDK/native/llvm/bin/clang \
  --target=aarch64-linux-ohos --sysroot=$OHOS_SDK/native/sysroot \
  -shared -fPIC -o libmylib.so mylib.c
```

## 七、系统库依赖对照（常用）

| Android 库 | HarmonyOS 库 | 用途 |
|-----------|--------------|------|
| `-llog` / `liblog.so` | `libhilog_ndk.z.so` | 日志 |
| `-lz` / `libz.so` | `libz.so` | 压缩 |
| `-lcrypto -lssl` | 系统 OpenSSL 或自编 | 加解密 |
| `-landroid` | 无对应（用 Native API） | Android 特有（如 AssetManager） |
| OpenGL ES | `libGLESv3.so` / EGL | 图形（鸿蒙用 XComponent + OpenGL） |
| `libdl.so` | `libdl.so` | 动态加载 |
| `-lm` | `libm.so` | 数学库 |

## 八、验证命令

| 步骤 | Android | HarmonyOS |
|------|---------|-----------|
| 构建 | `./gradlew assembleDebug` | DevEco 构建 / `hvigorw assembleHap` |
| 产物 | `app/build/intermediates/.../cmake/.../libmylib.so` | `entry/build/default/intermediates/libs/default/<abi>/libmylib.so` |
| 产物检查 | `unzip -l app-debug.apk | grep .so` | 解包 HAP 检查 `libs/<abi>/` |

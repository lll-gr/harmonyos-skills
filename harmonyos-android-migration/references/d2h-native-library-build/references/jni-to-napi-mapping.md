# JNI ↔ NAPI 函数对照速查表

本表用于把 Android JNI 桥接代码逐函数改写为 HarmonyOS NAPI 代码。

## 一、环境与模块注册

| 目的 | Android JNI | HarmonyOS NAPI |
|------|-------------|----------------|
| 头文件 | `#include <jni.h>` | `#include "napi/native_api.h"` |
| 环境类型 | `JNIEnv *env` | `napi_env env` |
| 导出函数签名 | `JNIEXPORT jstring JNICALL Java_pkg_Class_method(JNIEnv *env, jobject thiz, ...)` | `static napi_value method(napi_env env, napi_callback_info info)` |
| 获取参数 | 直接来自函数形参 | `napi_get_cb_info(env, info, &argc, args, &this_arg, nullptr)` |
| 模块加载 | `System.loadLibrary("x")` 触发 `JNI_OnLoad` | `import x from 'libx.so'` 触发 `napi_module_register` |
| 模块注册 | `JNI_OnLoad(JavaVM*, void*)` 返回版本号 | `static napi_module m = { .nm_register_func = Init, .nm_modname = "x" };` + `__attribute__((constructor)) void f(){ napi_module_register(&m); }` |
| 导出方法 | `RegisterNatives` 或静态命名 | `napi_define_properties(env, exports, n, desc)` |

## 二、基础类型转换

| Java/Kotlin | JNI | NAPI 取值 | NAPI 构造 |
|-------------|-----|-----------|-----------|
| `String` | `jstring` | `napi_get_value_string_utf8` | `napi_create_string_utf8` |
| `int` | `jint` | `napi_get_value_int32` | `napi_create_int32` |
| `long` | `jlong` | `napi_get_value_int64` / `napi_get_value_bigint_int64` | `napi_create_int64` / `napi_create_bigint_int64` |
| `double` | `jdouble` | `napi_get_value_double` | `napi_create_double` |
| `boolean` | `jboolean` | `napi_get_value_bool` | `napi_get_boolean` |
| `void` | `void` | — | `napi_get_undefined` |
| `null` | `nullptr` | `napi_get_null` | `napi_get_null` |
| `byte[]` | `jbyteArray` | `napi_get_typedarray_info` / `napi_get_arraybuffer_info` | `napi_create_arraybuffer` / `napi_create_typedarray` |

## 三、对象与数组

| 目的 | JNI | NAPI |
|------|-----|------|
| 创建对象 | `env->NewObject(cls, ctor, ...)` | `napi_new_instance(env, ctor, ...)` |
| 取字段 | `env->GetObjectField` | `napi_get_named_property` / `napi_get_property` |
| 设字段 | `env->SetObjectField` | `napi_set_named_property` / `napi_set_property` |
| 创建数组 | `env->NewObjectArray` | `napi_create_array` / `napi_create_array_with_length` |
| 取数组元素 | `env->GetObjectArrayElement` | `napi_get_element` |
| 设数组元素 | `env->SetObjectArrayElement` | `napi_set_element` |

## 四、函数与回调

| 目的 | JNI | NAPI |
|------|-----|------|
| 创建回调函数 | `env->NewGlobalRef(obj)` + 回调方法 ID | `napi_create_function` / `napi_create_threadsafe_function` |
| 调用 Java/ArkTS 方法 | `env->CallVoidMethod` / `CallStaticObjectMethod` | `napi_call_function` |
| 跨线程回调 | JNI 线程 attach + CallMethod | `napi_threadsafe_function`（`napi_call_threadsafe_function`） |
| 保持引用 | `env->NewGlobalRef` | `napi_create_reference` |
| 释放引用 | `env->DeleteGlobalRef` | `napi_delete_reference` |

## 五、异常与字符串

| 目的 | JNI | NAPI |
|------|-----|------|
| 抛异常 | `env->ThrowNew(cls, msg)` | `napi_throw_error` / `napi_throw_type_error` / `napi_throw_range_error` |
| 检查异常 | `env->ExceptionCheck()` | `napi_is_exception_pending` |
| 取字符串 | `GetStringUTFChars` + `ReleaseStringUTFChars` | `napi_get_value_string_utf8` |
| 字符串长度 | `GetStringUTFLength` | 先 `napi_get_value_string_utf8` 传 `nullptr` 取长度，再取内容 |

## 六、同步/异步

| 场景 | JNI | NAPI |
|------|-----|------|
| 同步返回 | 直接 return | 直接 return `napi_value` |
| 异步 | 用 Java 线程 + 回调 | `napi_create_async_work` + `napi_queue_async_work`，完成时 `napi_create_promise` / 回调 |
| Promise | 无内置，需 Java 侧 CompletableFuture | `napi_create_promise` + `napi_resolve_deferred` / `napi_reject_deferred` |

## 七、内存与生命周期

| 目的 | JNI | NAPI |
|------|-----|------|
| 分配 | `env->NewByteArray` / malloc | `napi_create_arraybuffer`（GC 托管）或 `malloc` 自行管理 |
| 外部缓冲 | `NewDirectByteBuffer` / `GetDirectBufferAddress` | `napi_create_external_arraybuffer` / `napi_get_arraybuffer_info` |
| 释放 | `env->DeleteLocalRef` | `napi_delete_reference`（引用）/ 托管内存自动回收 |

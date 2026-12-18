# ArkTS/NAPI 验证 Demo 模板

本模板规范 `d2h-native-library-verify` 第 4–6 步的 demo 生成。按 api-map 的用例数生成卡片式验证页；
`bridge-required` 库先按「二」生成桥接模块。所有代码放验证专用目录，不混入业务实现。

## 一、工程布局

```
entry/src/main/
├── libs/arm64-v8a/libdemo.so          # 被验证的 OHOS 库（不入业务模块）
├── cpp/                                # 仅 bridge-required 库需要
│   ├── CMakeLists.txt
│   └── demo_bridge.cpp                 # 纯转发桥接层
├── ets/pages/NativeVerifyDemo.ets      # 验证页（卡片列表）
└── resources/base/profile/main_pages.json  # 注册页面
```

## 二、NAPI 桥接层（仅 bridge-required）

**原则：只做类型转发，不含任何业务逻辑**——桥接层引入的差异会污染验证结论。

```cpp
// demo_bridge.cpp：libdemo.so 导出 int add(int, int)
#include "napi/native_api.h"

extern int add(int a, int b);  // 与 .so 导出一一对应（对照 api-map ohos_symbol）

static napi_value Add(napi_env env, napi_callback_info info) {
    size_t argc = 2;
    napi_value args[2] = {nullptr};
    napi_get_cb_info(env, info, &argc, args, nullptr, nullptr);
    int32_t a = 0, b = 0;
    napi_get_value_int32(env, args[0], &a);
    napi_get_value_int32(env, args[1], &b);
    napi_value result;
    napi_create_int32(env, add(a, b), &result);   // 转发调用
    return result;
}

EXTERN_C_START
static napi_value Init(napi_env env, napi_value exports) {
    napi_property_descriptor desc[] = {
        { "add", nullptr, Add, nullptr, nullptr, nullptr, napi_default, nullptr },
        // ...api-map 每个 ohos_symbol 一条
    };
    napi_define_properties(env, exports, sizeof(desc) / sizeof(desc[0]), desc);
    return exports;
}
EXTERN_C_END

static napi_module demoBridgeModule = {
    .nm_version = 1, .nm_flags = 0, .nm_filename = nullptr,
    .nm_register_func = Init, .nm_modname = "demo_bridge",
    .nm_priv = nullptr, .reserved = { 0 },
};
extern "C" __attribute__((constructor)) void RegisterDemoBridge(void) {
    napi_module_register(&demoBridgeModule);
}
```

`CMakeLists.txt`：

```cmake
cmake_minimum_required(VERSION 3.5.0)
project(demo_bridge)
add_library(demo_bridge SHARED demo_bridge.cpp)
target_link_libraries(demo_bridge PUBLIC libdemo.so)   # 链接被验证库
```

类型映射按 `d2h-native-library-build` §6.4（jstring→napi_value 等）。

## 三、类型声明（`.d.ts`）

`entry/src/main/cpp/types/demo_bridge/index.d.ts`（napi-ready 库把模块名换成 `libdemo.so`）：

```typescript
export const add: (a: number, b: number) => number;
// ...api-map 每个 API 一条；签名与 ohos_symbol 实际原型一致（从 .h/文档核对，不确定查 d2h-cloud-knowledge）
```

## 四、验证页（ArkTS）

> 按钮交互的已知坑（真实工程踩过）：
> ① `List`/`ListItem` 内的 `Button.onClick` 在部分版本被列表点击拦截吞掉——用 `Scroll`+`Column`+`ForEach` 替代；
> ② ForEach 的 key 用会变的字段（如 `api+input`）会在数据更新时重建条目、闭包 `i` 可能失效——用稳定唯一 key（`api`）；
> ③ ArkUI V1 `@State` 对**对象数组**深层观察失效——`map` 重赋值新数组仍不刷新条目文本；**改用 V2 状态管理**（`@ObservedV2` class + `@Trace` 字段 + `@ComponentV2`/`@Local`），`this.cases[i].actual = ...` 直接赋值即刷新；
> ④ `aboutToAppear` 若已自动执行全部用例，按钮重跑同命令结果相同 → 「点击无变化」其实是正常现象；加「运行中...」即时反馈让点击必有可见变化。
> **且按钮 demo 本就脆弱，功能验证首选 Hypium 测试用例（见 hypium-test-template.md）**。

**结果颜色规范**：`actual` 文本动态着色——`✗`（失败/差异/未实现）与**`异常:`** **红色**、`✓`（通过）**绿色**、`运行中...`/`-` 灰色：

```typescript
.fontColor(
  (this.cases[i].actual.startsWith('✗') || this.cases[i].actual.startsWith('异常'))
    ? Color.Red : Color.Green)
```

```typescript
// NativeVerifyDemo.ets：api-map 每条用例一个卡片
import bridge from 'libdemo_bridge.so';   // napi-ready 库：import demo from 'libdemo.so'

interface ApiCase {
  api: string;            // 'add'
  input: string;          // '1, 2'（取 api-map demo_input）
  expected: string;       // '3'（取 api-map android_expected）
  actual: string;         // 运行时填写
}

@Entry
@Component
struct NativeVerifyDemo {
  @State cases: ApiCase[] = [
    { api: 'add', input: '1, 2', expected: '3', actual: '-' },
    // ...每条 api-map 用例一顶；多输入场景拆多条
  ];

  runCase(i: number): void {
    const c = this.cases[i];
    try {
      // 按 api 生成调用（add → bridge.add(1, 2)；参数从 demo_input 解析）
      const out = bridge.add(1, 2);
      c.actual = String(out);
    } catch (e) {
      c.actual = '异常: ' + JSON.stringify(e);   // 异常路径也是验证对象（Android 侧行为对照）
    }
    this.cases[i] = c;
    // 同步写 hilog：api/input/expected/actual，供证据采集
    console.info(`[NATIVE_VERIFY] ${c.api} input=${c.input} expected=${c.expected} actual=${c.actual}`);
  }

  build() {
    List() {
      ForEach(this.cases, (c: ApiCase, i: number) => {
        ListItem() {
          Column({ space: 6 }) {
            Text(`${c.api}(${c.input})`).fontSize(16).fontWeight(FontWeight.Bold)
            Text(`期望: ${c.expected}   实际: ${c.actual}`)
              .fontColor(c.actual === c.expected ? Color.Green : Color.Red)
            Button('运行').onClick(() => this.runCase(i))
          }.width('100%').padding(12)
        }
      }, (c: ApiCase) => c.api + c.input)
    }
  }
}
```

## 四·五、无 UI 交互的自动执行与 CLI 签名

- **自动执行**：验证页 `aboutToAppear()` 里循环触发每个用例，`EntryAbility.loadContent` 直接指向验证页 → 启动即执行，无需人工点击「运行」按钮（无头运行时验证的前提）。
- **CLI 自动签名 + 部署采集**：见 [demo-build-sign-run.md](demo-build-sign-run.md)——hvigor headless 构建、复用本机 auto-sign 材料签名、`hdc install` + `aa start` + `hilog -x` 采集。

## 五、采集与回填

1. **运行**：逐卡片执行；`hdc shell hilog | grep NATIVE_VERIFY` 抓取输出存
   `.migration/native-libs/verify-evidence/<lib>/run.log`（日志格式必须保持
   `[NATIVE_VERIFY] api input=... expected=... actual=...`，采集器按此解析）。
2. **采集**：
   ```bash
   python3 ../d2h-native-library-verify/scripts/verify-ohos-native.py \
     --collect-diff .migration/native-libs/verify-evidence/<lib>/run.log \
     --ohos-lib libdemo.so --api-map .migration/native-libs/api-map.json --json
   ```
   三态自动判定（一致/不一致/未运行 `-`）、异常路径记 note、证据=日志:行号；
   同一用例重跑取最后一次。
3. **复核合并**：AI 核对草稿（期望值来源、未运行用例改 `unverifiable` 并注明原因、
   差异描述补 note）后合并回 `verify-report.json` 的 `functional_diffs[]`。
4. **沉淀**：可断言用例交 `d2h-hypium-forge` 生成回归测试；差异项打回 `d2h-native-library-build` 处置。

## 六、检查单

- [ ] api-map 覆盖校验 0 缺失（或缺失项已记 inconsistent/unverifiable）
- [ ] bridge-required 库桥接层无业务逻辑（纯转发）
- [ ] 每条用例的证据文件存在（日志/截图）
- [ ] `android_expected` 的来源已注明（真机采集 / 源码推断）
- [ ] 差异清单三态齐备，无「猜测为一致」的条目

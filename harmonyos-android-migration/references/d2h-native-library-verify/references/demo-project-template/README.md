# Demo 工程完整模板

重建 demo 工程时**必须一次性复制全部文件**——不允许"只写测试不写验证页"的部分构建。

## 必须同时存在的文件清单（缺一不可）

| 文件 | 作用 | 漏掉的症状 |
|------|------|-----------|
| `EntryAbility.ets` → loadContent **pages/NativeVerifyDemo** | 启动直接进验证页 | 打开只显示 Index 文字 |
| `NativeVerifyDemo.ets` | 14 项验证卡片（V2 状态、红绿结果） | 无界面 |
| `main_pages.json` 含 **pages/NativeVerifyDemo** | 页面注册 | 路由报错 |
| `FFmpegVerify.test.ets` | Hypium 断言测试 | `aa test` 无用例 |
| `List.test.ets` | 测试聚合 | 测试不执行 |
| `ohosTest/module.json5` + `entry/build-profile.json5` 含 `ohosTest` target | 测试 HAP 产出 | 不生成测试 HAP |

## 重建步骤（原子操作，不可拆分）

```bash
# 1. 复制全部模板文件到目标目录
# 2. ohpm install @sj/ffmpeg
# 3. 替换 oh_modules 里的 so 为待测 so
# 4. hvigorw assembleHap（app）
# 5. hvigorw --mode module -p module=entry@ohosTest assembleHap（test）
# 6. CLI 签名 → 安装两个 HAP → aa test
```

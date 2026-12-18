# Hypium 测试用例验证模板（断言式，替代按钮 UI demo）

功能一致性验证的**推荐方式**：用 `@ohos/hypium` 写断言式测试用例，`hdc shell aa test` 无头运行。相比「验证页 + 按钮」的 UI demo，测试用例**可断言、可 CI、无 UI 交互、无响应式坑**（ArkTS `@State` 数组原地突变不刷新等）。

## 一、工程结构

```
entry/src/ohosTest/
├── module.json5                      # 测试模块（name 必须 "<模块名>_test"）
└── ets/test/
    ├── List.test.ets                 # testsuite 聚合
    └── Ability.test.ets              # 测试用例（断言）
```

`entry/oh-package.json5` 加 devDependency：

```json5
"devDependencies": { "@ohos/hypium": "1.0.25" }
```

`entry/build-profile.json5` 的 `targets` 必须含 `ohosTest`（否则测试 HAP 不产出）：

```json5
"targets": [ { "name": "default" }, { "name": "ohosTest" } ]
```

## 二、测试用例写法（Ability.test.ets）

> **用例生成规则（按 Android 使用面全量闭合）**：用例不是挑「好测的」子集，而是从 Android 源码对 so/a 的**全部使用点**生成——每个功能域（命令执行/音频播放/视频滤镜/元数据帧提取/可视化/播放器引擎/推流）每条映射 → 一个 `it` 用例或一条 `unverifiable` 登记，数量对账闭合。无 API 的功能域显式写 `it('xxx_no_ohos_api', ...)` 断言缺失（或登记 functional_diffs `unverifiable`），使差异清单完整覆盖使用面。

```typescript
import { describe, it, expect } from '@ohos/hypium';
import { FFmpeg } from '@sj/ffmpeg';

function run(cmd: string[]): Promise<string> {
  return new Promise<string>((resolve) => {
    let out = '';
    FFmpeg.execute(cmd, {
      logCallback: (msg: string) => { out += msg; },
      outputCallback: (msg: string) => { out += msg; },
    }).then(() => resolve(out)).catch(() => resolve(out));
  });
}

export default function ffmpegTest() {
  describe('FFmpegVerify', () => {
    it('ffmpeg_executes_version', 0, async () => {
      const out = await run(['ffmpeg', '-version']);
      expect(out).assertContain('ffmpeg version');
    });
    // ...每个功能一个 it 用例，assertContain/assertEqual 断言实际输出
  });
}
```

`List.test.ets`：

```typescript
import ffmpegTest from './Ability.test';
export default function testsuite() {
  ffmpegTest();
}
```

**常用用例模式**（按 Android 使用面）：

```typescript
// 音频播放（AudioPlayer.native_play → FFAudioPlayer）
it('audio_player_plays_wav', 0, async () => {
  const player = new FFAudioPlayer();
  player.url = `file://${filesDir}/test.wav`;
  player.prepare();
  await new Promise<void>((r) => setTimeout(r, 1500));
  expect(player.duration > 0).assertTrue();
  player.play();
  await new Promise<void>((r) => setTimeout(r, 1000));
  expect(player.playWhenReady).assertTrue();
  player.pause();
});

// 帧提取/截图（FFmpegMediaRetriever.getFrameAtTime → ffmpeg 截帧，无原生 API 用命令变通）
it('frame_extract_creates_image', 0, async () => {
  await run(['ffmpeg', '-f', 'lavfi', '-i', 'color=c=red:s=64x64:d=1', `${filesDir}/gen.mp4`, '-y']);
  await run(['ffmpeg', '-ss', '0', '-i', `${filesDir}/gen.mp4`, '-frames:v', '1', `${filesDir}/frame.jpg`, '-y']);
  // fs.accessSync 断言产物存在
});

// 取消（cancelTaskJni → FFAbortController，实测可能为真实差异——abort 未中断则断言失败=差异证据）
it('abort_cancels_task', 0, async () => {
  const c = new FFAbortController();
  const p = FFmpeg.execute([...转码...], { signal: c.signal });
  setTimeout(() => c.abort(), 200);
  try { await p; expect(false).assertTrue(); } catch (e) { /* 中断=符合预期 */ }
});
```

测试内获取 filesDir（rawfile 拷贝）用 `abilityDelegatorRegistry`（注意小写开头）：

```typescript
import { abilityDelegatorRegistry } from '@kit.TestKit';
const delegator = abilityDelegatorRegistry.getAbilityDelegator();
const ability = await delegator.getCurrentTopAbility();
const ctx = ability.context;  // ctx.filesDir / ctx.resourceManager
```

`module.json5`：

```json5
{
  "module": {
    "name": "entry_test",
    "type": "feature",
    "deviceTypes": [ "phone" ],
    "deliveryWithInstall": true,
    "installationFree": false
  }
}
```

## 三、构建 · 安装 · 运行（全 CLI）

```bash
export DEVECO_SDK_HOME="/Applications/DevEco-Studio.app/Contents/sdk"

# 应用 HAP
node <DevEco>/tools/hvigor/bin/hvigorw.js --mode module -p product=default assembleHap
# 测试 HAP（产物 entry/build/default/outputs/ohosTest/entry-ohosTest-signed.hap）
node <DevEco>/tools/hvigor/bin/hvigorw.js --mode module -p module=entry@ohosTest -p product=default assembleHap

hdc -t <设备> install -r entry-default-signed.hap
hdc -t <设备> install -r entry-ohosTest-signed.hap

hdc -t <设备> shell aa test -b <bundleName> -m <模块名>_test -s unittest OpenHarmonyTestRunner -s timeout 20000
```

## 四、结果判定

`aa test` 输出末尾：

```
OHOS_REPORT_RESULT: stream=Tests run: 4, Failure: 0, Error: 0, Pass: 4, Ignore: 0
TestFinished-ResultCode: 0
```

- `ResultCode: 0` 且 `Failure=0, Error=0` → 全部通过
- 断言失败 → `Failure>0` 且 `ResultCode` 非 0；结果作为 `functional_diffs[]` 的 `inconsistent` 证据

## 五、与功能差异清单的衔接

**unverifiable 登记规范**（无 API 的功能域不写测试用例，但必须登记——三要素句式）：

| functional_diffs 条目 | 值 |
|---|---|
| status | `unverifiable` |
| ohos_actual | `鸿蒙 so 未实现：未导出 <具体 NAPI 能力>` |
| note | 处置建议（自实现 / 系统能力替代如 AVPlayer / 裁剪） |

闭合校验：`Hypium 用例数 + unverifiable 登记数 = api-map 条目数`。

每个 `it` 用例对应 api-map 一个 API 的功能验证：
- 断言「输出含预期标记」→ 功能可用（`consistent`）
- 断言「不含某 Android 特定值」→ 版本/行为差异（`inconsistent`，如 `ffmpeg version 8` ≠ Android `6.0.1`）
- 文件级用例（转码产物存在、元数据字段）→ rawfile 拷贝到 `filesDir` 后断言

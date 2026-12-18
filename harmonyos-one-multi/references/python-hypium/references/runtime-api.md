# Shared Python Hypium Runtime API

This page documents the public wrapper shipped with this Skill. It is **our helper library**, not an API provided by Huawei Hypium and not a test runner. It wraps a caller-owned Hypium driver and adds verified operations that multiple workflows can reuse.

## 从 SN 开始的最短调用

将本 Skill 的 scripts 目录加入 sys.path 后直接调用：

```python
from hypium_runtime import connect_driver, HypiumOperations, capture_pair
from hypium import BY

driver = connect_driver("实际设备SN")
ops = HypiumOperations(driver, "本次输出目录", device_sn="实际设备SN",
                       app_package="实际包名", app_ability="EntryAbility",
                       device_registry_path="上层流程提供的注册表（真机：run 目录 device-registry.json；模拟器：探测落盘的 SN 注入运行时副本，见下段）")
ops.click(BY.text("分类"))
capture_pair(driver, "本次输出目录/page.jpeg", "本次输出目录/page.json")
```

`connect_driver(device_sn)` 返回原生 UiDriver，按明确 SN 连接，不选择型号或断点、不启动应用。连接失败直接抛错；调用方持有 driver，并按 Hypium 生命周期管理它。单个设备顺序复用同一个 driver，无需每次点击或采证重新连接。已有 driver 则跳过连接。定位、滑动与采证使用下文公开接口，不能从示例推断目标控件唯一性。

`device_registry_path` 是形态能力的标定源：一多采证（涉及折叠形态、`set_fold_state('full')`、`try_rotate` 或 full 识别）时**必须**传入，且传哪份取决于设备：**模拟器必须传探测落盘的运行时注册表副本**（`device_capabilities` 探测 `--output` 同名 `*-registry.json`——模拟器控制配置按 SN 注入 `per_device`；run 目录原始表无模拟器键，传原始表报 `FOLD_FULL_UNSUPPORTED`，且易被误读为设备不支持）；真机传 run 目录 `device-registry.json` 或仓库注册表均可（`per_device` 按产品名键控）；standalone 模拟器（无上层流程）需先以 `device_capabilities` 探测生成副本或手工按 SN 注入。未传时执行器仅有基础开合命令与 v2.3.6 内置三折关键词安全网（打印 `TRIFOLD_FALLBACK` 提示），旋转标定与 extra_forms 语义不可用。

## Choose the right entry point

1. 已有 driver 时直接复用；未提供 driver 时使用下方 connect_driver(device_sn)，不要探索底层设备发现或重建连接框架。
2. For a standalone case without a workflow adapter, use `assets/case_template.py` and this API.
3. Use native Hypium `driver` methods for framework operations not wrapped here. Check the app's installed Hypium version and existing tests for exact signatures.

The caller selects and connects the device, passes the driver, owns its cleanup, prepares login/first-launch state, and chooses the start anchor. This library does not build or install the app, select a device, log in, read business case JSON, run UX judgment, or aggregate suite results.

## Quick example

The workflow must put the selected task-local Skill's `scripts` directory on `sys.path` before importing. Never silently load a global installation.

```python
from pathlib import Path
from hypium import BY
from hypium_runtime import HypiumOperations, capture_pair, iter_tree_nodes

# driver is connected and owned by the caller.
ops = HypiumOperations(
    driver,
    case_dir,
    device_sn=device_sn,
    app_package=bundle_name,
    app_ability=ability_name,
    device_registry_path=registry_path,  # 真机：run 目录 device-registry.json；模拟器：探测落盘的 SN 注入运行时副本；形态操作必传
)

# Restart preserves app data. The workflow decides whether reinstall/login is needed.
if not ops.restart_to_anchor(anchor_key="home_anchor"):
    raise RuntimeError("Start anchor was not confirmed")

ops.require_visible({"key": "search_entry"})
ops.click_in_scope({"key": "toolbar"}, {"key": "search_entry"})
ops.require_visible({"key": "search_input"})
ops.input_text(BY.key("search_input"), "example")
ops.require_visible({"text": "Expected result"})

capture_pair(
    driver,
    Path(case_dir) / "01-result.jpeg",
    Path(case_dir) / "01-result.json",
)
```

Use `BY.key(...)` / `BY.text(...)` selectors with driver-facing operations. Use the wrapper's `{"key": ...}` or `{"text": ...}` locator dictionaries only with tree-validation helpers. A locator must contain exactly one of `key` or `text`.

## Public API

### Driver actions

| Method | What it does | Return / failure behavior |
| --- | --- | --- |
| `click(selector)` | Calls `driver.click(selector)`. | Returns `None`; driver errors propagate. |
| `find_component(selector)` | Calls `driver.find_component(selector)`. | Returns the driver's component (often `None` when absent); framework behavior is preserved. |
| `click_if_exist(selector, wait_sec=2, retries=3)` | Waits, looks up and clicks if found, with bounded retries. | `True` if clicked, otherwise `False`; lookup/click exceptions are converted to `False`. |
| `input_text(selector, text)` | Enters text using the driver. | Returns `None`; errors propagate. |
| `press_back()` / `go_home()` | Sends the corresponding device action. | Returns `None`; caller must check the resulting app state. |
| `wait(sec)` | Waits via Hypium. | Integer-second behavior; avoid using long fixed waits as readiness checks. |
| `set_screen_always_on()` | 环境准备时关闭自动熄屏并读回确认（不支持永久常亮的设备回退 24 小时长超时），必要时唤醒。 | 返回结构化回执；锁屏、权限不足、配置未生效或状态未知时抛错。必须显式传入 `device_sn`。 |
| `ensure_screen_awake()` | 亮屏时只检查；灭屏时唤醒一次并有限轮询。 | 返回屏幕状态与 `woke`；只唤醒不解锁——遇锁直接抛 `SCREEN_LOCKED`（无凭据滑动锁改用 `wake_and_unlock()`，凭据锁由调用方提示用户物理解锁）。无条件固定等待已移除。 |
| `wake_and_unlock()` | 熄屏自动唤醒；无凭据的滑动锁注入一次快速上滑（uitest，速度 3000，默认 600 划不开）并逐次复核。 | 返回含 `unlocked/attempts/gesture` 的回执；凭据锁或状态未知时抛 `SCREEN_LOCKED`，由调用方提示用户。必须显式传入 `device_sn`。 |
| `wake_device()` | 旧调用入口，转到 `ensure_screen_awake()`。 | 现在明确抛出错误，不再吞错；不建议每例重复调用。 |
| `start_app()` | Starts the configured `app_package` and `app_ability`. | Returns `True`; missing app identity raises `ValueError`. |

### Layout-tree checks and capture

| Method | Contract |
| --- | --- |
| `dump_tree()` | Returns the current layout tree as a dict. Writes a temporary `_nav_tree.json` for the query. |
| `require_visible(locator, scope=None)` | Requires exactly one visible, nonzero-area node intersecting the viewport; returns that node or raises `RuntimeError`. It cannot prove that a node is not occluded or hit-testable. |
| `require_condition(name, check, scope=None)` | Runs caller predicate against the current tree (or a unique visible scope). Predicate must return exactly `True`; otherwise raises `RuntimeError`. |
| `click_in_scope(scope, locator)` | Requires a unique visible match inside `scope` and globally, then clicks by key/text. Raises on ambiguity or absence. |
| `capture_pair(driver, screenshot, layout_tree)` | Saves a screenshot and JSON layout tree. Rejects existing paths, validates nonempty screenshot and JSON object, removes partial files on failure; returns both paths. The two captures are sequential, not an atomic device snapshot. |

Example predicate:

```python
def has_enabled_save_button(root):
    return any(
        node.get("attributes", {}).get("key") == "save"
        and node.get("attributes", {}).get("enabled") in (True, "true")
        for node, _parent in iter_tree_nodes(root)
    )

ops.require_condition("save button enabled", has_enabled_save_button)
```

`iter_tree_nodes(root)`, `parse_bounds(value)`, `attr_true(value)` and `require_visible_node(root, locator, scope=None)` are public pure helpers; they do not contact a device.

### Case restart and start anchor

```python
ok = ops.restart_to_anchor(
    anchor_key="home_anchor",  # or anchor_text="Home", exactly one
    anchor_timeout=25,
)
if not ok:
    raise RuntimeError("Cannot confirm case start state")
```

This force-stops and starts the explicitly configured app, then requires one visible anchor. It retries at most once and never uses BACK. App data is preserved: it does **not** create a first-launch state by uninstalling/reinstalling. A successful call writes `start-anchor.json` plus diagnostic screenshot/tree under `diagnostics/`. The caller must select an anchor matching the scenario's declared start state, such as onboarding, login or home.

`reset_to_home(...)` is a legacy alias; despite its name, it accepts any declared start anchor. `start_app()` only starts the app and does not verify an anchor.

### Scrolling

| Method | What it guarantees |
| --- | --- |
| `find_scroll_bounds()` / `find_horizontal_scroll_bounds()` | Heuristic bounds for a likely primary scroll container; may return `None`. |
| `swipe(direction, bounds=None)` | Issues one vertical swipe (`up` or `down`). `True` means the gesture was issued, not that content moved. |
| `swipe_horizontal(direction, bounds=None)` | Issues one horizontal swipe (`left` or `right`); not proof of movement. |
| `swipe_verified(direction, max_tries=3, settle_sec=1.5, pin=None, page_guard=None, anchor=None)` | Retries bounded gestures and checks anchor displacement/offscreen or content signature. Returns whether movement was verified. It does not measure exact scroll distance. |
| `scroll_to_edge(direction, max_rounds=15, stable_n=2, settle_sec=2, on_screen=None, page_guard=None)` | Repeats bounded swipes until content is unchanged for `stable_n` rounds or reaches `max_rounds`; returns rounds attempted. This is a stopping heuristic, not proof the app has no more content. |

`page_guard` is a caller-supplied Hypium selector used to detect navigation drift. If guard recovery is not desired, omit it. Dynamic content can affect signature-based movement checks. Avoid unbounded scrolling loops.

### Device form and rotation

| Method | Contract |
| --- | --- |
| `device_state()` | 返回实测键 `device_sn` / `display_width` / `display_height` / `orientation` / `rotation` / `fold_state` / `density` / `dms` / `screens`（`density` 为实测 dpi（如 460；px = vp × density/160——勿抄探测注册表 `signature.density`，那是缩放系数如 2.875）；`dms` / `screens` 为原始观测）。原有字段保持兼容。 |
| `fold_state()` | Returns `(state, screens)`; unavailable data remains unknown. |
| `set_fold_state(target, timeout=12)` | Sends a configured posture command and checks the observed result; returns bool. `full` needs calibration. |
| `try_rotate(rotation)` | Bounded attempt for `ROTATION_0`, `90`, `180` or `270`; returns whether the observed orientation matches. Failure details are recorded on the instance. |

`query_device_form(device_sn, registry_path=None)` 不连接 Hypium driver、不改变设备，返回 `fold_state`、`screens`、`dms`。`dms` 中保留 `physical_fold`、`display_fold`、`fold_lock`、`orientation`、`bounds`、`current_crease_rects` 和 `live_crease_rects`。折痕数组为系统返回的 `(x, y, width, height)`，不做坐标变换；缺失信息为 `None`，不能据此断言不支持折叠。`registry_path` 传哪份取决于设备（**模拟器必须传探测落盘的 SN 注入运行时副本**，即探测 `--output` 同名 `*-registry.json`——run 目录原始表无模拟器键；真机传 run 目录 `device-registry.json` 或仓库注册表均可）：提供三折词表、full_form 标定与旋转表；未传时走 v2.3.6 内置三折关键词安全网（三折 full 识别与切换仍可用，打印 `TRIFOLD_FALLBACK` 提示，extra_forms 等扩展语义不可用）。

系统明确报告 `FOLD_STATE_EXPAND_WITH_SECOND_EXPAND` 时返回 `full`，无需本地校准；RenderService 查询失败也不丢弃有效 DMS 状态。读取能力不代表控制命令已标定；`set_fold_state('full')` 的主动切换仍需配置并实测验收。各字段由顺序查询获取，并非原子快照。

Form operations require caller-supplied `device_registry_path` calibration——一多采证脚本构造 `HypiumOperations` 时**必须**传入注册表，且传哪份取决于设备（**模拟器必须传探测落盘的 SN 注入运行时副本** `*-registry.json`——run 目录原始表无模拟器键，传原始表报 `FOLD_FULL_UNSUPPORTED` 且易被误读为设备不支持；真机传 run 目录 `device-registry.json` 或仓库注册表均可）；未传时仅有基础开合命令与 v2.3.6 内置三折关键词安全网。A successful command alone is not confirmation, and hardware support varies. The common runtime does not import OneMulti device policy; a workflow may restrict allowed device classes through a subclass.

## Exceptions and safe use

- Do not assert the return value of `click`, `input_text`, `press_back` or `go_home`; they return `None`. Verify the visible result after the action.
- Do not catch `require_visible` / `require_condition` errors and continue as if navigation succeeded.
- Coordinates, occlusion checks, login policy, evidence naming/registration and UX verdicts are outside this wrapper's contract.
- A driver and `HypiumOperations` instance are used serially for one device/case. The caller remains responsible for closing the driver in its normal cleanup path.

## Source files

Public entry point: `scripts/hypium_runtime.py`. Shared implementation: `scripts/hypium_advanced.py`. Install the complete Skill directory so both files are available. Prefer this contract over reading implementation; inspect implementation only when a required behavior is not documented or a library defect needs diagnosis.

## 屏幕常亮、唤醒与解锁

环境准备对每台授权设备调用一次 `ops.set_screen_always_on()`，将返回回执写入调用方已有的环境准备记录。命令执行成功和截图非黑不能代替配置验证。底层优先使用 `power-shell timeout -o -1`；设备不支持时回退到 24 小时超时。已有至少 24 小时的设置直接复用，不缩短。读回 PowerManagerService 的 `ScreenOffTime`（优先 `OverrideTimeout`）验证。回执 `mode=always-on`、`always_on=true` 表示永久常亮；`mode=extended-timeout`、`always_on=false`、`keep_awake=true` 表示已验证的长超时，具体时长见 `screen_off_timeout_ms`，超过该时长的任务需重新准备。实测注记（2026-11-02，2SR0224906000877 与 021137259H057191 两台）：`-o -1` 均被拒绝（报错 "Override screen off time to -1 failed"），持久设置上限 600000ms（10 分钟），常态回执为 `mode=extended-timeout`；24 小时 override 可设置、可读回，静置 11.5 分钟（跨过 10 分钟持久超时）仍 AWAKE，配置层与行为层均生效。注意 OverrideTimeout 残留会改写熄屏行为（实测 10s 残留曾致 10.5s 灭屏），`timeout -r` 可恢复。此操作只控制自动熄屏，不保证用户主动锁屏、折叠或系统策略不会熄屏——这些场景由下方 `wake_and_unlock()` 兜底；设备重启后需重新准备。

执行组入口或确认灭屏异常时对设备调用一次 `ops.wake_and_unlock()`（CLI：`--action wake-and-unlock`），保存回执：熄屏自动唤醒（有界轮询语义与 `ensure_screen_awake()` 相同）；无密码的滑动锁由注入快速上滑手势自动解锁——`uitest uiInput`，速度 3000（默认 600 划不开），坐标按当前活动屏尺寸比例计算，尺寸取 DMS 事件日志最新一条以兼容折叠/旋转形态；每次手势后以 ScreenlockService 逐次复核，划开即停，最多两条手势、有界退出。设备设有锁屏密码等凭据时自动上滑无效，明确抛 `SCREEN_LOCKED`，由调用方提示用户物理解锁；脚本不输入任何密码、不碰生物识别，也不在库内保留凭据。凭据锁设备的长流程应在开工前一次性告知用户预计解锁时机，不逐次打断。

`power-shell setmode 602` 是性能模式，与屏幕无关，不得使用。`ensure_screen_awake()` 保持只唤醒不解锁的语义，适合仅需确认屏幕状态的场景。两者都依赖公开系统 dump 字段（锁状态解析兼容冒号与空白分隔两种格式），固件不支持时明确失败，不声称已验证；不在每次点击/截图前反复调用。自行上滑解锁仅由 `wake_and_unlock` 统一实现，调用方不自写每例手势。

不创建第二个 driver 也可运行（只操作 `--sn`）：

```sh
python <python-hypium>/scripts/screen_control.py --sn <SN> --action set-always-on
python <python-hypium>/scripts/screen_control.py --sn <SN> --action wake-and-unlock
python <python-hypium>/scripts/screen_control.py --sn <SN> --action ensure-awake
```

stdout 只含 JSON 回执，失败退出码 2。设置了常亮 override 的流程，测试结束时由调用方决定是否执行 `hdc -t <SN> shell power-shell timeout -r`，该命令恢复系统配置，非精确恢复先前其他程序的临时覆盖。常亮与解锁不改变锁屏安全设置、登录状态或业务页面。

`ops.stop_app()`：停止构造时指定的设备、应用，不卸载、不清数据；失败抛异常。与 `start_app()` 组合可实现由调用方控制的重启。

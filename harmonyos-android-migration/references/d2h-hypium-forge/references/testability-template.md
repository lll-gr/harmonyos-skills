# 可测试性需求（Design for Testability）— 模板与累积清单

> 调测中发现的「让 hypium 测试变慢/不准」的工程特征，反哺为对应用开发的需求。
> 每条格式：现象（实测） → 根因 → 可测试性需求（对开发的要求） → 收益。

## 累积清单（按工程验证时追加）

### DFT-001 控件必须预置稳定 ID
- 现象：无 .id() 控件用 BY.text 定位，文案随数据变化 → 脚本重试多轮、不稳定（实测：首个转化工程首轮全部超时）。
- 根因：ArkTS 开发普遍省略 .id()，uitest 只能按 text/type 匹配。
- 需求：**所有可交互控件（Button/Toggle/TextInput/入口 Image）必须写 .id()**，命名 `<语义>_<页面>`（如 btn_settings_index）。
- 收益：脚本零重试定位；用例与实现解耦（文案改了脚本不断）。

### DFT-002 条件渲染控件需可达路径
- 现象：`if(testMode)` 内控件默认态不存在，存在性断言误报失败（实测 START TEST 按钮）。
- 需求：条件功能的入口开关应在**入口页可达**（≤2 步操作），或提供 deeplink/want 参数直达。
- 收益：状态覆盖用例可自动执行，不依赖复杂前置链。

### DFT-003 运行时权限在模拟器的可预授性
- 现象：首启权限弹窗阻塞 BFS/用例执行（实测 RaiseToAnswer 电话权限）。
- 需求：应用不应在首帧同步弹多个权限弹窗；权限申请延后到功能触发点。
- 收益：precondition 批量预授后用例零弹窗干扰。

### DFT-004 登录需提供测试通道
- 现象：真实登录页在模拟器无法自动完成 → 登录后功能全部 BLOCKED。
- 需求：提供 mock 登录开关（want 参数/环境开关）或测试账号常量。
- 收益：登录态用例可全自动执行。

### DFT-005 首启弹窗需可编程处置
- 现象：隐私协议/引导页弹窗文案各异，逐个适配成本高。
- 需求：首启弹窗按钮文案使用标准词（同意并继续/跳过/我知道了）；提供"不再提醒"。
- 收益：统一 dismiss 片段即可覆盖。

（新工程验证时按编号追加，注明来源工程与实测数据）

### DFT-006 HAP 更新必须卸载重装（模拟器缓存怪癖）
- 现象：`install -r` 同版本号替换后，注入的 .id 运行时全部丢失（abc 缓存不失效，实测 News 工程）。
- 需求/skill 规则：**注入 ID 重打包后一律 `hdc uninstall <bundle> && hdc install <hap>`**。

### DFT-007 部分 HAR 模块 .id 运行时丢弃（待官方解释）
- 现象：同一 HAP 内 commons/features-home 的 .id 生效，features-mine 的全部不生效（abc 字节串在、属性指令无效，跨 4 种注入位置复现）。
- 需求：**smart_check/smart_click 必须带 orig_target 文本兜底**（key 失败转文本/类型断言）。
- 来源：News 工程（2026-09-23 实测）。

### DFT-008 同控件多次注入会叠 id（仅首个生效）
- 现象：多条用例引用同一控件时注入器产生 `.id(a).id(b)`，运行时仅第一个可查。
- 需求/skill 规则：**用例引用统一到首注入 ID（`_1` 后缀规约）**；注入器应检测已有 tc_ id 并复用。

### DFT-009 Tab 切换的可靠路径
- 现象：BY.text 精确/模糊点击 Tab 均可能点到正文同名文本；比例坐标受 Tab 数量与手势条影响。
- 需求/skill 规则：**click_tab 用 find_all_components 取「最靠下的同名文本」的 bounds 中心 touch**（News/SchoolLife/CoolMall 2/3/4-Tab 全验证通过）。

### DFT-010 资源化文案使静态覆盖度失准
- 现象：CoolMall（70k 行）源码文案全部 `$r()` 资源化，scan 的交互点与运行时文本不匹配 → 静态覆盖度 0%。
- 需求/skill 规则：大型工程覆盖度评估降级为**运行时可达性口径**（用例通过率 + dump 文本对照）；源码覆盖度仅对硬编码文案工程有效。

### DFT-011 用例间需间歇（teardown 冷启动时序）
- 现象：批量连跑时下一条 setup 的 start_app 未完成即断言（TC01 偶发失败）。
- skill 规则：批量执行循环 **sleep 3s** + launch 等待 2.5s 起步。

### DFT-012 输入法首用向导是隐藏前置（CoolMall 实测）
- 现象：input_text 前拉起「小艺输入法」声明弹窗 + 键盘布局向导（多步），挡住输入与提交按钮；向导期间点登录无效。
- skill 规则：precondition 增加 IME 预置步骤——检测并依次点掉「同意/下一步/完成」；输入后 **press_back 收键盘再点提交按钮**（否则按钮被键盘遮挡）。

### DFT-013 输入框定位用 BY.hint 不用 BY.text
- 现象：`BY.text('请输入手机号')` 匹配到的是 hint 展示文本节点而非 TextInput 本体，input_text 无效且无报错。
- skill 规则：**带占位符的输入框一律 `BY.hint('<placeholder>')` 定位**（hypium 专属匹配器）。

### DFT-014 设备访问 PC mock 需 rport（fport 是反向）
- 现象：`hdc fport` 是 PC→设备方向；设备 App 访问 127.0.0.1:8787 的 PC mock 必须用 `hdc rport tcp:8787 tcp:8787`（CoolMall BASE_URL 已预指 mock）。
- 附：mock 重启后 App 需 aa force-stop 冷启动才重新拉数据（失败态有缓存）。

# Hypium 高频踩坑清单（7 项目实证 + 官方文档修正）

来源：agc-template-market 7 个项目（DailySchedule/CarBeautyCare/Recipes/HomeDecoration/WebShortDrama/Recycling/DigitalNewspaper）白盒开发全记录。完整数据见 TestDemo 仓库 `reports/HYPIUM-DEV-COST-ANALYSIS.md`。

## 框架/API 层

### 1. `swipe` distance 是百分比（4/7 项目首踩）
`driver.swipe(direction, distance)` 的 distance 是**滑动区域总长的 1%-100%**，非像素。按像素写 250 会越界报 invalid/负坐标。direction 用常量 `UiParam.LEFT/RIGHT/UP/DOWN`。精确滑动用 `slide(start, end)`；长滑抽屉类（swipeAction 露出按钮）要 ~40% 屏宽。

### 2. `BY.text` 默认全匹配（5/7 项目）
模板文案（`${used}看过`）、mock 长标题（"非常好吃上头的的可乐鸡翅~~"）全匹配必失败。**修正**：`MatchPattern.CONTAINS`（官方支持，无需自写子串遍历——早期项目自写了 find_text_contains，其实框架原生支持）。还支持 STARTS_WITH/ENDS_WITH/REGEXP/REGEXP_ICASE。

### 3. `press_back()` 语义不唯一（RCY 6 次失败中 3 次）
收软键盘与 pop 页面不区分：编辑页上收键盘会把整页 pop 掉。**绕法**：点击页面标题空白处失焦收键盘。框架暂无 dismiss_keyboard()。

### 4. 系统子窗口对组件树不可见（6/7 项目）
Toast（promptAction）、系统权限弹窗、输入法窗口、MapKit 级联面板均拿不到。**对策**：Toast 断言改界面持久变化；权限弹窗用 `hdc shell atm` 预授权或 setup 处理一次；输入法遮挡按钮→先收键盘再点。**A 线（LLM 截图）反而能读 Toast**——融合分工点。

### 5. 视口外控件（2/7 项目）
不需要手工滑动！`touch(BY.text("xx"), scroll_target=BY.type("Scroll"))` 与 `check_component_exist(..., scroll_target=...)` 原生支持滚动查找。仅当控件被布局裁剪出屏（如 CBC_008 `height('100%')` 缺陷）才完全不可达→登记应用缺陷+降级断言。

### 6. DatePicker/滚轮无列级 API（2/7）
几何坐标模拟：取 DatePicker bounds 右侧 15% 处为日列中心，小距离 swipe 后**读取高亮值校验，过冲则反向回滑一格**（闭环纠偏）。

### 7. Rect/bounds 便捷方法缺失（3/7）
无 get_left 等；用 get_center()/get_size() 或直接 r.left/r.right 字段。`.id()` 不一定暴露（应用没写 test id 时）；Span 拼接文本拿不到完整串→用父 Text CONTAINS。

### 8. `input_text` 行为细节
默认**先清空再输入**；中文走剪贴板一次粘贴；英文 <200 字符逐键。粘贴板输入后软键盘可能不弹出——某些校验依赖输入事件的表单要留意。

## 应用/数据层

### 9. PersistenceV2 登录态跨用例残留（RCY 6 次失败的另一半）
"not in logout state" 类失败的根因。**标准解**：setup 里 `driver.clear_app_data(PACKAGE)`（官方 API）或 `hdc shell bm clean -n <pkg> -d`，然后重新 mock_login。

### 10. 纯内存数据不可跨用例继承
VM 里普通数组（如地址列表）每次启动为空——同用例 setup 内造数，勿依赖其他用例。

### 11. 华为账号 Kit 模拟器必失败
模板 app 普遍有模拟登录降级：一键登录失败 → 弹"是否先模拟登录成功？/温馨提示" → 点确认 → isLogin=true。common 库封装 `mock_login()`，注意有的要先勾协议 Checkbox（软键盘可能遮挡它——先收键盘）。

### 12. press_back 的另一面：Web 页面 go_back 被 Web 历史消费
详情页是 Web 组件时，press_back 先退 Web 历史；EMBEDDED sheet 返回首页后不自动关闭会遮挡底栏——回首页后显式关 sheet。

### 13. 异步导航延迟（WSD-014 flaky）
登录成功后 app 数秒后自动跳首页，会把校验通过的页面"带走"。**标准解**：每步操作前 `ensure_page()` 自愈式重进。

### 14. 同名控件歧义
订单状态 Tab 与卡片状态文案同名→按 y 最小取顶部；弹窗"取消"与顶栏"取消"→按 y 区分或用 within/inWindow 缩范围。

### 15. mock 数据语义陷阱
搜索可能是 `name 子串 || labels 精确`（热词"华为手机"零命中，"手机"命中 labels）；列表最新在前；首条地址自动设默认。**读 mock/VM 源码是唯一可靠途径**。

## 执行器层（harmonyrun）

### 16. 全量模式 xdevice bug
`harmonyrun hypium run .`（不带 --case）报 "Test source 'testcases' does not exist"——即使 cwd 正确。只能 `--case XXX_001` 逐条，每条 ~40s 框架开销（安装/报告），15 条多花 ~7min。

### 17. 必须先 cd 到 hypium 项目目录
相对路径解析依赖 cwd；后台命令的 cd 不影响后续 shell——写 run.sh 固定 cwd。

### 18. 报告位置
xdevice 报告在 `<项目>/reports/<时间戳>/`，summary_report.html / report_data.json（逐条耗时在 report_data.json）。控制台管道 tail 会截日志，排障去报告目录取全量日志。

## SchoolLife 对照实验新增（2026-09-16，N1~N10）

### 19. isAfter/isBefore 是"整体在上方/下方"，非同行左右
表单同行布局（label 左、输入框右）用 isAfter 定位会命中下一行的框。同行控件用 y 区间过滤或 within(容器)；xpath `//TextInput[n]` 序号 >1 不可用。

### 20. 组件树包含被 sheet/弹窗遮挡的背景控件
sheet 打开时背景页控件仍可被 find 命中，点击打在遮挡层上。弹窗内操作前先断言弹窗标题存在，或校验目标 bounds 是否被遮挡。

### 21. AlertDialog 文本命中返回整窗容器
点容器中心未必命中按钮。用 find_all 取容器内 Button 子控件再点。

### 22. 坐标是 px 不是 vp（vp×3.5）
源码 vp 尺寸直接当坐标用会全偏。common 库封装 vp→px 换算；无文字图标按钮先几何过滤再算中心。

### 23. BY.text 的 MatchPattern 必须位置传参
`BY.text(match_pattern=MatchPattern.CONTAINS)` 关键字传参被拒，必须 `BY.text(s, MatchPattern.CONTAINS)`。

### 24. input_text 偶发不生效
封装"输入后 getText 回读校验 + 重试"。

### 25. 用例间业务数据冲突
带唯一性/重叠校验的功能（如课程时段），每条用例分配互斥数据；全套重跑前卸载重装或 clear_app_data。

### 26. 功能被登录态门控但用例集未体现
control-facts 阶段必须查每个功能入口的 isLogin 分支（SchoolLife 签到需"模拟关联"后才能用）。

### 27. 模拟器锁屏/崩溃无预案会报废整轮
每次 setup 先亮屏（press_key POWER / 检查 display 状态），崩溃后重试；atm perm 预授权在部分镜像不存在，勿依赖。

### 28b. 权限弹窗保护规则（用户指令 2026-09-16）
执行中出现任何权限确认弹窗（位置/相机/麦克风/相册/通知，"允许/仅本次允许/禁止"），**一律点击同意/允许继续**——除非该用例明确设计为"无权限状态下的测试"（如验证拒绝后的降级 UI/引导页）。落法：common 库 launch/setup 加弹窗处理循环（检测弹窗文案→点允许→重检到无弹窗）。注意系统权限弹窗是系统子窗口、组件树可能不可见（见 #4），不可见时用坐标点击或 `hdc shell atm` 预授权兜底。

### 28. key 定位现状：模板 app 几乎无 .id()
实测 8 项目 .id() 密度 0~9 处（集中在个别安全组件）。遇到有 id 的模块优先 BY.key（SchoolLife 签到 4 条一次通过即证据）；脚本生成时输出"可测性改造建议"（给关键控件打语义化 .id()）作为交付物之一。

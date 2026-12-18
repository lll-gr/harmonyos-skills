# Hypium 官方 API 速查（提炼自 developer.huawei.com 应用UI测试（基于Python）文档）

> 源文档：https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/hypium-python-guidelines（2026-06-05 版）
> 本文只保留生成脚本高频用到的部分；完整语义以官方文档为准。

## 工程结构

```
project/
├── testcases/          # 用例 XXX.py + 同名 XXX.json
├── resource/           # 模板图片等资源（get_resource_path 优先搜此）
├── config/user_config.xml
└── main.py             # 入口
```

用例生命周期：`setup`（前置）/ `process`（步骤）/ `teardown`（清理）。Step/CheckPoint/MESSAGE 会进报告。测试套模式：TestSuite 类 + TC_ 前缀自动扫描用例。

## 控件定位（BY）

**优先级：属性 > 图片 > 比例坐标**（坐标点击前后各做一次属性断言）。

```python
from hypium import BY, UiDriver
from hypium.model import MatchPattern, UiParam, KeyCode

driver.find_component(BY.text("蓝牙"))                    # 第一个匹配
driver.find_all_components(BY.type("Button"))             # 全部匹配，取 [n]
driver.touch(BY.text("蓝牙"))                             # 查找并点击

# 模糊匹配（第二个参数）
BY.text("看过", MatchPattern.CONTAINS)      # 模板文案/长标题必用
BY.text("今天星期", MatchPattern.STARTS_WITH)
BY.text(".+", MatchPattern.REGEXP)

# 组合
BY.text("蓝牙").type("Button").key("bluetooth_switch")

# 相对位置（锚点不可再用相对定位）
BY.type("Button").isAfter(BY.text("显示通知图标"))   # 控件树前序遍历顺序
BY.type("Image").isBefore(BY.text("账号"))
BY.type("Image").within(BY.key("nav_container"))
BY.text("蓝牙").inWindow("com.huawei.hmos.settings")  # 限定窗口

# XPath（不能与其他属性混用，较慢，兜底用）
BY.xpath("//*[@text='可用 WLAN']/ancestor::List/ListItemGroup/ListItem[1]//Text/following::Image")
```

支持属性：text/key/type/hint（支持模糊）；checkable/longClickable/clickable/scrollable/enabled/focused/selected/checked（bool）。

## 图片与坐标

```python
driver.touch_image("/path/template.jpeg")   # 需 opencv-python；只匹配最佳一处
b = driver.find_image("template.jpeg")      # 返回 Rect
driver.touch((0.52, 0.98))                  # 比例坐标
```

## 窗口

```python
from hypium.model import WindowFilter
w = driver.find_window(WindowFilter().bundle_name("com.x").actived(True))
driver.check_window(WindowFilter().focused(True), bundle_name="com.x")
```

## 触控

```python
driver.touch(target, mode=UiParam.NORMAL|LONG|DOUBLE, scroll_target=BY.type("Scroll"), wait_time=0.1)
# scroll_target：在滚动容器内查找并点击——视口外控件首选，勿手工预滑动
driver.long_click(target, press_time=2, offset=(0.1, 0.1))   # offset 为控件内比例
driver.swipe(UiParam.UP, distance=40, area=BY.type("Scroll"), side=UiParam.RIGHT, start_point=(0.8,0.8), swipe_time=0.3)
# ⚠ distance=滑动区域总长百分比(1-100)，非像素
driver.slide((100,200), (300,400), slide_time=0.3)           # 精确滑动，起止可为 BY/控件/坐标
driver.drag(start, end, area=BY.type("Slider"), press_time=1, drag_time=1)
driver.pinch_in/out(BY.type("Image"), direction="horizontal")
driver.multi_finger_touch([(0.1,0.2),(0.3,0.4)])
# 自定义手势
from hypium.uidriver import Gesture
g = Gesture().start(pos, 2).move_to(p2).pause(1)
driver.inject_gesture(g)                  # 多指：inject_multi_finger_gesture([g1,g2])
```

## 输入与按键

```python
from hypium.model import InputTextMode
driver.input_text(BY.type("TextInput"), "hello")   # 默认先清空；中文剪贴板粘贴
driver.input_text(c, "x", mode=InputTextMode().paste(True).addition(True))
driver.clear_text(BY.type("TextInput"))
driver.press_key(KeyCode.POWER, mode=UiParam.LONG)
driver.press_combination_key(KeyCode.CTRL_LEFT, KeyCode.SHIFT_LEFT, KeyCode.F)
```

## 应用/设备管理

```python
driver.start_app(bundle, ability, wait_time=1)
driver.stop_app(bundle)
driver.install_app(path, "-r")
driver.uninstall_app(bundle)
driver.clear_app_data(bundle)          # 清应用数据（重置持久化状态首选）
driver.hdc("list targets")
driver.shell("ls -l")                  # 设备侧
host.shell("dir")                      # PC 侧
driver.push_file(local, device_path); driver.pull_file(device, local); driver.has_file(p)
```

## 断言

```python
host.check_equal(a, b, "a != b"); host.check_greater(a, b)

driver.check_component_exist(BY.type("Button"), expect_exist=True, wait_time=5,
                             scroll_target=BY.type("Scroll"))   # 负断言 expect_exist=False
driver.check_component(BY.key("xxx"), checked=True)             # 属性断言 kwargs: id/text/key/type/
                                                                 # enabled/focused/clickable/scrollable/checked/checkable
driver.check_image_exist("t.jpeg", similarity=0.95, timeout=3, mode="template"|"sift")
```

## 等与轮询

```python
comp = driver.wait_for_component(BY.text("xx"), 5)   # 秒；找不到返回 None
```

## 执行与报告

```bash
python -m hypium          # 交互控制台；run/list/help
# 常用：run -l Case1;Case2 -sn SN1 -rp report路径 -ta screenshot:true
# harmonyrun 执行器等价：cd 项目目录 && harmonyrun hypium run . -d SN --case XXX_001
```

报告：`reports/<时间戳>/`（details/ 步骤截图、result/*.xml、log/、summary_report.html、summary.ini、task_info.record）。xdevice 执行器下为 report_data.json（含逐条耗时）。

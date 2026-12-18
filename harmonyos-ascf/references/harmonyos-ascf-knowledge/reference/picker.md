# picker<a name="ZH-CN_TOPIC_0000002547362935"></a>

-   [属性](#属性)
    -   [普通选择器](#普通选择器)
    -   [多列选择器](#多列选择器)
    -   [时间选择器](#时间选择器)
    -   [日期选择器](#日期选择器)
    -   [省市区选择器](#省市区选择器)

-   [示例](#示例)

滚动选择器。选择器包括一个或多个不同值的可滚动列表。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table1871929608141613"></a>
<table><thead align="left"><tr id="row770523406141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row510915098141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">mode</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">selector</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1628605144141613"><a name="p1628605144141613"></a><a name="p1628605144141613"></a>选择器类型。</p>
<p id="p1813607975141613"><a name="p1813607975141613"></a><a name="p1813607975141613"></a>selector：普通选择器</p>
<p id="p1616995881141613"><a name="p1616995881141613"></a><a name="p1616995881141613"></a>multiSelector：多列选择器</p>
<p id="p1762912281141613"><a name="p1762912281141613"></a><a name="p1762912281141613"></a>time：时间选择器</p>
<p id="p339666479141613"><a name="p339666479141613"></a><a name="p339666479141613"></a>date：日期选择器</p>
<p id="p1276427899141613"><a name="p1276427899141613"></a><a name="p1276427899141613"></a>region：省市区选择器</p>
</td>
</tr>
<tr id="row2089863480141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">disabled</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否禁用。</td>
</tr>
<tr id="row1708191643141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindcancel</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">取消选择时触发。</td>
</tr>
</tbody>
</table>

除了上述通用的属性，对于不同的mode，picker会有不同的属性。

### 普通选择器<a name="普通选择器"></a>

当**mode = selector**时，表示普通选择器。

<a name="table403115744141613"></a>
<table><thead align="left"><tr id="row1817308285141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row129592554141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">range</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">array/object array</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">mode 为 selector 或 multiSelector 时，range 有效。</td>
</tr>
<tr id="row1260831468141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">range-key</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当 range 是一个 Object Array 时，通过 range-key 来指定 Object 中 key 的值作为选择器显示内容。</td>
</tr>
<tr id="row737851389141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">0</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">表示选择了 range 中的第几个（下标从 0 开始）。</td>
</tr>
<tr id="row2000897640141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">bindchange</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">value 改变时触发 change 事件，event.detail = {value}。</td>
</tr>
</tbody>
</table>

### 多列选择器<a name="多列选择器"></a>

当**mode = multiSelector**时，表示多列选择器。

<a name="table1217582429141613"></a>
<table><thead align="left"><tr id="row569037652141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row873083350141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">range</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">array/object array</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">mode 为 selector 或 multiSelector 时，range 有效。</td>
</tr>
<tr id="row1293946491141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">range-key</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当 range 是一个 Object Array 时，通过 range-key 来指定 Object 中 key 的值作为选择器显示内容。</td>
</tr>
<tr id="row60630554141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">array</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">表示选择了 range 中的第几个（下标从 0 开始）。</td>
</tr>
<tr id="row1278289513141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">bindchange</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">value 改变时触发 change 事件，event.detail = {value}。</td>
</tr>
<tr id="row697962343141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">bindcolumnchange</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">列改变时触发。</td>
</tr>
</tbody>
</table>

### 时间选择器<a name="时间选择器"></a>

当**mode = time**时，表示时间选择器。

<a name="table1181732834141613"></a>
<table><thead align="left"><tr id="row544894097141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1733917945141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">表示选中的时间，格式为"hh:mm"。</td>
</tr>
<tr id="row1108122214141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">start</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">表示有效时间范围的开始，字符串格式为"hh:mm"。</td>
</tr>
<tr id="row414483764141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">end</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">表示有效时间范围的结束，字符串格式为"hh:mm"。</td>
</tr>
<tr id="row1815096350141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">bindchange</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">value 改变时触发change事件。</td>
</tr>
</tbody>
</table>

### 日期选择器<a name="日期选择器"></a>

当**mode = date**时，表示日期选择器。

<a name="table987111008141613"></a>
<table><thead align="left"><tr id="row1336762821141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row381202410141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">当天</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">表示选中的日期，格式为"YYYY-MM-DD"。</td>
</tr>
<tr id="row898311379141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">start</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">表示有效日期范围的开始，字符串格式为"YYYY-MM-DD"。</td>
</tr>
<tr id="row95897334141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">end</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">表示有效日期范围的结束，字符串格式为"YYYY-MM-DD"。</td>
</tr>
<tr id="row1280341381141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">bindchange</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">value 改变时触发 change 事件，event.detail = {value}。</td>
</tr>
</tbody>
</table>

### 省市区选择器<a name="省市区选择器"></a>

当**mode = region**时，表示省市区选择器。

<a name="table803188749141613"></a>
<table><thead align="left"><tr id="row2128857576141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1765291941141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">array</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">表示选中的省市区，默认选中每一列的第一个值。</td>
</tr>
<tr id="row2048461108141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">bindchange</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">value 改变时触发 change 事件，event.detail = {value, code,}，其中字段 code 是统计用区划代码。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view class="page-body">
  <view class="page-section">
  <view class="contentTitle">普通选择器</view>
  <view class="contentBody">
    <view class="contentKey">当前选择</view>
    <view class="contentVal">
    <picker
      bindchange="bindPickerChange"
      value="{{index}}"
      range="{{array}}">
      <view>{{array[index]}}</view>
    </picker>
    </view>
  </view>
  <view class="contentTitle">时间选择器</view>
  <view class="contentBody">
    <view class="contentKey">当前选择</view>
    <view class="contentVal">
    <picker
      mode="time"
      value="{{time}}"
      start="09:01"
      end="21:01"
      bindchange="bindTimeChange">
      <view>{{time}}</view>
    </picker>
    </view>
  </view>
  <view class="page-body">
    <view class="page-section">
    <view class="page-section-spacing">
      <picker mode="multiSelector"
        value="{{multiIndex}}"
        range="{{multiArray}}"
        bindchange="bindPickerChange"
        bindcolumnchange="bindColumnChange">
      <view class="picker">多列选择器</view>
      </picker>
    </view>
    </view>
  </view>
  </view>
</view>
```

js文件：

```
Page({
  data: {
    array: ['皮卡丘', '小火龙', '杰尼龟', '火恐龙'],
    index: 0,
    time: '12:01',
    multiIndex: [0, 0],
    // 多列选择器：
    multiArray: [['音频', '视频'], ['酷狗', '音乐']], // 二维数组，长度是多少是几列
  },
  bindPickerChange(event) {
    // event.detail内容举例为：{"value":""}
    console.info('picker组件的选择发生改变，携带值为', event.detail);
  },
  bindTimeChange(event) {
    // event.detail.value内容举例为：**:**
    console.info('picker组件mode为time时，选择发生改变，携带值为：', event.detail.value);
    this.setData({
      time: event.detail.value
    });
  },
  bindColumnChange(event) {
    // event.detail内容举例为：{"value":[],"column":""}
    console.info('picker组件列改变时触发，携带值为：', event.detail);
  }
});
```


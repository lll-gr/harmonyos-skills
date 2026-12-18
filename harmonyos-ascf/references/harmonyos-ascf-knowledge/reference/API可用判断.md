# API可用判断<a name="ZH-CN_TOPIC_0000002515723120"></a>

-   [has.canIUse](#hascaniuse)

## has.canIUse<a name="hascaniuse"></a>

has.canIUse\(string schema\): Boolean

判断指定的API（包括调用方式、参数、返回值、返回值属性等）、组件（包括属性）在当前版本是否可用。

**起始版本：**  1.0.0

**参数**：

<a name="table942947265141613"></a>
<table><thead align="left"><tr id="row1941130395141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1146532438141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">schema</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1550746095141613"><a name="p1550746095141613"></a><a name="p1550746095141613"></a>调用方式如下，详细参数说明参见下方“格式说明”。</p>
<p id="p774195025141613"><a name="p774195025141613"></a><a name="p774195025141613"></a>- 对于API：${API}.${method}.${param}.${option}</p>
<p id="p558340741141613"><a name="p558340741141613"></a><a name="p558340741141613"></a>- 对于组件：${component}.${attribute}.${option}</p>
</td>
</tr>
</tbody>
</table>

**格式说明**：

<a name="table472325449141613"></a>
<table><thead align="left"><tr id="row1511818586141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">名称</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">描述</th>
</tr>
</thead>
<tbody><tr id="row73048847141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">${API}</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">API 名称。</td>
</tr>
<tr id="row1101066165141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">${method}</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">调用方式，有效值为return, success, object, callback。</td>
</tr>
<tr id="row1934857751141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">${param}</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">参数或者返回值。</td>
</tr>
<tr id="row508808676141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">${option}</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">参数的可选值或者返回值的属性。</td>
</tr>
<tr id="row1030702990141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">${component}</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">组件名称。</td>
</tr>
<tr id="row1212669596141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">${attribute}</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">组件属性。</td>
</tr>
<tr id="row456160487141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">${option}</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">组件属性的可选值。</td>
</tr>
</tbody>
</table>

**返回值**：

返回Boolean类型，表示是否可用。

**示例：**

```
// API 是否可用
has.canIUse('getFileInfo');
// API 属性是否可用
has.canIUse('closeSocket.object.code');
// API 属性是否可用
has.canIUse('getLocation.success.latitude');
// API 返回值属性是否可用
has.canIUse('getSystemInfo.success.screenWidth');
// 组件是否可用
has.canIUse('radio');
// 组件新增属性值是否可用
has.canIUse('button.size.default');
```


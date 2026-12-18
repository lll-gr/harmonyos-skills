# radio<a name="ZH-CN_TOPIC_0000002547442929"></a>

-   [属性](#属性)
-   [示例](#示例)

单选按钮。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table1718684184141613"></a>
<table><thead align="left"><tr id="row580961418141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1497996999141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">radio标识。当该radio选中时，radio-group的change事件会携带radio的 value。</td>
</tr>
<tr id="row1020338900141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">checked</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当前是否选中。</td>
</tr>
<tr id="row1235549840141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">disabled</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否禁用。</td>
</tr>
<tr id="row1696861051141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">color</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#0A59F7</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">radio的颜色，同css的color。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view>
  <view>默认样式</view>
  <label class="radio"> <radio value="r1" checked="{{true}}" />选中 </label>
  <label class="radio"> <radio value="r2" />未选中 </label>
</view>
```


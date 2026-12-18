# icon<a name="ZH-CN_TOPIC_0000002515723102"></a>

-   [约束与限制](#约束与限制)
-   [属性](#属性)
-   [示例](#示例)

图标组件。

**起始版本：**  1.0.0

## 约束与限制<a name="约束与限制"></a>

组件属性的长度单位默认为px，支持传入单位（rpx/px）。

## 属性<a name="属性"></a>

<a name="table280992585141612"></a>
<table><thead align="left"><tr id="row149868693141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1685948208141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">icon 类型，有效值：success，success_no_circle，success_circle，safe_success，safe_warn，info，info_circle，warn，waiting，waiting_circle，circle，cancel，download，search，clear。</td>
</tr>
<tr id="row1838384379141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">size</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">23</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">icon的大小，支持传入单位（rpx/px），默认单位：px。</td>
</tr>
<tr id="row2084476443141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">color</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">icon 颜色，同 CSS 色值。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

```
<icon class="icon-box-img" type="warn" color="#C9C9C9" size="{{100}}"/>
```


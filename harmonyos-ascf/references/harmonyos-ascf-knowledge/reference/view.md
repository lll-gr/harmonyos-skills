# view<a name="ZH-CN_TOPIC_0000002547442921"></a>

-   [属性](#属性)
-   [示例](#示例)

视图容器，相当于 web 的 div 元素。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table696816271141612"></a>
<table><thead align="left"><tr id="row293500415141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row212009202141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-class</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">none</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">指定按下去的样式类。当 hover-class="none" 时，没有点击态效果。</td>
</tr>
<tr id="row175359306141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-start-time</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">50</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">按住后多久出现点击态，单位毫秒。</td>
</tr>
<tr id="row93039437141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-stay-time</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">400</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">手指松开后点击态保留时间，单位毫秒。</td>
</tr>
<tr id="row1810416347141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-stop-propagation</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">指定是否阻止本节点的祖先节点出现点击态。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

```
<view class="container">
  <view style="color: #0000ff">
    <view>这是一个在 view 元素中的标题。</view>
    <view>这是一个在 view 元素中的文本。</view>
  </view>
</view>
```


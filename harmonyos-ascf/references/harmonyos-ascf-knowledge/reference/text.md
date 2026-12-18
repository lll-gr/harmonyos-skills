# text<a name="ZH-CN_TOPIC_0000002547362931"></a>

-   [约束与限制](#约束与限制)
-   [属性](#属性)
-   [示例](#示例)

文本。

**起始版本：**  1.0.0

## 约束与限制<a name="约束与限制"></a>

text 组件内只支持 text 嵌套，嵌套其他的组件无效。

## 属性<a name="属性"></a>

<a name="table1763564052141612"></a>
<table><thead align="left"><tr id="row1398116977141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row386587006141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">user-select</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否可选。</td>
</tr>
<tr id="row901385041141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">space</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">emsp</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1060344762141612"><a name="p1060344762141612"></a><a name="p1060344762141612"></a>以何种方式显示连续空格。有效值如下：</p>
<p id="p671616699141612"><a name="p671616699141612"></a><a name="p671616699141612"></a>- nbsp：根据字体设置的空格大小。</p>
<p id="p1196964018141612"><a name="p1196964018141612"></a><a name="p1196964018141612"></a>- ensp：中文字符空格一半大小。</p>
<p id="p1252587004141612"><a name="p1252587004141612"></a><a name="p1252587004141612"></a>- emsp：中文字符空格大小。</p>
<p id="p107123644141612"><a name="p107123644141612"></a><a name="p107123644141612"></a>设置非以上有效值时，组件直接显示开发者输入的空格。</p>
</td>
</tr>
<tr id="row1137416685141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">decode</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1546393331141612"><a name="p1546393331141612"></a><a name="p1546393331141612"></a>是否解码。例如&amp;lt;会显示为&lt;。</p>
<p id="p1539877462141612"><a name="p1539877462141612"></a><a name="p1539877462141612"></a>可以解析&amp;apos;，&amp;gt;，&amp;lt;，&amp;amp;，&amp;ensp;， &amp;emsp;， &amp;nbsp; 。</p>
</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

```
<view>
  <view class="text-box">
    <text user-select="{{true}}">这是一段文本，可以选中。</text>
  </view>
  <view class="text-box">
    <text space="ensp">这是ensp 空格</text>
  </view>
  <view class="text-box">
    <text space="emsp">这是emsp 空格</text>
  </view>
  <view class="text-box">
    <text space="nbsp">这是nbsp 空格</text>
  </view>
</view>
```


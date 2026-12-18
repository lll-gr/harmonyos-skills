# label<a name="ZH-CN_TOPIC_0000002547442927"></a>

-   [属性](#属性)
-   [示例](#示例)

用来改进表单组件的可用性。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table1751882979141613"></a>
<table><thead align="left"><tr id="row279479682141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row35062405141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">for</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p670052340141613"><a name="p670052340141613"></a><a name="p670052340141613"></a>绑定控件的id。</p>
<p id="p302519509141613"><a name="p302519509141613"></a><a name="p302519509141613"></a>- 使用for属性找到对应的id，或者将控件放在该标签下，当点击时，就会触发对应的控件。</p>
<p id="p1908727698141613"><a name="p1908727698141613"></a><a name="p1908727698141613"></a>- for优先级高于内部控件，内部有多个控件的时候默认触发第一个控件。</p>
<p id="p303842075141613"><a name="p303842075141613"></a><a name="p303842075141613"></a>- 目前可以绑定的控件有：<a href="button.md">button</a>、<a href="checkbox.md">checkbox</a>、<a href="radio.md">radio</a>、<a href="switch.md">switch</a>。</p>
<p id="p865909870141613"><a name="p865909870141613"></a><a name="p865909870141613"></a>传递非法值时依据实际效果而定。</p>
</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

```
<label for="radio1">
  <text>选择radio</text>
  <radio id="radio1"></radio>
</label>
```


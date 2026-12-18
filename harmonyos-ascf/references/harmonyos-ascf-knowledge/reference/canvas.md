# canvas<a name="ZH-CN_TOPIC_0000002547442937"></a>

-   [约束与限制](#约束与限制)
-   [属性](#属性)
-   [示例](#示例)

画布组件，用于自定义绘制图形。

**起始版本：**  1.0.0

**关联文档：** [has.createCanvasContext](画布-5.md#hascreatecanvascontext)

## 约束与限制<a name="约束与限制"></a>

1.  canvas 标签默认宽度300px、高度150px。
2.  同一页面中的 canvas-id 不可重复，如果使用一个已经出现过的 canvas-id，该 canvas 标签对应的画布将被隐藏并不再正常工作。
3.  Canvas 2D需要显式设置画布宽高，默认：300px\*150px，最大：1365px\*1365px。

## 属性<a name="属性"></a>

<a name="table1684264270141613"></a>
<table><thead align="left"><tr id="row1769682227141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row40418241141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">canvas类型，支持2d。</td>
</tr>
<tr id="row2047771361141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">canvas-id</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">canvas 组件的唯一标识符。</td>
</tr>
<tr id="row1217940357141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">disable-scroll</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">禁止屏幕滚动以及下拉刷新。</td>
</tr>
<tr id="row1337392239141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindtouchstart</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">手指触摸动作开始。</td>
</tr>
<tr id="row1280107250141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindtouchmove</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">手指触摸后移动。</td>
</tr>
<tr id="row1397718513141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindtouchend</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">手指触摸动作结束。</td>
</tr>
<tr id="row1008262531141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindtouchcancel</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">手指触摸动作被打断，如锁屏、切换应用、来电提醒。</td>
</tr>
<tr id="row1672791900141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindlongtap</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">手指长按350ms后触发长按事件，长按的时长超过500ms之后，移动不会触发屏幕的滚动。</td>
</tr>
<tr id="row2137066233141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">binderror</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当发生错误时触发error事件，detail.errMsg。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml:

```
<canvas
  canvas-id="canvas"
  disable-scroll="{{false}}"
  style="border: 3px solid blue">
</canvas>
<button bindtap="setFontSize">设置字体大小</button>
```

js:

```
Page({
  setFontSize() {
    var ctx = has.createCanvasContext('canvas');
    ctx.setFontSize(20);
    ctx.fillText('20', 20, 20);
    ctx.draw();
  }
})
```


# input<a name="ZH-CN_TOPIC_0000002515883032"></a>

-   [属性](#属性)
-   [示例](#示例)

输入框。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table1166979891141613"></a>
<table><thead align="left"><tr id="row475801800141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row380197942141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">输入框的初始内容。</td>
</tr>
<tr id="row2126709260141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">focus</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">获取焦点。</td>
</tr>
<tr id="row16960012141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">text</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p202413050141613"><a name="p202413050141613"></a><a name="p202413050141613"></a>input 的类型，有效值如下：</p>
<p id="p698296711141613"><a name="p698296711141613"></a><a name="p698296711141613"></a>text：文本输入键盘。</p>
<p id="p1925264642141613"><a name="p1925264642141613"></a><a name="p1925264642141613"></a>number：数字输入键盘。</p>
</td>
</tr>
<tr id="row775025131141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">confirm-type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">done</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p161863253141613"><a name="p161863253141613"></a><a name="p161863253141613"></a>设置键盘右下角按钮的文字，confirm-type的类型，有效值如下：（仅在type='text'）时生效。</p>
<p id="p1842905392141613"><a name="p1842905392141613"></a><a name="p1842905392141613"></a>send：右下角按钮为发送。</p>
<p id="p415684782141613"><a name="p415684782141613"></a><a name="p415684782141613"></a>search：右下角按钮为搜索样式。</p>
<p id="p1052840535141613"><a name="p1052840535141613"></a><a name="p1052840535141613"></a>next：右下角按钮为下一步。</p>
<p id="p446890893141613"><a name="p446890893141613"></a><a name="p446890893141613"></a>go：右下角按钮为开始样式。</p>
<p id="p1973589013141613"><a name="p1973589013141613"></a><a name="p1973589013141613"></a>done：右下角按钮为完成。</p>
</td>
</tr>
<tr id="row908085424141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">password</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否是密码类型。</td>
</tr>
<tr id="row1217456369141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">placeholder</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">输入框为空时占位符。</td>
</tr>
<tr id="row38032321141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">placeholder-style</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1464933786141613"><a name="p1464933786141613"></a><a name="p1464933786141613"></a>指定placeholder的样式。</p>
<p id="p1228759120141613"><a name="p1228759120141613"></a><a name="p1228759120141613"></a><strong id="b397457186141613"><a name="b397457186141613"></a><a name="b397457186141613"></a>起始版本：</strong> 1.0.9</p>
</td>
</tr>
<tr id="row135197762141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">disabled</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否禁用。</td>
</tr>
<tr id="row1850665333141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">maxlength</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">140</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">最大输入长度，设置为 -1 的时候不限制最大长度。</td>
</tr>
<tr id="row1315128319141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindinput</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">键盘输入时触发。</td>
</tr>
<tr id="row2092613893141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindfocus</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">输入框聚焦时触发。</td>
</tr>
<tr id="row1921002942141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindblur</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">输入框失去焦点时触发。</td>
</tr>
<tr id="row1243291408141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindconfirm</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">点击完成按钮时触发。</td>
</tr>
<tr id="row605121550141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">placeholder-class</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">input-placeholder</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p937089271141613"><a name="p937089271141613"></a><a name="p937089271141613"></a>指定placeholder的样式类。</p>
<p id="p1327280508141613"><a name="p1327280508141613"></a><a name="p1327280508141613"></a><strong id="b1323837591141613"><a name="b1323837591141613"></a><a name="b1323837591141613"></a>起始版本：</strong> 1.0.9</p>
</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件

```
<view class="page-section page-section-gap">
  <view class="ascf-cells__title">bindinput实时获取输入值：{{inputValue}}</view>
  <view class="ascf-cells ascf-cells_after-title">
    <view class="ascf-cell ascf-cell_input">
      <input class="ascf-input"  bindinput="bindInputEvent" placeholder="键盘输入时触发"/>
      <input class="ascf-input"  bindfocus="bindFocusEvent" placeholder="输入框聚焦时触发"/>
      <input class="ascf-input"  bindblur="bindBlurEvent" placeholder="输入框失去焦点时触发"/>
      <input class="ascf-input"  bindconfirm="bindConfirmEvent" placeholder="点击完成按钮时触发"/>
    </view>
  </view>
</view>
```

js文件：

```
Page({
  data: {
    inputValue: "",
  },
  bindInputEvent(event) {
    // event.detail内容举例为：{"value":""}
    console.info('input组件键盘输入时触发，携带值为：', event.detail);
    this.setData({
      inputValue: event.detail,
    });
  },
  bindFocusEvent(event) {
    // event.detail内容举例为：{"value":""}
    console.info('input组件输入框聚焦时触发，携带值为：', event.detail);
  },
  bindBlurEvent(event) {
    // event.detail内容举例为：{"value":""}
    console.info('input组件输入框失去焦点时触发，携带值为：', event.detail);
  },
  bindConfirmEvent(event) {
    // event.detail内容举例为：{"value":""}
    console.info('input组件点击完成按钮时触发，携带值为：', event.detail);
  }
});
```


# textarea<a name="ZH-CN_TOPIC_0000002547442931"></a>

-   [约束与限制](#约束与限制)
-   [属性](#属性)
-   [示例](#示例)

多行文本输入框组件。

**起始版本：**  1.0.0

## 约束与限制<a name="约束与限制"></a>

-   宽度未设置时，默认撑满最大宽度。

-   当输入的文本内容超过组件宽度时会自动换行显示。

-   高度未设置时，组件无默认高度，自动适应内容高度。

## 属性<a name="属性"></a>

<a name="table85396386141613"></a>
<table><thead align="left"><tr id="row865681100141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1811611498141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">输入框的初始内容。</td>
</tr>
<tr id="row1226186365141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">confirm-type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">return</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p911464170141613"><a name="p911464170141613"></a><a name="p911464170141613"></a>点击textarea拉起输入法后，输入法键盘右下角文字类型，有效值如下：</p>
<p id="p1621520963141613"><a name="p1621520963141613"></a><a name="p1621520963141613"></a>send：输入法键盘的右下角文字为“发送”。</p>
<p id="p571144660141613"><a name="p571144660141613"></a><a name="p571144660141613"></a>search：输入法键盘的右下角文字为“搜索”。</p>
<p id="p612655859141613"><a name="p612655859141613"></a><a name="p612655859141613"></a>next：输入法键盘的右下角文字为“下一步”。</p>
<p id="p1864004545141613"><a name="p1864004545141613"></a><a name="p1864004545141613"></a>go：输入法键盘的右下角文字为“开始”。</p>
<p id="p101902271141613"><a name="p101902271141613"></a><a name="p101902271141613"></a>done：输入法键盘的右下角文字为“完成”。</p>
<p id="p2142041737141613"><a name="p2142041737141613"></a><a name="p2142041737141613"></a>return：输入法键盘的右下角文字为“换行”。</p>
</td>
</tr>
<tr id="row1532300473141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">placeholder</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">输入框为空时占位符。</td>
</tr>
<tr id="row154491415141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">focus</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p845910410141613"><a name="p845910410141613"></a><a name="p845910410141613"></a>获取焦点。</p>
<p id="p1620499585141613"><a name="p1620499585141613"></a><a name="p1620499585141613"></a><strong id="b1541601025141613"><a name="b1541601025141613"></a><a name="b1541601025141613"></a>起始版本：</strong> 1.0.5</p>
</td>
</tr>
<tr id="row78865751141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">placeholder-style</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">指定 placeholder 的样式，目前仅支持color,font-size和font-weight。</td>
</tr>
<tr id="row396349263141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">disabled</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否禁用。</td>
</tr>
<tr id="row1505408138141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">maxlength</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">140</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">最大输入长度，设置为 -1 的时候不限制最大长度。</td>
</tr>
<tr id="row42643619141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">auto-height</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否自动增高，设置auto-height时，style.height不生效。</td>
</tr>
<tr id="row1307964637141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindinput</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">键盘输入时触发。</td>
</tr>
<tr id="row393335669141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindfocus</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">输入框聚焦时触发。</td>
</tr>
<tr id="row1819081793141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindblur</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">输入框失去焦点时触发。</td>
</tr>
<tr id="row831059221141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindconfirm</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">点击完成按钮时触发。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view class="page-section">
  <view class="textarea-wrp">
  <textarea
    bindblur="bindTextAreaBlur"
    bindinput="bindTextAreaInput"
    bindfocus="bindTextAreaFocus"
    bindconfirm="bindTextAreaConfirm"
    confirm-type="go"
    maxlength="{{140}}"
    auto-height="{{true}}"/>
  </view>
</view>
<view class="page-section">
  <view class="page-section-title">placeholder颜色是红色的</view>
  <view class="textarea-wrp">
  <textarea
    placeholder="placeholder颜色是红色的"
    placeholder-style="color:red;font-size:20;font-weight:200"/>
  </view>
</view>
```

js代码：

```
Page({
  data: {},
  bindTextAreaBlur(event) {
    // event.detail内容举例为：{"value":""}
    console.info('textArea组件输入框失去焦点时触发，value为：', event.detail);
  },
  bindTextAreaInput(event) {
    // event.detail内容举例为：{"value":""}
    console.info('textarea组件键盘输入时触发，value为：', event.detail);
  },
  bindTextAreaFocus(event) {
    // event.detail内容举例为：{"value":""}
    console.info('textArea组件输入框聚焦时触发，value为：', event.detail);
  },
  bindTextAreaConfirm(event) {
    // event.detail内容举例为：{"value":""}
    console.info('textArea组件点击完成按钮时触发，value为：', event.detail);
  }
});
```


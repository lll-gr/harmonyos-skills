# editor<a name="ZH-CN_TOPIC_0000002547362939"></a>

-   [属性](#属性)
-   [示例](#示例)

富文本编辑器组件，可以对图片、文字进行编辑。

编辑器导出内容支持带标签的html和纯文本的text，编辑器内部采用delta格式进行存储。通过setContents接口设置内容时，解析插入的html可能会由于一些非法标签导致解析错误，建议开发者在ASCF元服务内使用时，通过delta进行插入。

相关API：[EditorContext](富文本.md)

**起始版本：**  1.0.17

## 属性<a name="属性"></a>

<a name="table193431066141613"></a>
<table><thead align="left"><tr id="row1502531001141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1137707863141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">read-only</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">设置编辑器为只读</td>
</tr>
<tr id="row1205826346141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">placeholder</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">编辑器内容为空时占位符。</td>
</tr>
<tr id="row1888847786141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enable-formats</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Array.&lt;string&gt;</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">所有格式</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2009725085141613"><a name="p2009725085141613"></a><a name="p2009725085141613"></a>编辑器允许的名单内的格式。</p>
<p id="p724016728141613"><a name="p724016728141613"></a><a name="p724016728141613"></a>例如enable-formats=['bold','italic']，只有这两种格式会生效。如果enable-formats属性不设置，所有支持的格式都生效。支持的格式：参考<a href="富文本.md#editorcontextformat">EditorContext.format</a>支持的类型</p>
</td>
</tr>
<tr id="row1341054562141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enterkeyhint</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">enter</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1050179032141613"><a name="p1050179032141613"></a><a name="p1050179032141613"></a>点击编辑器拉起输入法后，输入法键盘右下角文字类型，有效值如下（不同机型不同输入法对该属性支持程度不一致）：</p>
<p id="p247888884141613"><a name="p247888884141613"></a><a name="p247888884141613"></a>send：输入法键盘的右下角文字为“发送”。</p>
<p id="p1410700133141613"><a name="p1410700133141613"></a><a name="p1410700133141613"></a>search：输入法键盘的右下角文字为“搜索”。</p>
<p id="p1167992363141613"><a name="p1167992363141613"></a><a name="p1167992363141613"></a>next：输入法键盘的右下角文字为“下一步”。</p>
<p id="p565389022141613"><a name="p565389022141613"></a><a name="p565389022141613"></a>previous：输入法键盘的右下角文字为“上一步“。</p>
<p id="p979760018141613"><a name="p979760018141613"></a><a name="p979760018141613"></a>go：输入法键盘的右下角文字为“开始”。</p>
<p id="p1932390980141613"><a name="p1932390980141613"></a><a name="p1932390980141613"></a>done：输入法键盘的右下角文字为“完成”。</p>
<p id="p433615405141613"><a name="p433615405141613"></a><a name="p433615405141613"></a>enter：输入法键盘的右下角文字为“换行”。</p>
</td>
</tr>
<tr id="row1264881566141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">confirm-hold</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">点击键盘回车键时是否保持键盘不收起</td>
</tr>
<tr id="row777232152141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindready</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">编辑器初始化完成时触发。</td>
</tr>
<tr id="row1406981320141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindfocus</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">编辑器聚焦时触发，event.detail = {html,text,delta}。</td>
</tr>
<tr id="row2084333820141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindblur</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">编辑器失去焦点时触发，detail = {html,text,delta}。</td>
</tr>
<tr id="row1037765359141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindinput</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">编辑器内容改变时触发，detail = {html,text,delta}</td>
</tr>
<tr id="row2081567548141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindstatuschange</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">通过Context方法改变编辑器内样式时触发，返回选区已设置的样式。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view class="page-section">
  <editor
    id="editor"
    read-only="{{readOnly}}"
    placeholder="{{placeholder}}"
    enable-formats="{{enableFormart}}"
    enterkeyhint="{{enterkeyhint}}"
    confirm-hold="{{confirmHold}}"
    bindinput="{{onInput}}"
    bindready="{{onReady}}"
    bindblur="{{onBlur}}"
    bindfocus="{{onFocus}}"
    bindstatuschange="{{onStatusChange}}" />
</view>
```

js代码：

```
Page({
  data: {
    readOnly: false,
    placeholder: '请输入',
    enableFormart: ['bold'],
    enterkeyhint: 'enter',
    confirmHold: true,
  },
  onReady(e) {
    const info = e.detail;
  },
  onFocus(e) {
    const { html, text, delta } = e.detail;
  },
  onBlur(e) {
    const { html, text, delta } = e.detail;
  },
  onInput(e) {
    const { html, text, delta } = e.detail;
  },
  onStatusChange(e) {
    const info = e.detail;
  }
});
```


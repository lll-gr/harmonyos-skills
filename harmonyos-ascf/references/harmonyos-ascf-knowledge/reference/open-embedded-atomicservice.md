# open-embedded-atomicservice<a name="ZH-CN_TOPIC_0000002515883044"></a>

-   [属性](#属性)
-   [示例](#示例)

当元服务需要打开另一个元服务让用户进行快捷操作时，可使用该组件将要打开的元服务以半屏形式跳转。

**起始版本：**  1.0.17

**依赖关系：**  HarmonyOS SDK版本≥5.1.0\(18\)

## 属性<a name="属性"></a>

<a name="table1785149603141613"></a>
<table><thead align="left"><tr id="row359768128141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row2054602822141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">appid</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">需要半屏跳转的元服务的AppId参数。</td>
</tr>
<tr id="row1768867635141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">path</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p982011005141613"><a name="p982011005141613"></a><a name="p982011005141613"></a>打开的页面路径。路径后可以带参数，参数与路径之间用?分隔，参数与键值用=相连，多个参数用&amp;分隔。参数作为query，在元服务的<a href="App.md">App.onLaunch</a>、<a href="App.md">App.onShow</a>和<a href="Page.md#onload">Page.onLoad</a>的回调函数中可以获得。</p>
<p id="p1236340368141613"><a name="p1236340368141613"></a><a name="p1236340368141613"></a>- path为空或无效值时，则打开首页。</p>
<p id="p1511234973141613"><a name="p1511234973141613"></a><a name="p1511234973141613"></a>- path不为空，则之前的路径应为在app.json中定义的代码包路径。</p>
<p id="p871324335141613"><a name="p871324335141613"></a><a name="p871324335141613"></a>例如，在app.json中定义了页面: "page/path/index"，则有效应用内页面路径为："page/path/index?key1=value1&amp;key2=value2"。</p>
<p id="p1416914705141613"><a name="p1416914705141613"></a><a name="p1416914705141613"></a><strong id="b631854234141613"><a name="b631854234141613"></a><a name="b631854234141613"></a>注意：</strong> 该字段仅当目标元服务是ASCF框架开发的元服务时可直接使用，对于ArkTS开发的元服务，需双方自行约定实现，参数将通过目标元服务的<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/js-apis-app-ability-want" target="_blank" rel="noopener noreferrer">Want</a>对象的parameters字段进行传递。</p>
</td>
</tr>
<tr id="row422426425141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">want-param</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p276436221141613"><a name="p276436221141613"></a><a name="p276436221141613"></a>需要传递给目标元服务的数据。</p>
<p id="p1312328360141613"><a name="p1312328360141613"></a><a name="p1312328360141613"></a>- 若被半屏打开的是ASCF框架开发的元服务，请通过ascfPara.extraData字段传入业务数据。</p>
<p id="p21302830141613"><a name="p21302830141613"></a><a name="p21302830141613"></a>例如：</p>
<p id="p798710766141613"><a name="p798710766141613"></a><a name="p798710766141613"></a>{ascfPara: {extraData: {data: "test"}}}</p>
<p id="p107407025141613"><a name="p107407025141613"></a><a name="p107407025141613"></a>- 若被半屏打开的是ArkTS开发的元服务，直接以平铺键值对形式传参，例如：{ data: "test" }。</p>
<p id="p824757496141613"><a name="p824757496141613"></a><a name="p824757496141613"></a><strong id="b1139388442141613"><a name="b1139388442141613"></a><a name="b1139388442141613"></a>注意：</strong> subPackageName为系统保留字段，请勿使用。</p>
</td>
</tr>
<tr id="row218024080141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">bindterminated</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p155771591141613"><a name="p155771591141613"></a><a name="p155771591141613"></a>退出的回调事件。被半屏打开的元服务正常退出时触发，event.detail = { params }，其中params为元服务退出时返回的数据。</p>
<p id="p1531211422141613"><a name="p1531211422141613"></a><a name="p1531211422141613"></a>- 若被半屏打开的是ArkTS开发的元服务，在目标元服务内通过调用<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/js-apis-inner-application-uiabilitycontext#terminateselfwithresult" target="_blank" rel="noopener noreferrer">terminateSelfWithResult</a>或<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/js-apis-inner-application-uiabilitycontext#terminateself-1" target="_blank" rel="noopener noreferrer">terminateSelf</a>正常退出时，触发本回调函数。</p>
<p id="p1076714543141613"><a name="p1076714543141613"></a><a name="p1076714543141613"></a>- 若被半屏打开的是ASCF框架开发的元服务，从1.0.18开始，在目标元服务内通过调用<a href="跳转-2.md#hasterminateself">has.terminateSelf</a>退出时，触发本回调函数。</p>
</td>
</tr>
<tr id="row4004922141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">binderror</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">异常的回调事件。被半屏打开的元服务发生运行时异常时触发，event.detail = { errCode, errMsg }。</td>
</tr>
</tbody>
</table>

**binderror返回值：**

<a name="table243851899141613"></a>
<table><thead align="left"><tr id="row256898894141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1573437524141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">10001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">An exception occurs during the running of the opened atomic service.</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view class="container">
    <open-embedded-atomicservice
        appid="{{appid}}"
        binderror="onError"
        bindterminated="onTerminated">
        <button>打开半屏元服务</button>
    </open-embedded-atomicservice>
</view>
```

js文件：

```
Page({
  data: {
    appid: "57xxxxxxxxx", // 此处为样例，请开发者替换为可打开的元服务ID
  },

  onError(err) {
    has.showModal({
      title: '打开元服务失败或发生运行时异常',
      content: JSON.stringify(err.detail),
    })
  },

  onTerminated(info) {
    has.showModal({
      title: '打开的元服务退出',
      content: JSON.stringify(info.detail.params),
    });
  }
});
```

css文件：

```
.container {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
```

体验示意图如下：

![](figures/zh-cn_image_0000002549865937.png)


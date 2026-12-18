# web-view<a name="ZH-CN_TOPIC_0000002547362947"></a>

-   [约束与限制](#约束与限制)
-   [模拟器支持情况](#模拟器支持情况)
-   [属性](#属性)
-   [示例](#示例)
-   [接口](#接口)
    -   [has.ascfweb.navigateTo](#hasascfwebnavigateto)
    -   [has.ascfweb.navigateBack](#hasascfwebnavigateback)
    -   [has.ascfweb.reLaunch](#hasascfwebrelaunch)
    -   [has.ascfweb.switchTab](#hasascfwebswitchtab)
    -   [has.ascfweb.redirectTo](#hasascfwebredirectto)
    -   [has.ascfweb.postMessage](#hasascfwebpostmessage)
    -   [has.ascfweb.getEnv](#hasascfwebgetenv)
    -   [has.checkJsApi](#hascheckjsapi)
    -   [has.chooseImage](#haschooseimage)
    -   [has.previewImage](#haspreviewimage)
    -   [has.uploadImage](#hasuploadimage)
    -   [has.downloadImage](#hasdownloadimage)
    -   [has.getNetworkType](#hasgetnetworktype)
    -   [has.openLocation](#hasopenlocation)
    -   [has.getLocation](#hasgetlocation)
    -   [has.login](#haslogin)
    -   [has.requestPayment](#hasrequestpayment)
    -   [has.cashierPicker](#hascashierpicker)
    -   [has.requestContract](#hasrequestcontract)
    -   [has.queryIapEnvStatus](#hasqueryiapenvstatus)
    -   [has.createIap](#hascreateiap)
    -   [has.finishIap](#hasfinishiap)
    -   [has.queryIap](#hasqueryiap)
    -   [has.queryIapProducts](#hasqueryiapproducts)
    -   [has.isIapSandboxActivated](#hasisiapsandboxactivated)
    -   [has.showIapManagedSubscriptions](#hasshowiapmanagedsubscriptions)
    -   [has.requestSubscribeMessage](#hasrequestsubscribemessage)
    -   [has.startRealNameVerification](#hasstartrealnameverification)
    -   [has.startRealNameAuth](#hasstartrealnameauth)
    -   [has.startFaceVerification](#hasstartfaceverification)
    -   [has.getPhoneNumber](#hasgetphonenumber)
    -   [has.getAvatarInfo](#hasgetavatarinfo)
    -   [has.getInvoiceTitle](#hasgetinvoicetitle)
    -   [has.getDeliveryAddress](#hasgetdeliveryaddress)
    -   [has.getServiceSubscription](#hasgetservicesubscription)
    -   [PurchaseData](#purchasedata)
    -   [PurchaseOrderPayload](#purchaseorderpayload)
    -   [SubGroupStatusPayload](#subgroupstatuspayload)
    -   [SubscriptionStatus](#subscriptionstatus)
    -   [SubRenewalInfo](#subrenewalinfo)
    -   [UIWindowParameter](#uiwindowparameter)
    -   [Product](#product)
    -   [SubscriptionInfo](#subscriptioninfo)
    -   [SubscriptionOffer](#subscriptionoffer)
    -   [PromotionalOffer](#promotionaloffer)

承载网页的容器。

此组件会自动铺满整个页面，每个页面只允许添加一个web-view组件。

**起始版本：**  1.0.4

## 约束与限制<a name="约束与限制"></a>

使用web-view组件之前需要完成开发准备，具体请参照[开发web-view组件](开发web-view组件.md)。

## 模拟器支持情况<a name="模拟器支持情况"></a>

从1.0.17版本开始，支持模拟器运行。

## 属性<a name="属性"></a>

<a name="table288823456141613"></a>
<table><thead align="left"><tr id="row1701223331141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row34261329141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">src</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">webview 指向网页的链接。</td>
</tr>
<tr id="row1857257202141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindload</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandler</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">网页加载成功时候触发此事件。e.detail = { src }。</td>
</tr>
<tr id="row677213132141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">binderror</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandler</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">网页加载失败的时候触发此事件。e.detail = { src }。</td>
</tr>
<tr id="row1804626698141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindmessage</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandler</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">网页通过<a href="#hasascfwebpostmessage">postMessage</a>方法向元服务发送消息，会在特定时机（如：网页后退、组件销毁）触发并收到。e.detail = { data }，data 是多次 postMessage 的参数组成的数组。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view>
  <web-view
    src="{{url}}"
    binderror="onError"
    bindload="onWebviewLoad"
    bindmessage="onWebviewMessage">
  </web-view>
</view>
```

js 代码：

```
Page({
  data: {
    url: 'https://www.example.com' // 此处仅为样例，请开发者更换为可用webview指向的网页链接
  },
  onWebviewMessage(e) {
    console.info('onMessage:', e);
  },
  onError(e) {
    console.error('onError:', e);
  },
  onWebviewLoad(e) {
    console.info('onLoad:', e.detail);
  }
});
```

## 接口<a name="接口"></a>

### has.ascfweb.navigateTo<a name="hasascfwebnavigateto"></a>

has.ascfweb.navigateTo\(Object object\)

保留当前页面，跳转到应用内的某个页面。但是不能跳转到tabBar页面。使用  [has.ascfweb.navigateBack](#hasascfwebnavigateback)  可以返回到原页面。

**起始版本：**  1.0.4

**参数：**

参数为Object对象，包括以下字段。

<a name="table575641686141613"></a>
<table><thead align="left"><tr id="row1644384256141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row312186520141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">url</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1635440015141613"><a name="p1635440015141613"></a><a name="p1635440015141613"></a>需要跳转的应用内非tabBar的页面路径（在app.json中定义的代码包路径），路径后可以带参数。参数与路径之间用?分隔，参数与键值用=相连，多个参数用&amp;分隔。</p>
<p id="p369703173141613"><a name="p369703173141613"></a><a name="p369703173141613"></a>支持格式：（假设app.json中定义了页面: "page/path/path"）</p>
<p id="p269803593141613"><a name="p269803593141613"></a><a name="p269803593141613"></a>1. 以"/"开头，是全局路径。</p>
<p id="p749859382141613"><a name="p749859382141613"></a><a name="p749859382141613"></a>2. 其他路径，例如：a.png、./a.png、../a.png。</p>
</td>
</tr>
<tr id="row1790808432141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1417685450141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row550721369141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数。（调用成功、失败都会执行）</td>
</tr>
</tbody>
</table>

**示例：**

```
has.ascfweb.navigateTo({
  url: '/page/path/path?key=1',
  success: () => {
    console.info('navigateTo success');
  },
  fail: (err) => {
    console.error(`navigateTo fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`navigateTo complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.ascfweb.navigateBack<a name="hasascfwebnavigateback"></a>

has.ascfweb.navigateBack\(Object object\)

关闭当前页面，返回上一页面或多级页面。

**起始版本：**  1.0.4

**参数：**

参数为Object对象，包括以下字段。

<a name="table1486251377141613"></a>
<table><thead align="left"><tr id="row415496937141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1461438430141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">delta</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">返回的页面数，如果delta大于现有页面数，则返回到首页。</td>
</tr>
<tr id="row344871282141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row55114392141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1734904856141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
// 注意：调用 navigateTo 跳转时，调用该方法的页面会被加入堆栈，而 redirectTo 方法则不会。见下方示例代码
// 此处是A页面
has.ascfweb.navigateTo({
  url: 'B?id=1'
});
// 此处是B页面
has.ascfweb.navigateTo({
  url: 'C?id=1'
});
// 在C页面内 navigateBack，将返回A页面
has.ascfweb.navigateBack({
  delta: 2
});
```

### has.ascfweb.reLaunch<a name="hasascfwebrelaunch"></a>

has.ascfweb.reLaunch\(Object object\)

关闭所有页面，打开到应用内的某个页面。

**起始版本：**  1.0.4

**参数：**

参数为Object对象，包括以下字段。

<a name="table1187865110141613"></a>
<table><thead align="left"><tr id="row1399458888141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row92455406141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">url</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p332257112141613"><a name="p332257112141613"></a><a name="p332257112141613"></a>需要跳转的应用内页面路径（在app.json中定义的代码包路径），非tabBar的页面路径后可以带参数。参数与路径之间用?分隔，参数与键值用=相连，多个参数用&amp;分隔。</p>
<p id="p832769874141613"><a name="p832769874141613"></a><a name="p832769874141613"></a>支持格式：（假设app.json中定义了页面: "page/path/path"）</p>
<p id="p1905245312141613"><a name="p1905245312141613"></a><a name="p1905245312141613"></a>1. 以"/"开头，是全局路径。</p>
<p id="p1608859920141613"><a name="p1608859920141613"></a><a name="p1608859920141613"></a>2. 其他路径，例如：a.png、./a.png、../a.png。</p>
</td>
</tr>
<tr id="row1537996492141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1762748473141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row865950037141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
// A页面跳转
has.ascfweb.reLaunch({
  url: 'test?id=1'
});

// B页面
// options内含有路径后携带参数
Page({
  onLoad (option) {
    console.info(option.query);
  }
});
```

### has.ascfweb.switchTab<a name="hasascfwebswitchtab"></a>

has.ascfweb.switchTab\(Object object\)

如果应用定义了多标签\(tab\)，即客户端窗口的底部或顶部有可切换页面的标签\(tab\)，那么可以通过此接口跳转到 tabBar 页面，同时关闭其他所有非 tabBar 页面。

**起始版本：**  1.0.4

**参数：**

参数为Object对象，包括以下字段。

<a name="table978854632141613"></a>
<table><thead align="left"><tr id="row1167136241141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row302492147141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">url</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1188576578141613"><a name="p1188576578141613"></a><a name="p1188576578141613"></a>需要跳转的tabBar页面路径（需要在app.json的tabbar字段定义的页面），路径后不能带参数。</p>
<p id="p1893676805141613"><a name="p1893676805141613"></a><a name="p1893676805141613"></a>支持格式：（假设app.json的tabbar字段定义了页面: "page/tab1/tab1"）</p>
<p id="p2083101304141613"><a name="p2083101304141613"></a><a name="p2083101304141613"></a>1. 以"/"开头，加上tabbar字段定义的页面路径；例如："/page/tab1/tab1"。</p>
<p id="p169353992141613"><a name="p169353992141613"></a><a name="p169353992141613"></a>2. 其他路径，例如：tab1、./tab1、../tab1。</p>
</td>
</tr>
<tr id="row629306654141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1094548175141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1487099755141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
// app.json
  "tabBar": {
    "list": [{
      "pagePath": "index",
      "text": "首页"
    },{
      "pagePath": "other",
      "text": "其他"
    }]
  }
```

```
has.ascfweb.switchTab({
  url: '/index'
});
```

### has.ascfweb.redirectTo<a name="hasascfwebredirectto"></a>

has.ascfweb.redirectTo\(Object object\)

关闭当前页面，跳转到应用内的某个页面，但是不允许跳转到 tabBar 页面。

**起始版本：**  1.0.4

**参数：**

参数为Object对象，包括以下字段。

<a name="table2088048788141613"></a>
<table><thead align="left"><tr id="row1175427189141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row123291766141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">url</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p249035151141613"><a name="p249035151141613"></a><a name="p249035151141613"></a>需要跳转的应用内非tabBar的页面路径（在app.json中定义的代码包路径），路径后可以带参数。参数与路径之间用?分隔，参数与键值用=相连，多个参数用&amp;分隔。</p>
<p id="p378217720141613"><a name="p378217720141613"></a><a name="p378217720141613"></a>支持格式：（假设app.json中定义了页面: "page/path/path"）</p>
<p id="p1208450163141613"><a name="p1208450163141613"></a><a name="p1208450163141613"></a>1. 以"/"开头，是全局路径。</p>
<p id="p767552012141613"><a name="p767552012141613"></a><a name="p767552012141613"></a>2. 其他路径，例如：a.png、./a.png、../a.png。</p>
</td>
</tr>
<tr id="row1119107649141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row13257674141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1702483996141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.ascfweb.redirectTo({
  url: 'test?id=1'
});
```

### has.ascfweb.postMessage<a name="hasascfwebpostmessage"></a>

has.ascfweb.postMessage\(Object object\)

此方法用于网页向元服务发送消息，会在特定时机（元服务后退、组件销毁）触发组件的 bindmessage 上绑定的方法，方法的回调参数为网页postMessage的信息的数组队列。

**起始版本：**  1.0.4

**参数：**

参数为Object对象，包括以下字段。

<a name="table1904369605141613"></a>
<table><thead align="left"><tr id="row2056907721141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row685496246141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">data</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string | Object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">发出的消息对象或字符串。</td>
</tr>
<tr id="row1284101532141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">success回调表示把data数据存储成功。存储成功的数据会在元服务后退、组件销毁时，通过bindmessage发送给用户。</td>
</tr>
<tr id="row1155078619141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">回调表示没有把data数据存储成功。</td>
</tr>
<tr id="row906031184141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.ascfweb.postMessage({ data: 'foo' });
has.ascfweb.postMessage({ data: {foo: 'bar'} });
```

### has.ascfweb.getEnv<a name="hasascfwebgetenv"></a>

has.ascfweb.getEnv\(function callback\)

获取当前环境。以callback形式返回结果。

**起始版本：**  1.0.4

**参数：**

<a name="table306368005141613"></a>
<table><thead align="left"><tr id="row611697795141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1308047202141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">获取当前环境的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

Object类型，包括以下字段。

<a name="table1752286467141613"></a>
<table><thead align="left"><tr id="row357775485141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row211813401141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascfweb</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">判断当前是否在ascfweb环境中。</td>
</tr>
<tr id="row1512587909141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">systemInfo</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">系统信息</td>
</tr>
</tbody>
</table>

**systemInfo说明：**

<a name="table750055965141613"></a>
<table><thead align="left"><tr id="row354374925141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row374095286141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">deviceType</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">设备类型。</td>
</tr>
<tr id="row397247557141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">brand</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">设备品牌名称。</td>
</tr>
<tr id="row1640065450141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">productModel</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">认证型号。</td>
</tr>
<tr id="row342501146141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">osFullName</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">系统版本。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.ascfweb.getEnv(function(res) {
  console.info(res.ascfweb);   // true
  console.info(res.systemInfo);
});
```

### has.checkJsApi<a name="hascheckjsapi"></a>

has.checkJsApi\(Object object\)

使用checkJsApi判断当前宿主是否支持某些API。

**起始版本：**  1.0.4

**参数：**

参数为Object对象，包括以下字段。

<a name="table1518647629141613"></a>
<table><thead align="left"><tr id="row628972193141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1879962509141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">jsApiList</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">需要check的api名称数组。</td>
</tr>
<tr id="row1145764899141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row123658904141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row25550896141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数。（调用成功、失败都会执行）</td>
</tr>
</tbody>
</table>

**示例：**

```
has.checkJsApi({
  jsApiList: ['chooseImage', 'previewImage', 'compressImage', 'uploadFile'],
  success(res) {
    console.info(`checkJsApi success , res = ${JSON.stringify(res)}`);
  },
  fail(err) {
    console.error(`checkJsApi fail , err = ${JSON.stringify(err)}`);
  }
});
```

### has.chooseImage<a name="haschooseimage"></a>

has.chooseImage\(Object object\)

从本地相册选择图片或使用相机拍照。

**起始版本：**  1.0.4

**参数：**

参数为Object对象，包括以下字段。

<a name="table1300922598141613"></a>
<table><thead align="left"><tr id="row1982727358141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3"><strong id="b1346594479141613"><a name="b1346594479141613"></a><a name="b1346594479141613"></a>默认值</strong></th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1194856513141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">count</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">9</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">最多可以选择的图片张数。默认值为9，最大不能超过20。</td>
</tr>
<tr id="row1930111586141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">sizeType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string[]</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">['original', 'compressed']</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1504089125141613"><a name="p1504089125141613"></a><a name="p1504089125141613"></a>所选的图片的尺寸。</p>
<p id="p199060502141613"><a name="p199060502141613"></a><a name="p199060502141613"></a>- original：原图。</p>
<p id="p1971406236141613"><a name="p1971406236141613"></a><a name="p1971406236141613"></a>- compressed：压缩图。</p>
</td>
</tr>
<tr id="row1938605776141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">sourceType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string[]</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">['album', 'camera']</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2137832011141613"><a name="p2137832011141613"></a><a name="p2137832011141613"></a>选择图片的来源。</p>
<p id="p779290041141613"><a name="p779290041141613"></a><a name="p779290041141613"></a>- album：从相册选图。</p>
<p id="p1259558025141613"><a name="p1259558025141613"></a><a name="p1259558025141613"></a>- camera：使用相机拍摄。</p>
</td>
</tr>
<tr id="row1923525549141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1505601877141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1543383927141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）</td>
</tr>
</tbody>
</table>

**success返回值：**

<a name="table1054057824141613"></a>
<table><thead align="left"><tr id="row145783703141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row162840535141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">tempFilePaths</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Array&lt;string&gt;</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">图片的本地临时文件路径列表 (本地路径)。</td>
</tr>
<tr id="row319479503141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">tempFiles</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Array&lt;object&gt;</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">图片的本地临时文件列表。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.chooseImage({
  count: 1, // 默认9
  sizeType: ['original', 'compressed'], // 可以指定是原图还是压缩图，默认二者都有
  sourceType: ['album', 'camera'], // 可以指定来源是相册还是相机，默认二者都有
  success: (res) => {
    console.info('chooseImage success', res.tempFilePaths);
  },
  fail: (err) => {
    console.error(`chooseImage fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`chooseImage complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.previewImage<a name="haspreviewimage"></a>

has.previewImage\(Object object\)

在新页面中预览图片，预览的过程中用户可以进行保存图片等操作。

**起始版本：**  1.0.4

**注意事项**：在调用此接口时如果需要支持保存网络资源，需要先完成[配置服务器域名](https://developer.huawei.com/consumer/cn/doc/atomic-guides/agc-help-harmonyos-server-domain)。

**参数：**

参数为Object对象，包括以下字段。

<a name="table709726485141613"></a>
<table><thead align="left"><tr id="row489222436141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3"><strong id="b720970605141613"><a name="b720970605141613"></a><a name="b720970605141613"></a>默认值</strong></th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1083057699141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">current</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">urls的第一个元素（即第一张图片url）</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当前显示的图片的链接。</td>
</tr>
<tr id="row153020109141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">urls</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string[]</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">需要预览的图片列表（支持网络图片和本地图片，本地图片路径以internal://开头）。</td>
</tr>
<tr id="row1785844698141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">showmenu</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否显示长按菜单。</td>
</tr>
<tr id="row184468641141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1096197438141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1558735502141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数。（调用成功、失败都会执行）</td>
</tr>
</tbody>
</table>

**示例：**

```
has.previewImage({
  current: '', // 当前显示图片的http链接
  urls: [] // 需要预览的图片http链接列表
});
```

### has.uploadImage<a name="hasuploadimage"></a>

has.uploadImage\(Object object\)

将本地图片上传到服务器。

**起始版本：**  1.0.4

**需要权限**：在module.json5中声明**ohos.permission.INTERNET**。

**注意事项**：在调用此接口前，需要先完成[配置服务器域名](https://developer.huawei.com/consumer/cn/doc/atomic-guides/agc-help-harmonyos-server-domain)。

**参数：**

参数为Object对象，包括以下字段。

<a name="table220989047141613"></a>
<table><thead align="left"><tr id="row1351754707141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row745210096141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">url</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">开发者服务器地址。</td>
</tr>
<tr id="row1336497345141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">filePath</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">要上传文件资源的路径 。(本地路径)</td>
</tr>
<tr id="row2006965010141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">name</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">文件对应的key，开发者在服务端可以通过这个key获取文件的二进制内容。</td>
</tr>
<tr id="row71915690141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">header</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">HTTP请求Header，Header中不能设置Referer。</td>
</tr>
<tr id="row1757658177141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">formData</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">Object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">HTTP 请求中其他额外的form data。</td>
</tr>
<tr id="row263599618141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1731604300141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1821366815141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数。（调用成功、失败都会执行）</td>
</tr>
</tbody>
</table>

**示例：**

```
has.chooseImage({
  success (res) {
    const tempFilePaths = res.tempFilePaths;
    has.uploadImage({
      url: 'https://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
      filePath: tempFilePaths[0],
      name: 'file',
      formData: {
        'user': 'test'
      },
      success (res){
        const data = res.data;
        //do something
      }
    });
 }});
```

### has.downloadImage<a name="hasdownloadimage"></a>

has.downloadImage\(Object object\)

下载图片资源到本地。

**起始版本：**  1.0.4

**需要权限**：在module.json5中声明**ohos.permission.INTERNET**。

**注意事项**：在调用此接口前，需要先完成[配置服务器域名](https://developer.huawei.com/consumer/cn/doc/atomic-guides/agc-help-harmonyos-server-domain)。

**参数：**

参数为Object对象，包括以下字段。

<a name="table1824754904141613"></a>
<table><thead align="left"><tr id="row180010218141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row781629402141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">url</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">开发者服务器地址。</td>
</tr>
<tr id="row492435238141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">header</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">HTTP请求Header，Header中不能设置Referer。</td>
</tr>
<tr id="row1237149766141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">filePath</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">指定文件下载后存储的路径 。(只支持internal://files/开头的本地用户文件路径)</td>
</tr>
<tr id="row923885669141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row704118645141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row245673120141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）</td>
</tr>
</tbody>
</table>

**示例：**

```
has.downloadImage({
  url: 'https://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
  success(res) {
    // 只要服务器有响应数据，就会把响应内容写入文件并进入 success 回调，业务需要自行判断是否下载到了想要的内容
    if (res.statusCode === 200) {
      let filePath = res.filePath;
    }
  }
});
```

### has.getNetworkType<a name="hasgetnetworktype"></a>

has.getNetworkType\(Object object\)

获取网络类型。

**起始版本：**  1.0.4

**需要权限：**  在module.json5中声明**ohos.permission.GET\_NETWORK\_INFO**。

**参数：**

参数为Object对象，包括以下字段。

<a name="table82157096141613"></a>
<table><thead align="left"><tr id="row944126298141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row987244599141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row481189512141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row116135198141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数。（调用成功、失败都会执行）</td>
</tr>
</tbody>
</table>

**success返回值：**

<a name="table1597813940141613"></a>
<table><thead align="left"><tr id="row38124963141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row114840242141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">networkType</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p26492543141613"><a name="p26492543141613"></a><a name="p26492543141613"></a>网络类型。</p>
<p id="p164472603141613"><a name="p164472603141613"></a><a name="p164472603141613"></a>- cellular：蜂窝网络</p>
<p id="p1687226060141613"><a name="p1687226060141613"></a><a name="p1687226060141613"></a>- wifi：Wi-Fi网络</p>
<p id="p1390171854141613"><a name="p1390171854141613"></a><a name="p1390171854141613"></a>- bluetooth：蓝牙网络</p>
<p id="p1339029367141613"><a name="p1339029367141613"></a><a name="p1339029367141613"></a>- ethernet：以太网网络</p>
<p id="p659778614141613"><a name="p659778614141613"></a><a name="p659778614141613"></a>- vpn：VPN网络</p>
<p id="p360979643141613"><a name="p360979643141613"></a><a name="p360979643141613"></a>- none：无网络</p>
<p id="p2001484668141613"><a name="p2001484668141613"></a><a name="p2001484668141613"></a>- unknown：不常见的网络类型</p>
</td>
</tr>
</tbody>
</table>

**示例：**

```
has.getNetworkType({
  success: (res) => {
    const networkType = res.networkType; // 返回网络类型cellular，wifi，bluetooth，ethernet，vpn，none，unknown
    console.info('getNetworkType success', networkType);
  }
});
```

### has.openLocation<a name="hasopenlocation"></a>

has.openLocation\(Object object\)

使用引擎内置地图查看具体位置。

**起始版本：**  1.0.4

**参数：**

参数为Object对象，包括以下字段。

<a name="table24934943141613"></a>
<table><thead align="left"><tr id="row1277071104141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3"><strong id="b312177131141613"><a name="b312177131141613"></a><a name="b312177131141613"></a>默认值</strong></th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row901743008141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">latitude</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1891313125141613"><a name="p1891313125141613"></a><a name="p1891313125141613"></a>纬度，范围为-90 ~ 90，负数表示南纬。</p>
<p id="p1260209216141613"><a name="p1260209216141613"></a><a name="p1260209216141613"></a><strong id="b134167828141613"><a name="b134167828141613"></a><a name="b134167828141613"></a>说明：</strong> 中国大陆及港澳地区，请使用gcj02，其他地区请使用wgs84。</p>
</td>
</tr>
<tr id="row1938000769141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">longitude</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p358111745141613"><a name="p358111745141613"></a><a name="p358111745141613"></a>经度，范围为-180 ~ 180，负数表示西经。根据type字段决定使用哪套坐标系。</p>
<p id="p106713182141613"><a name="p106713182141613"></a><a name="p106713182141613"></a><strong id="b1509931090141613"><a name="b1509931090141613"></a><a name="b1509931090141613"></a>说明：</strong> 中国大陆及港澳地区，请使用gcj02，其他地区请使用wgs84。</p>
</td>
</tr>
<tr id="row98554164141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">name</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">位置名。</td>
</tr>
<tr id="row622155507141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">address</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">地址的详情说明。</td>
</tr>
<tr id="row1858216468141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row2096314773141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1592425622141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）</td>
</tr>
</tbody>
</table>

**示例：**

```
has.openLocation({
  latitude: 0, // 纬度，浮点数，范围为90 ~ -90
  longitude: 0, // 经度，浮点数，范围为180 ~ -180。
  name: '', // 位置名
  address: '' // 地址详情说明
});
```

### has.getLocation<a name="hasgetlocation"></a>

has.getLocation\(Object object\)

获取当前的地理位置、速度。开启高精度定位，接口耗时会增加，可指定 highAccuracyExpireTime 作为超时时间。

**起始版本：**  1.0.4

**需要权限：**  在module.json5中声明**ohos.permission.LOCATION**和**ohos.permission.APPROXIMATELY\_LOCATION**。

**参数：**

参数为Object对象，包括以下字段。

<a name="table278886344141613"></a>
<table><thead align="left"><tr id="row550970682141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1741329302141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">wgs84</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">wgs84返回gps坐标，gcj02返回国测局坐标。</td>
</tr>
<tr id="row2056903353141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">altitude</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">传入true会返回高度信息，由于获取高度需要较高精确度，会减慢接口返回速度。</td>
</tr>
<tr id="row609053321141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">isHighAccuracy</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">开启高精度定位。</td>
</tr>
<tr id="row437240890141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">highAccuracyExpireTime</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">高精度定位超时时间(ms)，指定时间内返回最高精度，该值3000ms以上高精度定位才有效果。</td>
</tr>
<tr id="row1354093171141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row252334094141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row781230062141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）</td>
</tr>
</tbody>
</table>

**success返回值：**

<a name="table198071692141613"></a>
<table><thead align="left"><tr id="row1349492157141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1436756276141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">latitude</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">纬度，范围为-90~90，负数表示南纬，根据type参数确定使用坐标。</td>
</tr>
<tr id="row58050290141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">longitude</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">经度，范围为-180~180，负数表示西经，根据type参数确定使用坐标。</td>
</tr>
<tr id="row1355956612141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">speed</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">速度，单位m/s。</td>
</tr>
<tr id="row1540452290141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">accuracy</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">位置的精确度，反映与真实位置之间的接近程度，可以理解成10即与真实位置相差10m，越小越精确。</td>
</tr>
<tr id="row2032832009141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">altitude</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">高度，单位m。</td>
</tr>
<tr id="row666688905141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">verticalAccuracy</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">垂直精度，单位m。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.getLocation({
  type: 'wgs84', // 默认为wgs84的gps坐标，如果要返回直接给openLocation用的火星坐标，可传入'gcj02'
  success: function (res) {
    let latitude = res.latitude; // 纬度，浮点数，范围为90 ~ -90
    let longitude = res.longitude; // 经度，浮点数，范围为180 ~ -180。
    let speed = res.speed; // 速度，以米/每秒计
    let accuracy = res.accuracy; // 位置精度
  }
});
```

### has.login<a name="haslogin"></a>

has.login\(Object object\)

调用接口获取登录凭证（code）。使用该凭证进一步换取用户登录状态信息，包括用户在当前程序中的唯一标识（openid）、平台账号下的唯一标识（unionid）。用户数据的加密与解密通信需要依赖会话密钥来完成。进一步使用参考[获取华为账号用户信息](获取华为账号用户信息.md)。

**起始版本：**  1.0.9

**参数：**

参数为Object对象，包括以下字段。

<a name="table785348298141613"></a>
<table><thead align="left"><tr id="row402908708141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row874506873141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row634006091141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1104659872141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值**：

<a name="table499244302141613"></a>
<table><thead align="left"><tr id="row1629538052141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1782932609141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">code</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">用户登录凭证（有效期五分钟）。</td>
</tr>
<tr id="row448592804141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">idToken</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">JWT格式的字符串，包含用户信息。</td>
</tr>
<tr id="row1114626121141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">openID</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">华为账号用户在不同类型的产品的身份ID，同一个用户不同应用，OpenID值不同。</td>
</tr>
<tr id="row1109103795141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">unionID</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">华为账号用户在同一个开发者账号下产品的身份ID，同一个用户，同一个开发者账号下管理的不同应用，UnionID值相同。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.login({
  success: (res) => {
    console.info(`login success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`login fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`login complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.requestPayment<a name="hasrequestpayment"></a>

has.requestPayment\(Object object\)

拉起华为支付或跳转三方支付。使用前请参考[华为支付服务-开发准备](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/payment-preparations)。

**起始版本：**  1.0.9

**参数：**

参数为Object对象，包括以下字段。

<a name="table1999837399141613"></a>
<table><thead align="left"><tr id="row1956605966141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row588325203141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">orderStr</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">拉起华为支付收银台或者跳转三方支付传入的订单信息，json字符串格式，具体数据格式要求参考<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/payment-model#section159202591414" target="_blank" rel="noopener noreferrer">orderStr</a>。</td>
</tr>
<tr id="row1096565280141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">payload</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p394214284141613"><a name="p394214284141613"></a><a name="p394214284141613"></a>预留信息，在请求接口时，入参如果传递，接口响应中则会原样返回。</p>
<p id="p1156750194141613"><a name="p1156750194141613"></a><a name="p1156750194141613"></a><strong id="b518513883141613"><a name="b518513883141613"></a><a name="b518513883141613"></a>说明：</strong></p>
<p id="p811206237141613"><a name="p811206237141613"></a><a name="p811206237141613"></a> 1. 入参如果传递代表跳转三方支付，拉起H5支付场景下需要固定传递“AP”。</p>
<p id="p1094960092141613"><a name="p1094960092141613"></a><a name="p1094960092141613"></a> 2. 入参如果不传递代表拉起华为支付。</p>
<p id="p20945470141613"><a name="p20945470141613"></a><a name="p20945470141613"></a><strong id="b2020893292141613"><a name="b2020893292141613"></a><a name="b2020893292141613"></a>起始版本：</strong> 1.0.10</p>
</td>
</tr>
<tr id="row59668103141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1515068694141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1510042591141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值**：

拉起华为支付success的返回值为空，跳转三方支付success的返回值包括以下字段。

<a name="table781586054141613"></a>
<table><thead align="left"><tr id="row1348677370141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1285154053141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">selectedPaymentType</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p900966424141613"><a name="p900966424141613"></a><a name="p900966424141613"></a>用户选择的支付方式。</p>
<p id="p626798203141613"><a name="p626798203141613"></a><a name="p626798203141613"></a>- wechat_pay：微信支付</p>
<p id="p1757240945141613"><a name="p1757240945141613"></a><a name="p1757240945141613"></a>- ali_pay：支付宝支付</p>
<p id="p603939310141613"><a name="p603939310141613"></a><a name="p603939310141613"></a>- 其他（其他为商户申请配置三方支付方式时所申请的三方支付相关配置）</p>
</td>
</tr>
<tr id="row1464556718141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">clientToken</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">客户端凭证。</td>
</tr>
<tr id="row1355533170141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">nextStep</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">下一步支付流程。</td>
</tr>
<tr id="row96675717141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">extraInfo</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">保留字段，json string格式。</td>
</tr>
<tr id="row24168451141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">payload</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1765205681141613"><a name="p1765205681141613"></a><a name="p1765205681141613"></a>预留信息，在请求接口时，入参如果传递，接口响应中则会原样返回。</p>
<p id="p1368325544141613"><a name="p1368325544141613"></a><a name="p1368325544141613"></a><strong id="b716355491141613"><a name="b716355491141613"></a><a name="b716355491141613"></a>说明：</strong> 拉起H5支付场景下需要固定传递“AP”。</p>
</td>
</tr>
</tbody>
</table>

**示例（拉起华为支付）：**

```
has.requestPayment({
  orderStr: 'xxx',
  success: (res) => {
    console.info(`requestPayment success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`requestPayment fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`requestPayment complete, res = ${JSON.stringify(res)}`);
  }
});
```

**示例（跳转三方支付）：**

```
has.requestPayment({
  orderStr: 'xxx',
  payload: 'AP',
  success: (res) => {
    console.info(`requestPayment success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`requestPayment fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`requestPayment complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.cashierPicker<a name="hascashierpicker"></a>

has.cashierPicker\(Object object\)

拉起通用收银台。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table883130977141613"></a>
<table><thead align="left"><tr id="row1244993344141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1797536420141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">tradeSummary</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">订单的摘要信息。</td>
</tr>
<tr id="row1048447154141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">amount</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">订单总金额（单位：分）。</td>
</tr>
<tr id="row2065460507141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">currency</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p756454919141613"><a name="p756454919141613"></a><a name="p756454919141613"></a>货币单位。</p>
<p id="p342208620141613"><a name="p342208620141613"></a><a name="p342208620141613"></a><strong id="b249670386141613"><a name="b249670386141613"></a><a name="b249670386141613"></a>说明：</strong></p>
<p id="p1842601594141613"><a name="p1842601594141613"></a><a name="p1842601594141613"></a> 不传递则收银台不显示货币单位。</p>
<p id="p1471767349141613"><a name="p1471767349141613"></a><a name="p1471767349141613"></a> 传递后收银台可以转换成货币符号则显示货币符号（比如￥），转换不了则显示所传递的值。</p>
</td>
</tr>
<tr id="row1179289609141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">extraInfo</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">保留字段，json string格式（商户可以通过selectedPaymentType字段指定支付方式）。</td>
</tr>
<tr id="row871227498141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row222407969141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1692487106141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值**：

<a name="table1824060436141613"></a>
<table><thead align="left"><tr id="row1886501153141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1148283705141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">selectedPaymentType</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1632443333141613"><a name="p1632443333141613"></a><a name="p1632443333141613"></a>用户选择的支付方式。</p>
<p id="p306779853141613"><a name="p306779853141613"></a><a name="p306779853141613"></a>wechat_pay：微信支付</p>
<p id="p2129700843141613"><a name="p2129700843141613"></a><a name="p2129700843141613"></a>ali_pay：支付宝支付</p>
<p id="p1260953057141613"><a name="p1260953057141613"></a><a name="p1260953057141613"></a>其他（其他为商户申请配置三方支付方式时所申请的三方支付相关配置）</p>
</td>
</tr>
<tr id="row396264828141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">clientToken</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">客户端凭证。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.cashierPicker({
  tradeSummary: '',
  amount: 100,
  currency: 'CNY',
  extraInfo: '',
  success: (res) => {
    console.info(`cashierPicker success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`cashierPicker fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`cashierPicker complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.requestContract<a name="hasrequestcontract"></a>

has.requestContract\(Object object\)

调起华为支付签约服务。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table1686258385141613"></a>
<table><thead align="left"><tr id="row773502419141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row2079747694141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">contractStr</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">拉起签约收银台入参，<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/payment-model#section01944104716" target="_blank" rel="noopener noreferrer">contractStr</a>是json字符串的格式。</td>
</tr>
<tr id="row285242493141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1170424041141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row2127223157141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.requestContract({
  contractStr: 'xxx',
  success: (res) => {
    console.info(`requestContract success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`requestContract fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`requestContract complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.queryIapEnvStatus<a name="hasqueryiapenvstatus"></a>

has.queryIapEnvStatus\(Object object\)

查询用户登录的账号服务地是否在IAP Kit支持结算的国家/地区中。当前只支持中国大陆。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table1491464449141613"></a>
<table><thead align="left"><tr id="row1984878278141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1871737713141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row474744417141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row2077098683141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table1236419140141613"></a>
<table><thead align="left"><tr id="row546132012141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row512771678141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row1753989946141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860000</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The operation was canceled by the user.</td>
</tr>
<tr id="row1099841588141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row1006735398141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row1364428741141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row1388997604141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row2101541667141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.queryIapEnvStatus({
  success() {
    console.info('iap is support');
  },
  fail(err) {
    console.error(`iap is not support, err = ${JSON.stringify(err)}`);
  }
});
```

### has.createIap<a name="hascreateiap"></a>

has.createIap\(Object object\)

发起购买，支持消耗型商品、非消耗型商品和自动续期订阅商品。在[HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/)创建商品后，使用此接口拉起华为应用内支付收银台，显示商品名称、价格等信息。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table1948882487141613"></a>
<table><thead align="left"><tr id="row1007895822141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row2119673370141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">待支付的商品ID。商品ID来源于开发者在<a href="https://developer.huawei.com/consumer/cn/hdc-console#/" target="_blank" rel="noopener noreferrer">HarmonyOS开发者中心</a>中配置商品信息时设置的“商品ID”，具体请参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">配置商品信息</a>。</td>
</tr>
<tr id="row1635897231141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1597229132141613"><a name="p1597229132141613"></a><a name="p1597229132141613"></a>需要查询的商品类型。</p>
<p id="p921736828141613"><a name="p921736828141613"></a><a name="p921736828141613"></a>0：消耗型商品</p>
<p id="p1216097364141613"><a name="p1216097364141613"></a><a name="p1216097364141613"></a>1：非消耗型商品</p>
<p id="p1153976963141613"><a name="p1153976963141613"></a><a name="p1153976963141613"></a>2：自动续期订阅商品</p>
<p id="p58294590141613"><a name="p58294590141613"></a><a name="p58294590141613"></a>3：非续期订阅商品</p>
</td>
</tr>
<tr id="row946727553141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">developerPayload</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p108406202141613"><a name="p108406202141613"></a><a name="p108406202141613"></a>商户侧保留信息。</p>
<p id="p1930642727141613"><a name="p1930642727141613"></a><a name="p1930642727141613"></a>若该字段有值，在支付成功后的回调结果中会原样返回给应用。</p>
<p id="p384721622141613"><a name="p384721622141613"></a><a name="p384721622141613"></a><strong id="b1596414614141613"><a name="b1596414614141613"></a><a name="b1596414614141613"></a>说明：</strong> 该参数长度限制为[0, 256]。</p>
</td>
</tr>
<tr id="row391932747141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">reservedInfo</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p435208993141613"><a name="p435208993141613"></a><a name="p435208993141613"></a>要求JSON String格式，商户可以将额外需要传入的字段以key-value的形式设置在JSON String中，并通过该参数传入。</p>
<p id="p2059174310141613"><a name="p2059174310141613"></a><a name="p2059174310141613"></a>例如：</p>
<p id="p18058492141613"><a name="p18058492141613"></a><a name="p18058492141613"></a>let reservedInfo = "{"key1":"value1","key2":"value2"}";</p>
<p id="p1855825603141613"><a name="p1855825603141613"></a><a name="p1855825603141613"></a><strong id="b1562729783141613"><a name="b1562729783141613"></a><a name="b1562729783141613"></a>说明：</strong> 该字段为预留字段，可选传入，开发者暂时无需关注。</p>
</td>
</tr>
<tr id="row645237558141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">promotionalOfferId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">优惠ID。优惠ID来源于开发者在<a href="https://developer.huawei.com/consumer/cn/hdc-console#/" target="_blank" rel="noopener noreferrer">HarmonyOS开发者中心</a>中配置商品信息时设置的促销优惠标识符，具体请参见<a href="https://developer.huawei.com/consumer/cn/doc/app/promotion-renewal-0000001959074897" target="_blank" rel="noopener noreferrer">设置促销价格</a>。传递该字段且要生效，需传递jwsRepresentation字段包含促销优惠信息。</td>
</tr>
<tr id="row1883378402141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">applicationUserName</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">用户账户相关联的混淆字符串，唯一标识用户。传递优惠ID场景，可以传递该字段。</td>
</tr>
<tr id="row750573704141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">jwsRepresentation</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">包含购买参数信息的JWS格式签名数据。购买参数，如促销优惠等。详细说明见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/iap-server-subscribe-offer-sign" target="_blank" rel="noopener noreferrer">生成订阅优惠签名购买参数</a>。</td>
</tr>
<tr id="row327052089141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row808092963141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1859455811141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

<a name="table477459582141613"></a>
<table><thead align="left"><tr id="row1361310549141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row899004761141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">purchaseData</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">包含支付结果的JSON字符串，包含的参数请参见<a href="#purchasedata">PurchaseData</a>。</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table654013531141613"></a>
<table><thead align="left"><tr id="row275903792141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1158638795141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row1990011249141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row304297330141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860000</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The operation was canceled by the user.</td>
</tr>
<tr id="row427738381141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row764165727141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row1070380752141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860003</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Invalid product information.</td>
</tr>
<tr id="row1991263645141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row933414277141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row1006820617141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860007</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The app to which the product belongs is not released in a specified location.</td>
</tr>
<tr id="row1422760373141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860051</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Failed to purchase a product because the user already owns the product.</td>
</tr>
<tr id="row811773176141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
<tr id="row971025758141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860056</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user is not allowed to make purchase.</td>
</tr>
<tr id="row1728504877141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860059</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Invalid promotional offer id.</td>
</tr>
<tr id="row915096802141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860060</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Invalid purchase signature.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.createIap({
  // 替换为实际的商品id
  productId: 'product_id',
  productType: 0,
  developerPayload: '',
  reservedInfo: JSON.stringify({ key1: 'value1' }),
  promotionalOfferId: '',
  applicationUserName: '',
  jwsRepresentation: '',
  success(res) {
    console.info('createIap success res = ' + JSON.stringify(res));
  },
  fail(err) {
    console.error('createIap fail err = ' + JSON.stringify(err));
  }
});
```

### has.finishIap<a name="hasfinishiap"></a>

has.finishIap\(Object object\)

应用完成已购商品的发货后，调用此接口确认发货，指明此次购买流程结束。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table1445381619141613"></a>
<table><thead align="left"><tr id="row1945548462141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row237163282141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p366576965141613"><a name="p366576965141613"></a><a name="p366576965141613"></a>需要查询的商品类型。</p>
<p id="p1476555239141613"><a name="p1476555239141613"></a><a name="p1476555239141613"></a>0：消耗型商品</p>
<p id="p1135744334141613"><a name="p1135744334141613"></a><a name="p1135744334141613"></a>1：非消耗型商品</p>
<p id="p143886525141613"><a name="p143886525141613"></a><a name="p143886525141613"></a>2：自动续期订阅商品</p>
<p id="p64999683141613"><a name="p64999683141613"></a><a name="p64999683141613"></a>3：非续期订阅商品</p>
</td>
</tr>
<tr id="row2122448904141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">purchaseToken</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1849888183141613"><a name="p1849888183141613"></a><a name="p1849888183141613"></a>购买订单中返回的购买token。</p>
<p id="p561022219141613"><a name="p561022219141613"></a><a name="p561022219141613"></a>单次购买中与具体购买订单一一对应；订阅购买中与订阅Id一一对应。</p>
<p id="p614482714141613"><a name="p614482714141613"></a><a name="p614482714141613"></a>对应请求<a href="#hascreateiap">has.createIap</a>或<a href="#hasqueryiap">has.queryIap</a>接口返回。</p>
</td>
</tr>
<tr id="row1620841918141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">purchaseOrderId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p220069996141613"><a name="p220069996141613"></a><a name="p220069996141613"></a>购买订单中返回的购买订单ID。</p>
<p id="p1047467721141613"><a name="p1047467721141613"></a><a name="p1047467721141613"></a>对应<a href="#hascreateiap">has.createIap</a>或<a href="#hasqueryiap">has.queryIap</a>接口返回。</p>
</td>
</tr>
<tr id="row2088411612141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row682543530141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row810248727141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table575559486141613"></a>
<table><thead align="left"><tr id="row1463925617141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row833624290141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row670404163141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row32698223141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row309320426141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row478444130141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row1643434314141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row726001374141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row196531859141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860052</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The purchase cannot be finished because the user has not paid for it.</td>
</tr>
<tr id="row1502586866141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860053</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The purchase has been finished and cannot be finished again.</td>
</tr>
<tr id="row1367329298141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.finishIap({
  productType: 0,
  // 替换为实际的purchaseToken
  purchaseToken: '***',
  // 替换为实际的purchaseOrderId
  purchaseOrderId: '***',
  success() {
    console.info('finishIap success ');
  },
  fail(err) {
    console.error('finishIap fail err = ' + JSON.stringify(err));
  }
});
```

### has.queryIap<a name="hasqueryiap"></a>

has.queryIap\(Object object\)

查询用户已订购商品的购买数据，包括消耗型商品和非消耗型商品，一次请求只能查询一种类型的商品。

-   若查询消耗型商品，IAP仅返回用户已购未消耗的购买数据。若有购买数据返回，说明可能存在因某些异常而导致未进行发货的情况，需要应用判断是否已发货，未发货则需要进行补发货处理。

-   若查询非消耗型商品，IAP返回用户所有已订购商品的购买数据。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table1254272042141613"></a>
<table><thead align="left"><tr id="row2099175201141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row570018502141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p832087255141613"><a name="p832087255141613"></a><a name="p832087255141613"></a>需要查询的商品类型。</p>
<p id="p649241805141613"><a name="p649241805141613"></a><a name="p649241805141613"></a>0：消耗型商品</p>
<p id="p117160746141613"><a name="p117160746141613"></a><a name="p117160746141613"></a>1：非消耗型商品</p>
<p id="p1896209159141613"><a name="p1896209159141613"></a><a name="p1896209159141613"></a>2：自动续期订阅商品</p>
<p id="p1351265920141613"><a name="p1351265920141613"></a><a name="p1351265920141613"></a>3：非续期订阅商品</p>
</td>
</tr>
<tr id="row1495726568141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">continuationToken</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p56594840141613"><a name="p56594840141613"></a><a name="p56594840141613"></a>支持分页查询的数据定位标志。</p>
<p id="p583605449141613"><a name="p583605449141613"></a><a name="p583605449141613"></a>第1次查询时可以不传该参数。如果用户拥有的商品数量非常大，当响应中存在continuationToken时，应用必须对当前方法发起另一个调用，并传入本次接收到的continuationToken。如果商品仍未查完，仍需要继续发起调用，直到不再返回continuationToken，表示已经返回全部商品。</p>
</td>
</tr>
<tr id="row1808218767141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">queryType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p727178835141613"><a name="p727178835141613"></a><a name="p727178835141613"></a>查询类型。默认值为1。</p>
<p id="p1993755761141613"><a name="p1993755761141613"></a><a name="p1993755761141613"></a>0：消耗型商品、非消耗型商品或自动续期订阅商品的所有购买记录。</p>
<p id="p1552573753141613"><a name="p1552573753141613"></a><a name="p1552573753141613"></a>1：已购买但未交付的消耗型商品、非消耗型商品或自动续期订阅商品。</p>
<p id="p1880662949141613"><a name="p1880662949141613"></a><a name="p1880662949141613"></a>2：购买的非消耗型商品或当前有效的自动续期订阅商品。</p>
<p id="p1651190742141613"><a name="p1651190742141613"></a><a name="p1651190742141613"></a>在沙盒环境下：</p>
<p id="p762108703141613"><a name="p762108703141613"></a><a name="p762108703141613"></a>productType为1时，只返回已购买未确认发货的非消耗型商品。</p>
<p id="p1110869850141613"><a name="p1110869850141613"></a><a name="p1110869850141613"></a>productType为2时，只返回当前生效的自动续期订阅商品。</p>
</td>
</tr>
<tr id="row1935598600141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1895964361141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row414377610141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

<a name="table1289759856141613"></a>
<table><thead align="left"><tr id="row618292283141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1078418610141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">purchaseDataList</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string[]</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><a href="#purchasedata">PurchaseData</a>字符串的数组。</td>
</tr>
<tr id="row2022774509141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">continuationToken</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p961321321141613"><a name="p961321321141613"></a><a name="p961321321141613"></a>支持分页查询的数据定位标志。</p>
<p id="p2078750596141613"><a name="p2078750596141613"></a><a name="p2078750596141613"></a>如果用户拥有的商品数量非常大，当响应中存在continuationToken时，应用必须对当前方法发起另一个调用，并传入本次接收到的continuationToken。如果商品仍未查完，仍需要继续发起调用，直到不再返回continuationToken，表示已经返回全部商品。</p>
</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table690260911141613"></a>
<table><thead align="left"><tr id="row580000371141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1244169599141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row186090988141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row417477331141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row112363626141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row393549601141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row264715257141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row2022623343141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row1047248485141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.queryIap({
  productType: 0,
  queryType: 1,
  success(res) {
    console.info('queryIap success res = ' + JSON.stringify(res));
  },
  fail(err) {
    console.error('queryIap fail err = ' + JSON.stringify(err));
  }
});
```

### has.queryIapProducts<a name="hasqueryiapproducts"></a>

has.queryIapProducts\(Object object\)

获取在[HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/)上配置的商品的详情信息。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table433043655141613"></a>
<table><thead align="left"><tr id="row606306853141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row224634007141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p320755627141613"><a name="p320755627141613"></a><a name="p320755627141613"></a>需要查询的商品类型。</p>
<p id="p2039498017141613"><a name="p2039498017141613"></a><a name="p2039498017141613"></a>0：消耗型商品</p>
<p id="p430030438141613"><a name="p430030438141613"></a><a name="p430030438141613"></a>1：非消耗型商品</p>
<p id="p1740127562141613"><a name="p1740127562141613"></a><a name="p1740127562141613"></a>2：自动续期订阅商品</p>
<p id="p320015644141613"><a name="p320015644141613"></a><a name="p320015644141613"></a>3：非续期订阅商品</p>
</td>
</tr>
<tr id="row2130871884141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productIds</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string[]</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p640725643141613"><a name="p640725643141613"></a><a name="p640725643141613"></a>待查询商品ID列表。</p>
<p id="p1702429857141613"><a name="p1702429857141613"></a><a name="p1702429857141613"></a>商品ID必须已经在当前应用中创建且唯一。</p>
<p id="p285861364141613"><a name="p285861364141613"></a><a name="p285861364141613"></a>商品ID来源于开发者在<a href="https://developer.huawei.com/consumer/cn/hdc-console#/" target="_blank" rel="noopener noreferrer">HarmonyOS开发者中心</a>中配置商品信息时设置的商品ID，请参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">配置商品信息</a>。</p>
<p id="p121473247141613"><a name="p121473247141613"></a><a name="p121473247141613"></a><strong id="b1338111452141613"><a name="b1338111452141613"></a><a name="b1338111452141613"></a>说明：</strong> 一次查询最多支持200个商品，商品数量较多时建议分批查询。</p>
</td>
</tr>
<tr id="row311553286141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row859874749141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1303533127141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

返回[Product](IAP.md#product)数组。

**fail返回值：**

<a name="table1553937789141613"></a>
<table><thead align="left"><tr id="row910255716141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1023610381141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row107224752141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row1556717067141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row806839816141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row1717468259141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860003</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Invalid product information.</td>
</tr>
<tr id="row1128798529141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row1822446576141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row1608191646141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860007</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The app to which the product belongs is not released in a specified location.</td>
</tr>
<tr id="row1841267587141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row1392040520141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.queryIapProducts({
  productType: 0,
  productIds: ['xxx-1', 'xxx-2'],
  success(res) {
    console.info('queryIapProducts success res = ' + JSON.stringify(res));
  },
  fail(err) {
    console.error('queryIapProducts fail err = ' + JSON.stringify(err));
  }
});
```

### has.isIapSandboxActivated<a name="hasisiapsandboxactivated"></a>

has.isIapSandboxActivated\(Object object\)

检查沙盒测试能力是否生效。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table1531508843141613"></a>
<table><thead align="left"><tr id="row873415648141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1647533080141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1809187877141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row680434235141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

返回boolean，表示沙盒测试能力是否生效。

**fail返回值：**

<a name="table1781224535141613"></a>
<table><thead align="left"><tr id="row1540567031141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row157225868141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row516889430141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row705424976141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row1345338067141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row2081599520141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row2141915710141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row323342012141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row1474087760141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
<tr id="row120322440141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860057</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The app provision type is not debug.</td>
</tr>
<tr id="row734356049141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860058</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not test account.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.isIapSandboxActivated({
  success(res) {
    console.info('isIapSandboxActivated success res = ' + JSON.stringify(res));
  },
  fail(err) {
    console.error('isIapSandboxActivated fail err = ' + JSON.stringify(err));
  }
});
```

### has.showIapManagedSubscriptions<a name="hasshowiapmanagedsubscriptions"></a>

has.showIapManagedSubscriptions\(Object object\)

跳转到订阅页或订阅详情页。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table323407708141613"></a>
<table><thead align="left"><tr id="row742859268141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1690049670141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">uiParameter</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 "><a href="#uiwindowparameter">UIWindowParameter</a></td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">包含界面窗口模式的<a href="#uiwindowparameter">UIWindowParameter</a>对象。</td>
</tr>
<tr id="row25630600141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">groupId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1580152866141613"><a name="p1580152866141613"></a><a name="p1580152866141613"></a>订阅组ID，来源于开发者在<a href="https://developer.huawei.com/consumer/cn/hdc-console#/" target="_blank" rel="noopener noreferrer">HarmonyOS开发者中心</a>中配置管理的订阅组，请参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">新增订阅组</a>。</p>
<p id="p1817651215141613"><a name="p1817651215141613"></a><a name="p1817651215141613"></a><strong id="b557084759141613"><a name="b557084759141613"></a><a name="b557084759141613"></a>说明：</strong></p>
<p id="p1161401607141613"><a name="p1161401607141613"></a><a name="p1161401607141613"></a> - 传递groupId，跳转到订阅详情页。</p>
<p id="p315598447141613"><a name="p315598447141613"></a><a name="p315598447141613"></a> - 不传递groupId，跳转到订阅页。如果用户在应用只有一条订阅数据，此时会跳转到此条订阅的订阅详情页。</p>
</td>
</tr>
<tr id="row414740268141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row292239416141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1936587264141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table1904515528141613"></a>
<table><thead align="left"><tr id="row836856871141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1073895559141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row771201838141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row1917111317141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row1749057638141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row1204664381141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row1289244602141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row561807470141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row1539258645141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.showIapManagedSubscriptions({
  uiParameter: {
    windowScreenMode: 1
  },
  groupId: 'xxx',
  success() {
    console.info('showIapManagedSubscriptions success');
  },
  fail(err) {
    console.error('showIapManagedSubscriptions fail err = ' + JSON.stringify(err));
  }
});
```

### has.requestSubscribeMessage<a name="hasrequestsubscribemessage"></a>

has.requestSubscribeMessage\(Object object\)

订阅消息。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table1854541230141613"></a>
<table><thead align="left"><tr id="row1557579672141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1715363117141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">tmplIds</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Array&lt;string&gt;</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">需要订阅的消息模板的id的集合，一次调用最多可订阅3条消息。</td>
</tr>
<tr id="row595442055141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1371647129141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1821936116141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

<a name="table173071071141613"></a>
<table><thead align="left"><tr id="row1872622895141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row758309230141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">errMsg</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">接口调用成功时errMsg值为'requestSubscribeMessage:ok'。</td>
</tr>
<tr id="row242241862141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">[TEMPLATE_ID:string]</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">[TEMPLATE_ID]是动态的键，即模板id，值包括'accept'、'reject'、'ban'、'filter'。'accept'表示用户同意订阅该条id对应的模板消息，'reject'表示用户拒绝订阅该条id对应的模板消息，'ban'表示已被后台封禁，'filter'表示该模板因为模板标题同名被后台过滤。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.requestSubscribeMessage({
  tmplIds: [''],
  success: (res) => {
    console.info(`requestSubscribeMessage success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`requestSubscribeMessage fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`requestSubscribeMessage complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.startRealNameVerification<a name="hasstartrealnameverification"></a>

has.startRealNameVerification\(Object object\)

提供实名信息验证功能，调用该方法后会拉起实名信息验证授权组件。

**起始版本：**  1.0.10

**依赖关系**：HarmonyOS SDK版本≥5.1.1\(19\) 且 ROM版本 ≥ 5.1.1

**参数：**

参数为Object对象，包括以下字段。

<a name="table612126227141613"></a>
<table><thead align="left"><tr id="row885170354141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1806970449141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">preVerifyId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">预验证ID。获取方式请参考<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/payment-api-common-verification-preverify" target="_blank" rel="noopener noreferrer">实名信息预验证</a>。</td>
</tr>
<tr id="row880748373141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1487680928141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1350375704141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

返回string，代表实名信息验证ID，用于[实名信息验证结果查询](https://developer.huawei.com/consumer/cn/doc/harmonyos-references/payment-api-common-verification-result)。

**fail返回值：**

<a name="table1306174255141613"></a>
<table><thead align="left"><tr id="row315479346141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row324131047141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row681234337141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error. Possible causes: 1. Mandatory parameters are left unspecified; 2. Incorrect parameter types.</td>
</tr>
<tr id="row1659956017141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100000</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application does not have the required capability.</td>
</tr>
<tr id="row1258891833141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user did not accept the agreement.</td>
</tr>
<tr id="row2013089751141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user canceled the operation.</td>
</tr>
<tr id="row150019321141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100003</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The pre-verify ID is invalid.</td>
</tr>
<tr id="row110690119141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The network is unavailable.</td>
</tr>
<tr id="row1878844547141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row1092696982141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100008</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The app ID does not match.</td>
</tr>
<tr id="row525806040141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100009</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user ID does not match.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.startRealNameVerification({
  preVerifyId: 'xxx',
  success: res => {
    console.info(`startRealNameVerification success, res = ${JSON.stringify(res)}`);
  },
  fail: err => {
    console.error(`startRealNameVerification fail, err = ${JSON.stringify(err)}`);
  },
  complete: res => {
    console.info(`startRealNameVerification complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.startRealNameAuth<a name="hasstartrealnameauth"></a>

has.startRealNameAuth\(Object object\)

提供实名信息授权功能，调用该方法后会拉起实名信息授权组件。

**起始版本：**  1.0.10

**依赖关系**：HarmonyOS SDK版本≥5.1.1\(19\) 且 ROM版本 ≥ 5.1.1

**参数：**

参数为Object对象，包括以下字段。

<a name="table1933263143141613"></a>
<table><thead align="left"><tr id="row180142759141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row268656587141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1610280886141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1971714994141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

返回string，代表实名信息授权ID，用于[实名信息授权结果查询](https://developer.huawei.com/consumer/cn/doc/harmonyos-references/payment-api-common-auth-result)。

**fail返回值：**

<a name="table472784457141613"></a>
<table><thead align="left"><tr id="row1823423097141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1034613686141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row1838145729141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error. Possible causes: 1. Mandatory parameters are left unspecified; 2. Incorrect parameter types.</td>
</tr>
<tr id="row1664362669141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100000</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application does not have the required capability.</td>
</tr>
<tr id="row1088693085141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user did not accept the agreement.</td>
</tr>
<tr id="row1960398680141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user canceled the operation.</td>
</tr>
<tr id="row728034993141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The network is unavailable.</td>
</tr>
<tr id="row817427496141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.startRealNameAuth({
  success: res => {
    console.info(`startRealNameAuth success, res = ${JSON.stringify(res)}`);
  },
  fail: err => {
    console.error(`startRealNameAuth fail, err = ${JSON.stringify(err)}`);
  },
  complete: res => {
    console.info(`startRealNameAuth complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.startFaceVerification<a name="hasstartfaceverification"></a>

has.startFaceVerification\(Object object\)

提供人脸核身、实人验证功能，调用该方法后会拉起人脸核身、实人验证组件。

**起始版本：**  1.0.10

**依赖关系**：HarmonyOS SDK版本≥5.1.1\(19\) 且 ROM版本 ≥ 5.1.1

**参数：**

参数为Object对象，包括以下字段。

<a name="table745398151141613"></a>
<table><thead align="left"><tr id="row1583398675141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1887779514141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">preVerifyId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">预验证ID。获取方式请参考<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/payment-api-common-face-verifactaion-preverify" target="_blank" rel="noopener noreferrer">人脸核身实人预验证</a>。</td>
</tr>
<tr id="row680381369141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1558051648141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1893754205141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

返回string，代表验证结果ID，用于[人脸核身实人验证结果查询](https://developer.huawei.com/consumer/cn/doc/harmonyos-references/payment-api-common-face-verifactaion-result)。

**fail返回值：**

<a name="table1994277473141613"></a>
<table><thead align="left"><tr id="row1601832407141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1793013056141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row1059960753141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error. Possible causes: 1. Mandatory parameters are left unspecified; 2. Incorrect parameter types.</td>
</tr>
<tr id="row1797070276141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100000</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application does not have the required capability.</td>
</tr>
<tr id="row1920781607141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user did not accept the agreement.</td>
</tr>
<tr id="row122145739141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user canceled the operation.</td>
</tr>
<tr id="row1378841583141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100003</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The pre-verify ID is invalid.</td>
</tr>
<tr id="row837021725141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The network is unavailable.</td>
</tr>
<tr id="row612004746141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row1693748880141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100006</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The camera permission is not granted.</td>
</tr>
<tr id="row188136239141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100007</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The liveness detection failed.</td>
</tr>
<tr id="row501363131141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100008</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The app ID does not match.</td>
</tr>
<tr id="row1170800767141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1020100009</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user ID does not match.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.startFaceVerification({
  preVerifyId: 'xxx',
  success: res => {
    console.info(`startFaceVerification success, res = ${JSON.stringify(res)}`);
  },
  fail: err => {
    console.error(`startFaceVerification fail, err = ${JSON.stringify(err)}`);
  },
  complete: res => {
    console.info(`startFaceVerification complete, res = ${JSON.stringify(res)}`);
  }
});
```

### has.getPhoneNumber<a name="hasgetphonenumber"></a>

has.getPhoneNumber\(Object object\):void

拉起获取手机号的功能页。使用前请参考[开发前提-获取手机号](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/account-preparations)完成环境配置。在获取到code后，将code传到开发者后台，并在开发者后台调用服务器端接口消费该code来[获取用户级凭证](https://developer.huawei.com/consumer/cn/doc/harmonyos-references/account-api-obtain-user-token)，再通过[获取用户信息](https://developer.huawei.com/consumer/cn/doc/harmonyos-references/account-api-get-user-info-get-phone)接口，来获取用户手机号。每个code有效期为5分钟，且只能消费一次。code即是获取用户级凭证接口中需要的授权码（Authorization Code）。

**起始版本：**  1.0.12

**参数：**

参数为Object对象，包括以下字段。

<a name="table1070355651141613"></a>
<table><thead align="left"><tr id="row554292366141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1966115262141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1274757758141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1047375455141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值**：

<a name="table1303059449141613"></a>
<table><thead align="left"><tr id="row1150569034141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row389058588141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">code</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">临时登录凭据。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.getPhoneNumber({
  success: (res) => {
    console.info(`getPhoneNumber success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`getPhoneNumber fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`getPhoneNumber complete, res = ${JSON.stringify(res)}`);
  }
});
```

体验示意图如下：

![](figures/zh-cn_image_0000002518226162.png)

### has.getAvatarInfo<a name="hasgetavatarinfo"></a>

has.getAvatarInfo\(Object object\): void

拉起获取用户头像的功能页。使用前请参考[配置Client-id](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/account-client-id)。

**起始版本：**  1.0.12

**参数：**

参数为Object对象，包括以下字段。

<a name="table706168296141613"></a>
<table><thead align="left"><tr id="row933668293141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1153002999141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1247182742141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row710425489141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值**：

<a name="table964008753141613"></a>
<table><thead align="left"><tr id="row1019110726141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1448803268141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">avatarUri</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">用户头像本地文件路径。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.getAvatarInfo({
  success: (res) => {
    console.info(`getAvatarInfo success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`getAvatarInfo fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`getAvatarInfo complete, res = ${JSON.stringify(res)}`);
  }
});
```

体验示意图如下：

![](figures/zh-cn_image_0000002549865935.png)

### has.getInvoiceTitle<a name="hasgetinvoicetitle"></a>

has.getInvoiceTitle\(Object object\): void

拉起获取发票抬头的功能页。使用前请参考[配置Client-id](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/account-client-id)。

**起始版本：**  1.0.12

**参数：**

参数为Object对象，包括以下字段。

<a name="table673348604141613"></a>
<table><thead align="left"><tr id="row524463841141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1004062761141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1759684440141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1683715271141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值**：

<a name="table1307674604141613"></a>
<table><thead align="left"><tr id="row1502725466141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1333914846141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">发票抬头类型。</td>
</tr>
<tr id="row907560780141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">title</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">发票抬头名称。</td>
</tr>
<tr id="row446478052141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">taxNumber</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">纳税人识别号。</td>
</tr>
<tr id="row2002551207141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">companyAddress</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">公司地址。</td>
</tr>
<tr id="row1519319609141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">telephone</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">公司电话。</td>
</tr>
<tr id="row662199144141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">bankName</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">公司银行名称。</td>
</tr>
<tr id="row1022768455141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">bankAccount</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">公司银行账户。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.getInvoiceTitle({
  success: (res) => {
    console.info(`getInvoiceTitle success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`getInvoiceTitle fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`getInvoiceTitle complete, res = ${JSON.stringify(res)}`);
  }
});
```

体验示意图如下：

![](figures/zh-cn_image_0000002549745937.png)

### has.getDeliveryAddress<a name="hasgetdeliveryaddress"></a>

has.getDeliveryAddress\(Object object\): void

拉起获取收货地址的功能页。使用前请参考[配置Client-id](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/account-client-id)。

**起始版本：**  1.0.12

**参数：**

参数为Object对象，包括以下字段。

<a name="table550511544141613"></a>
<table><thead align="left"><tr id="row151820964141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row2002326202141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row536577021141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row48851772141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值**：

<a name="table1014056191141613"></a>
<table><thead align="left"><tr id="row1101615045141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row99894054141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">userName</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">收货人姓名。</td>
</tr>
<tr id="row2122917190141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">telNumber</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">收货人手机号。</td>
</tr>
<tr id="row265317284141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">postalCode</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">邮政编码。</td>
</tr>
<tr id="row395348946141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">nationalCode</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">国家码。</td>
</tr>
<tr id="row1083694269141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">provinceName</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">省份名称。</td>
</tr>
<tr id="row1941027048141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">cityName</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">城市名称。</td>
</tr>
<tr id="row1788987055141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">countyName</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">地区名称。</td>
</tr>
<tr id="row1920391983141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">streetName</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">街道名称。</td>
</tr>
<tr id="row1645113380141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">detailInfo</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">详细地址。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.getDeliveryAddress({
  success: (res) => {
    console.info(`getDeliveryAddress success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`getDeliveryAddress fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`getDeliveryAddress complete, res = ${JSON.stringify(res)}`);
  }
});
```

体验示意图如下：

![](figures/zh-cn_image_0000002518386086.png)

### has.getServiceSubscription<a name="hasgetservicesubscription"></a>

has.getServiceSubscription\(Object object\): void

拉起订阅服务的功能页。使用前请参考[开通推送服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/push-config-setting#section13206419341)、[选用订阅模板](https://developer.huawei.com/consumer/cn/doc/atomic-guides/push-as-service-noti#section10491045195915)。

**起始版本：**  1.0.12

**参数：**

参数为Object对象，包括以下字段。

<a name="table1443930236141613"></a>
<table><thead align="left"><tr id="row947293105141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1864974431141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">tmplIds</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Array&lt;string&gt;</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">需要订阅的消息模板的id的集合，一次调用最多可订阅3条消息。</td>
</tr>
<tr id="row817160854141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row248663617141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1212942733141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值**：

<a name="table1336336506141613"></a>
<table><thead align="left"><tr id="row1718735782141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row882848762141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">errMsg</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">调用结果信息，调用成功返回'requestSubscribeMessage:ok'。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.getServiceSubscription({
  tmplIds: [''],
  success: (res) => {
    console.info(`getServiceSubscription success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.error(`getServiceSubscription fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.info(`getServiceSubscription complete, res = ${JSON.stringify(res)}`);
  }
});
```

体验示意图如下：

![](figures/zh-cn_image_0000002518226164.png)

### PurchaseData<a name="purchasedata"></a>

包含jws格式的订单信息、订阅状态信息。

**起始版本：**  1.0.10

<a name="table1846335806141613"></a>
<table><thead align="left"><tr id="row24537414141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1236882411141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1250859100141613"><a name="p1250859100141613"></a><a name="p1250859100141613"></a>商品类型。</p>
<p id="p1337997298141613"><a name="p1337997298141613"></a><a name="p1337997298141613"></a>0：消耗型商品</p>
<p id="p377216668141613"><a name="p377216668141613"></a><a name="p377216668141613"></a>1：非消耗型商品</p>
<p id="p1479251947141613"><a name="p1479251947141613"></a><a name="p1479251947141613"></a>2：自动续期订阅商品</p>
<p id="p2013264293141613"><a name="p2013264293141613"></a><a name="p2013264293141613"></a>3：非续期订阅商品</p>
</td>
</tr>
<tr id="row928706143141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">jwsPurchaseOrder</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">包含订单信息的JWS格式数据。可参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/iap-verifying-signature" target="_blank" rel="noopener noreferrer">对返回结果验签</a>解码验签获取相关购买数据的JSON字符串，其包含的参数请参见<a href="#purchaseorderpayload">PurchaseOrderPayload</a>。</td>
</tr>
<tr id="row2053718506141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">jwsSubscriptionStatus</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">包含订阅状态信息的JWS格式数据。可参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/iap-verifying-signature" target="_blank" rel="noopener noreferrer">对返回结果验签</a>解码验签获取相关订阅状态信息的JSON字符串。</td>
</tr>
</tbody>
</table>

### PurchaseOrderPayload<a name="purchaseorderpayload"></a>

订单信息模型，支持消耗型商品、非消耗型商品和自动续期订阅商品。

**起始版本：**  1.0.10

<a name="table1596067422141613"></a>
<table><thead align="left"><tr id="row1762842604141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1105809733141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">environment</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p96397101141613"><a name="p96397101141613"></a><a name="p96397101141613"></a>环境类型。</p>
<p id="p1142352126141613"><a name="p1142352126141613"></a><a name="p1142352126141613"></a>- NORMAL：生产环境</p>
<p id="p1308024253141613"><a name="p1308024253141613"></a><a name="p1308024253141613"></a>- SANDBOX：沙盒环境</p>
</td>
</tr>
<tr id="row227413553141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseOrderId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">具体一笔订单中对应的购买订单号ID。</td>
</tr>
<tr id="row716510630141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseToken</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">购买token，在购买消耗型/非消耗型商品场景中与具体购买订单一一对应，在自动续期订阅商品场景中与订阅ID一一对应。</td>
</tr>
<tr id="row1235477271141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">applicationId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">应用ID。</td>
</tr>
<tr id="row115107504141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">productId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品ID。</td>
</tr>
<tr id="row537133053141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1103823173141613"><a name="p1103823173141613"></a><a name="p1103823173141613"></a>商品类型。具体取值如下：</p>
<p id="p2228107141613"><a name="p2228107141613"></a><a name="p2228107141613"></a>0：消耗型商品</p>
<p id="p2021884038141613"><a name="p2021884038141613"></a><a name="p2021884038141613"></a>1：非消耗型商品</p>
<p id="p1319141987141613"><a name="p1319141987141613"></a><a name="p1319141987141613"></a>2：自动续期订阅商品</p>
<p id="p268710832141613"><a name="p268710832141613"></a><a name="p268710832141613"></a>3：非续期订阅商品</p>
</td>
</tr>
<tr id="row215615764141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p799184063141613"><a name="p799184063141613"></a><a name="p799184063141613"></a>购买时间，UTC时间戳，以毫秒为单位。</p>
<p id="p1909443063141613"><a name="p1909443063141613"></a><a name="p1909443063141613"></a>如果没有完成购买，则没有值。</p>
</td>
</tr>
<tr id="row2138142707141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">finishStatus</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1572439386141613"><a name="p1572439386141613"></a><a name="p1572439386141613"></a>发货状态。具体取值如下：</p>
<p id="p822489846141613"><a name="p822489846141613"></a><a name="p822489846141613"></a>1：已发货</p>
<p id="p1515060503141613"><a name="p1515060503141613"></a><a name="p1515060503141613"></a>2：未发货</p>
</td>
</tr>
<tr id="row1507163178141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">needFinish</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p643555029141613"><a name="p643555029141613"></a><a name="p643555029141613"></a>是否需要确认发货，完成购买。具体取值如下：</p>
<p id="p1838900155141613"><a name="p1838900155141613"></a><a name="p1838900155141613"></a>- true：必须确认发货，完成购买</p>
<p id="p408460941141613"><a name="p408460941141613"></a><a name="p408460941141613"></a>- false：可选确认发货，完成购买</p>
</td>
</tr>
<tr id="row50879448141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">price</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">价格，单位：分。</td>
</tr>
<tr id="row544881587141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">currency</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">币种，请参见<a href="https://www.iso.org/iso-4217-currency-codes.html" target="_blank" rel="noopener noreferrer">ISO 4217</a>标准。例如CNY、USD、MYR。</td>
</tr>
<tr id="row900660739141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">developerPayload</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商户侧保留信息，由开发者在调用支付接口时传入。</td>
</tr>
<tr id="row1517062719141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseOrderRevocationReasonCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1046351151141613"><a name="p1046351151141613"></a><a name="p1046351151141613"></a>购买订单撤销原因。</p>
<p id="p1342358520141613"><a name="p1342358520141613"></a><a name="p1342358520141613"></a>0：其他</p>
<p id="p1460010953141613"><a name="p1460010953141613"></a><a name="p1460010953141613"></a>1：用户遇到问题退款</p>
</td>
</tr>
<tr id="row928904909141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">revocationTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">购买订单撤销时间，UTC时间戳，以毫秒为单位。</td>
</tr>
<tr id="row203762504141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerTypeCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p162293528141613"><a name="p162293528141613"></a><a name="p162293528141613"></a>优惠类型。</p>
<p id="p436152024141613"><a name="p436152024141613"></a><a name="p436152024141613"></a>1：推介促销</p>
<p id="p1305811563141613"><a name="p1305811563141613"></a><a name="p1305811563141613"></a>2：优惠促销</p>
</td>
</tr>
<tr id="row80847238141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">优惠ID。</td>
</tr>
<tr id="row310617918141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">countryCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">国家/地区码，用于区分国家/地区信息，请参见<a href="https://www.iso.org/iso-3166-country-codes.html" target="_blank" rel="noopener noreferrer">ISO 3166</a>标准。</td>
</tr>
<tr id="row982310954141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">signedTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">签名时间，UTC时间戳，以毫秒为单位。</td>
</tr>
</tbody>
</table>

### SubGroupStatusPayload<a name="subgroupstatuspayload"></a>

订阅组相关的订阅状态信息。

**起始版本：**  1.0.10

<a name="table1758342588141613"></a>
<table><thead align="left"><tr id="row1115893263141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row395762993141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">environment</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p814561702141613"><a name="p814561702141613"></a><a name="p814561702141613"></a>环境类型。</p>
<p id="p1581269903141613"><a name="p1581269903141613"></a><a name="p1581269903141613"></a>- NORMAL：生产环境</p>
<p id="p1063221281141613"><a name="p1063221281141613"></a><a name="p1063221281141613"></a>- SANDBOX：沙盒环境</p>
</td>
</tr>
<tr id="row332384966141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">applicationId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">应用ID。</td>
</tr>
<tr id="row1687651482141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">packageName</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">应用包名。</td>
</tr>
<tr id="row1487935180141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subGroupId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅组ID。</td>
</tr>
<tr id="row148554271141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">lastSubscriptionStatus</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅组中最后生效的订阅状态<a href="#subscriptionstatus">SubscriptionStatus</a>，比如A切换B，B切换C，此处是C的订阅状态。</td>
</tr>
<tr id="row1351218472141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">historySubscriptionStatusList</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅组最近生效的历史订阅状态<a href="#subscriptionstatus">SubscriptionStatus</a>的列表，比如A切换B，B切换C，这里包含C，B，A三个订阅状态信息。</td>
</tr>
</tbody>
</table>

### SubscriptionStatus<a name="subscriptionstatus"></a>

订阅状态信息。

**起始版本：**  1.0.10

<a name="table1117652214141613"></a>
<table><thead align="left"><tr id="row1502064344141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row371051290141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subGroupGenerationId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p228556281141613"><a name="p228556281141613"></a><a name="p228556281141613"></a>订阅组的代ID。</p>
<p id="p106892278141613"><a name="p106892278141613"></a><a name="p106892278141613"></a>- 用户切换订阅商品时，此ID不会改变。</p>
<p id="p1590550551141613"><a name="p1590550551141613"></a><a name="p1590550551141613"></a>- 订阅失效且超出<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-subscription-functions#section1656191811315" target="_blank" rel="noopener noreferrer">保留期</a>后，用户重新购买商品时，此ID会改变。</p>
</td>
</tr>
<tr id="row1289545454141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subscriptionId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1747211299141613"><a name="p1747211299141613"></a><a name="p1747211299141613"></a>商品的订阅ID。以下场景，此ID会发生改变：</p>
<p id="p941177147141613"><a name="p941177147141613"></a><a name="p941177147141613"></a>- 用户切换订阅商品时。</p>
<p id="p1996877571141613"><a name="p1996877571141613"></a><a name="p1996877571141613"></a>- 订阅失效且超出<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-subscription-functions#section1656191811315" target="_blank" rel="noopener noreferrer">保留期</a>后，用户重新购买商品时。</p>
</td>
</tr>
<tr id="row656179233141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseToken</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">购买token，在购买消耗型/非消耗型商品场景中与具体购买订单一一对应，在订阅型商品场景中与订阅ID一一对应。</td>
</tr>
<tr id="row639534035141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">status</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1025174589141613"><a name="p1025174589141613"></a><a name="p1025174589141613"></a>订阅状态。</p>
<p id="p1462397965141613"><a name="p1462397965141613"></a><a name="p1462397965141613"></a>1：生效中</p>
<p id="p413594838141613"><a name="p413594838141613"></a><a name="p413594838141613"></a>2：已到期</p>
<p id="p255529116141613"><a name="p255529116141613"></a><a name="p255529116141613"></a>3：尝试扣费</p>
<p id="p1849727664141613"><a name="p1849727664141613"></a><a name="p1849727664141613"></a>5：撤销</p>
</td>
</tr>
<tr id="row402902149141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">expiresTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">自动续期订阅商品的过期时间，UTC时间戳，以毫秒为单位。</td>
</tr>
<tr id="row1267536788141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">lastPurchaseOrder</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当前订阅最新的一笔购买订单。购买订单包含的参数请参见<a href="#purchaseorderpayload">PurchaseOrderPayload</a>。</td>
</tr>
<tr id="row1941729921141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">recentPurchaseOrderList</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当前订阅最新的购买订单列表，包含续期、折算等产生的购买订单。购买订单包含的参数请参见<a href="#purchaseorderpayload">PurchaseOrderPayload</a>。</td>
</tr>
<tr id="row2027074671141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">renewalInfo</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当前订阅最新的未来扣费计划，包含的参数请参见<a href="#subrenewalinfo">SubRenewalInfo</a>。</td>
</tr>
</tbody>
</table>

### SubRenewalInfo<a name="subrenewalinfo"></a>

订阅的扣费计划信息。

**起始版本：**  1.0.10

<a name="table1074753570141613"></a>
<table><thead align="left"><tr id="row799310201141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row276639273141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">environment</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p206134062141613"><a name="p206134062141613"></a><a name="p206134062141613"></a>环境类型。</p>
<p id="p225796217141613"><a name="p225796217141613"></a><a name="p225796217141613"></a>- NORMAL：生产环境</p>
<p id="p1339400065141613"><a name="p1339400065141613"></a><a name="p1339400065141613"></a>- SANDBOX：沙盒环境</p>
</td>
</tr>
<tr id="row1045342094141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subGroupGenerationId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1572207096141613"><a name="p1572207096141613"></a><a name="p1572207096141613"></a>订阅组的代ID。</p>
<p id="p1586063471141613"><a name="p1586063471141613"></a><a name="p1586063471141613"></a>- 用户切换订阅商品时，此ID不会改变。</p>
<p id="p1478614555141613"><a name="p1478614555141613"></a><a name="p1478614555141613"></a>- 订阅失效且超出<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-subscription-functions#section1656191811315" target="_blank" rel="noopener noreferrer">保留期</a>后，用户重新购买商品时，此ID会改变。</p>
</td>
</tr>
<tr id="row1275141140141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">nextRenewPeriodProductId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">下一个计费周期续订的商品ID。</td>
</tr>
<tr id="row679285588141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">productId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当前生效的商品ID。</td>
</tr>
<tr id="row1365394233141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">autoRenewStatusCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p2139825872141613"><a name="p2139825872141613"></a><a name="p2139825872141613"></a>自动续期状态。</p>
<p id="p1624552520141613"><a name="p1624552520141613"></a><a name="p1624552520141613"></a>0：关闭</p>
<p id="p1211565355141613"><a name="p1211565355141613"></a><a name="p1211565355141613"></a>1：打开</p>
</td>
</tr>
<tr id="row14527089141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">hasInBillingRetryPeriod</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1433746502141613"><a name="p1433746502141613"></a><a name="p1433746502141613"></a>系统是否还在尝试扣费。</p>
<p id="p2134744526141613"><a name="p2134744526141613"></a><a name="p2134744526141613"></a>- true：是</p>
<p id="p507886982141613"><a name="p507886982141613"></a><a name="p507886982141613"></a>- false：否</p>
</td>
</tr>
<tr id="row1596873738141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">priceIncreaseStatusCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1009128128141613"><a name="p1009128128141613"></a><a name="p1009128128141613"></a>目前涨价状态码。</p>
<p id="p1082315415141613"><a name="p1082315415141613"></a><a name="p1082315415141613"></a>1：用户暂未同意涨价</p>
<p id="p273278838141613"><a name="p273278838141613"></a><a name="p273278838141613"></a>2：用户已同意涨价</p>
</td>
</tr>
<tr id="row1581849293141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerTypeCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p234832768141613"><a name="p234832768141613"></a><a name="p234832768141613"></a>优惠类型。</p>
<p id="p1604319472141613"><a name="p1604319472141613"></a><a name="p1604319472141613"></a>1：推介促销</p>
<p id="p1513731389141613"><a name="p1513731389141613"></a><a name="p1513731389141613"></a>2：优惠促销</p>
</td>
</tr>
<tr id="row2094588803141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">优惠ID。</td>
</tr>
<tr id="row1582876412141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">renewalPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">下期续费价格，取消订阅场景下不返回，单位：分。</td>
</tr>
<tr id="row1672068018141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">currency</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">币种，请参见<a href="https://www.iso.org/iso-4217-currency-codes.html" target="_blank" rel="noopener noreferrer">ISO 4217</a>标准。例如CNY、USD、MYR。</td>
</tr>
<tr id="row1137852285141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">renewalTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">续期时间，UTC时间戳，以毫秒为单位。</td>
</tr>
<tr id="row19823234141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">expirationIntent</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p376163511141613"><a name="p376163511141613"></a><a name="p376163511141613"></a>订阅续期失败的原因。</p>
<p id="p806526714141613"><a name="p806526714141613"></a><a name="p806526714141613"></a>1：用户取消</p>
<p id="p1357015596141613"><a name="p1357015596141613"></a><a name="p1357015596141613"></a>2：商品无效</p>
<p id="p937700340141613"><a name="p937700340141613"></a><a name="p937700340141613"></a>3：签约无效</p>
<p id="p1285023218141613"><a name="p1285023218141613"></a><a name="p1285023218141613"></a>4：扣费异常</p>
<p id="p1697727594141613"><a name="p1697727594141613"></a><a name="p1697727594141613"></a>5：用户不同意涨价</p>
<p id="p599891071141613"><a name="p599891071141613"></a><a name="p599891071141613"></a>6：未知</p>
</td>
</tr>
</tbody>
</table>

### UIWindowParameter<a name="uiwindowparameter"></a>

界面窗口参数。

**起始版本：**  1.0.10

<a name="table2057914202141613"></a>
<table><thead align="left"><tr id="row495688972141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row513508233141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">windowScreenMode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p224813790141613"><a name="p224813790141613"></a><a name="p224813790141613"></a>界面窗口模式。</p>
<p id="p785310795141613"><a name="p785310795141613"></a><a name="p785310795141613"></a>1：界面窗口弹窗模式</p>
<p id="p299095809141613"><a name="p299095809141613"></a><a name="p299095809141613"></a>2：界面窗口全屏模式</p>
</td>
</tr>
</tbody>
</table>

### Product<a name="product"></a>

包含单个商品详细信息。

**起始版本：**  1.0.10

<a name="table216695825141613"></a>
<table><thead align="left"><tr id="row1291198717141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row777263193141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">id</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品ID。</td>
</tr>
<tr id="row901383169141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p723538135141613"><a name="p723538135141613"></a><a name="p723538135141613"></a>商品类型。</p>
<p id="p1725059926141613"><a name="p1725059926141613"></a><a name="p1725059926141613"></a>0：消耗型商品</p>
<p id="p473694252141613"><a name="p473694252141613"></a><a name="p473694252141613"></a>1：非消耗型商品</p>
<p id="p1582987185141613"><a name="p1582987185141613"></a><a name="p1582987185141613"></a>2：自动续期订阅商品</p>
<p id="p230861139141613"><a name="p230861139141613"></a><a name="p230861139141613"></a>3：非续期订阅商品</p>
</td>
</tr>
<tr id="row471369562141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">name</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p567473850141613"><a name="p567473850141613"></a><a name="p567473850141613"></a>商品名称，为配置商品信息时配置的名称。</p>
<p id="p1380732408141613"><a name="p1380732408141613"></a><a name="p1380732408141613"></a>用于显示在应用内支付收银台。</p>
</td>
</tr>
<tr id="row1835186980141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">description</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品描述，即配置商品信息时配置的描述信息。</td>
</tr>
<tr id="row1712026028141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">price</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1217173992141613"><a name="p1217173992141613"></a><a name="p1217173992141613"></a>商品的展示价格，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p269062884141613"><a name="p269062884141613"></a><a name="p269062884141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
<p id="p101596478141613"><a name="p101596478141613"></a><a name="p101596478141613"></a>此价格含税。</p>
<p id="p645015804141613"><a name="p645015804141613"></a><a name="p645015804141613"></a>- 当商品为消耗型/非消耗型商品时，若<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段为商品的促销价格，未设置则为商品原价。</p>
<p id="p220175215141613"><a name="p220175215141613"></a><a name="p220175215141613"></a>- 当商品为自动续期订阅商品时，该字段为商品的原价。</p>
<p id="p1594802861141613"><a name="p1594802861141613"></a><a name="p1594802861141613"></a><strong id="b1834377968141613"><a name="b1834377968141613"></a><a name="b1834377968141613"></a>说明：</strong> 该字段已废弃，建议使用localPrice替代。</p>
</td>
</tr>
<tr id="row1943649404141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">localPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p315031807141613"><a name="p315031807141613"></a><a name="p315031807141613"></a>商品的展示价格，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p1958836865141613"><a name="p1958836865141613"></a><a name="p1958836865141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
<p id="p1417586827141613"><a name="p1417586827141613"></a><a name="p1417586827141613"></a>此价格含税。</p>
<p id="p2040018976141613"><a name="p2040018976141613"></a><a name="p2040018976141613"></a>- 当商品为消耗型/非消耗型商品时，若<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段为商品的促销价格，未设置则为商品原价。</p>
<p id="p1373404022141613"><a name="p1373404022141613"></a><a name="p1373404022141613"></a>- 当商品为自动续期订阅商品时，该字段为商品的原价。</p>
</td>
</tr>
<tr id="row1653605547141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">microPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p863081912141613"><a name="p863081912141613"></a><a name="p863081912141613"></a>商品实际价格乘以1,000,000后的微单位价格。</p>
<p id="p1334920982141613"><a name="p1334920982141613"></a><a name="p1334920982141613"></a>例如某个商品实际价格是1.99美元，则该商品对应的微单位价格为：1.99*1000000=1990000。</p>
<p id="p547770364141613"><a name="p547770364141613"></a><a name="p547770364141613"></a>- 当商品为消耗型/非消耗型商品或者非续期订阅商品，若<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段为商品微单位促销价格，未设置则为商品微单位原价。</p>
<p id="p882111818141613"><a name="p882111818141613"></a><a name="p882111818141613"></a>- 当商品为自动续期订阅商品时，该字段为商品微单位原价。</p>
</td>
</tr>
<tr id="row1583566486141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">originalLocalPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1768516017141613"><a name="p1768516017141613"></a><a name="p1768516017141613"></a>商品的原价，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p1620850549141613"><a name="p1620850549141613"></a><a name="p1620850549141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
<p id="p371258881141613"><a name="p371258881141613"></a><a name="p371258881141613"></a>此价格含税。</p>
<p id="p1846391772141613"><a name="p1846391772141613"></a><a name="p1846391772141613"></a>- 当商品为消耗型/非消耗型商品或者非续期订阅商品，无论是否<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段均为商品原价。</p>
<p id="p613146092141613"><a name="p613146092141613"></a><a name="p613146092141613"></a>- 当商品为自动续期订阅商品时，无此字段返回，开发者无需关注。</p>
</td>
</tr>
<tr id="row1202092435141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">originalMicroPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1729022925141613"><a name="p1729022925141613"></a><a name="p1729022925141613"></a>商品原价的微单位价格。</p>
<p id="p1915903595141613"><a name="p1915903595141613"></a><a name="p1915903595141613"></a>商品原价乘以1,000,000后的微单位价格。</p>
<p id="p1907213609141613"><a name="p1907213609141613"></a><a name="p1907213609141613"></a>例如某个商品原价是1.99美元，则该商品对应的微单位价格为：1.99*1000000=1990000。</p>
<p id="p1589804933141613"><a name="p1589804933141613"></a><a name="p1589804933141613"></a>- 当商品为消耗型/非消耗型商品或者非续期订阅商品，无论是否<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段均为商品微单位原价。</p>
<p id="p476084568141613"><a name="p476084568141613"></a><a name="p476084568141613"></a>- 当商品为自动续期订阅商品时，无此字段返回，开发者无需关注。</p>
</td>
</tr>
<tr id="row1072328499141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">currency</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">用于支付该商品的币种，例如CNY。</td>
</tr>
<tr id="row1096522471141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">status</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p272189164141613"><a name="p272189164141613"></a><a name="p272189164141613"></a>商品状态。</p>
<p id="p1023120376141613"><a name="p1023120376141613"></a><a name="p1023120376141613"></a>0：有效状态</p>
<p id="p303750914141613"><a name="p303750914141613"></a><a name="p303750914141613"></a>1：取消状态，即删除。此状态的商品不可续订，也不可订阅</p>
<p id="p468873388141613"><a name="p468873388141613"></a><a name="p468873388141613"></a>3：下线状态，不能订阅，但老用户仍可续订</p>
</td>
</tr>
<tr id="row1616057382141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subscriptionInfo</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 "><a href="IAP.md#subscriptioninfo">SubscriptionInfo</a></td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">自动续期订阅商品相关的信息。</td>
</tr>
<tr id="row1652819097141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">promotionalOffers</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 "><a href="IAP.md#promotionaloffer">PromotionalOffer</a>[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅商品支持的优惠信息列表。</td>
</tr>
<tr id="row1949425296141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">jsonRepresentation</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品详细信息的原始JSON字符串。</td>
</tr>
</tbody>
</table>

### SubscriptionInfo<a name="subscriptioninfo"></a>

订阅信息。

**起始版本：**  1.0.10

<a name="table211298895141613"></a>
<table><thead align="left"><tr id="row1892981236141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row923420862141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodUnit</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p435941468141613"><a name="p435941468141613"></a><a name="p435941468141613"></a>订阅周期单位。</p>
<p id="p512185822141613"><a name="p512185822141613"></a><a name="p512185822141613"></a>0：天</p>
<p id="p1250909774141613"><a name="p1250909774141613"></a><a name="p1250909774141613"></a>1：周</p>
<p id="p2122841958141613"><a name="p2122841958141613"></a><a name="p2122841958141613"></a>2：月</p>
<p id="p1128476469141613"><a name="p1128476469141613"></a><a name="p1128476469141613"></a>3：年</p>
<p id="p197086704141613"><a name="p197086704141613"></a><a name="p197086704141613"></a>4：分（预留参数，暂未支持）</p>
</td>
</tr>
<tr id="row1363197239141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodCount</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅周期数量。</td>
</tr>
<tr id="row309605365141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">groupId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅组ID。</td>
</tr>
<tr id="row1974147851141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">groupLevel</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品等级。</td>
</tr>
<tr id="row1689131696141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">hasEligibilityForIntroOffer</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p988579760141613"><a name="p988579760141613"></a><a name="p988579760141613"></a>用户是否享受过同组订阅的促销。取值如下：</p>
<p id="p199599065141613"><a name="p199599065141613"></a><a name="p199599065141613"></a>- true：已享受过</p>
<p id="p1637777022141613"><a name="p1637777022141613"></a><a name="p1637777022141613"></a>- false：未享受过</p>
<p id="p1867984587141613"><a name="p1867984587141613"></a><a name="p1867984587141613"></a>- 其他：未获取到状态</p>
</td>
</tr>
<tr id="row1341309996141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">introductoryOffer</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 "><a href="IAP.md#subscriptionoffer">SubscriptionOffer</a></td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">促销信息</td>
</tr>
</tbody>
</table>

### SubscriptionOffer<a name="subscriptionoffer"></a>

促销信息。

**起始版本：**  1.0.10

<a name="table1843226824141613"></a>
<table><thead align="left"><tr id="row479839488141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1777122143141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">paymentMode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p756090391141613"><a name="p756090391141613"></a><a name="p756090391141613"></a>促销的付费方式。</p>
<p id="p311468494141613"><a name="p311468494141613"></a><a name="p311468494141613"></a>1：免费试用</p>
<p id="p42642400141613"><a name="p42642400141613"></a><a name="p42642400141613"></a>2：随用随付</p>
<p id="p1208646668141613"><a name="p1208646668141613"></a><a name="p1208646668141613"></a>3：提前支付</p>
</td>
</tr>
<tr id="row1238758212141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodUnit</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1854366518141613"><a name="p1854366518141613"></a><a name="p1854366518141613"></a>订阅周期单位。</p>
<p id="p874097428141613"><a name="p874097428141613"></a><a name="p874097428141613"></a>0：天</p>
<p id="p1636916362141613"><a name="p1636916362141613"></a><a name="p1636916362141613"></a>1：周</p>
<p id="p1443353925141613"><a name="p1443353925141613"></a><a name="p1443353925141613"></a>2：月</p>
<p id="p1494803072141613"><a name="p1494803072141613"></a><a name="p1494803072141613"></a>3：年</p>
<p id="p1659121680141613"><a name="p1659121680141613"></a><a name="p1659121680141613"></a>4：分（预留参数，暂未支持）</p>
</td>
</tr>
<tr id="row2048663380141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodCount</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">促销期数。</td>
</tr>
<tr id="row1993038170141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">localPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1073138811141613"><a name="p1073138811141613"></a><a name="p1073138811141613"></a>促销价格，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p830988959141613"><a name="p830988959141613"></a><a name="p830988959141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
</td>
</tr>
<tr id="row548404772141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">microPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p926053113141613"><a name="p926053113141613"></a><a name="p926053113141613"></a>促销价格的微单位价格。</p>
<p id="p311665229141613"><a name="p311665229141613"></a><a name="p311665229141613"></a>促销价格乘以1,000,000后的微单位价格。</p>
</td>
</tr>
<tr id="row1513581663141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerType</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p185873867141613"><a name="p185873867141613"></a><a name="p185873867141613"></a>促销类型。</p>
<p id="p1041995615141613"><a name="p1041995615141613"></a><a name="p1041995615141613"></a>0：推介促销</p>
<p id="p145972679141613"><a name="p145972679141613"></a><a name="p145972679141613"></a>1：优惠促销</p>
</td>
</tr>
</tbody>
</table>

### PromotionalOffer<a name="promotionaloffer"></a>

订阅商品支持的自定义优惠信息。

**起始版本：**  1.0.10

<a name="table43164219141613"></a>
<table><thead align="left"><tr id="row471245598141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1667467108141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">优惠ID。</td>
</tr>
<tr id="row450067376141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">paymentMode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p89749817141613"><a name="p89749817141613"></a><a name="p89749817141613"></a>促销的付费方式。</p>
<p id="p1631854325141613"><a name="p1631854325141613"></a><a name="p1631854325141613"></a>1：免费试用</p>
<p id="p739195876141613"><a name="p739195876141613"></a><a name="p739195876141613"></a>2：随用随付</p>
<p id="p54593850141613"><a name="p54593850141613"></a><a name="p54593850141613"></a>3：提前支付</p>
</td>
</tr>
<tr id="row1011751300141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodUnit</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p977453762141613"><a name="p977453762141613"></a><a name="p977453762141613"></a>订阅周期单位。</p>
<p id="p803703145141613"><a name="p803703145141613"></a><a name="p803703145141613"></a>0：天</p>
<p id="p2070162263141613"><a name="p2070162263141613"></a><a name="p2070162263141613"></a>1：周</p>
<p id="p262615416141613"><a name="p262615416141613"></a><a name="p262615416141613"></a>2：月</p>
<p id="p1741728989141613"><a name="p1741728989141613"></a><a name="p1741728989141613"></a>3：年</p>
<p id="p267800455141613"><a name="p267800455141613"></a><a name="p267800455141613"></a>4：分（预留参数，暂未支持）</p>
</td>
</tr>
<tr id="row1883165180141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodCount</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅周期数量。</td>
</tr>
<tr id="row524095420141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">localPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1873542507141613"><a name="p1873542507141613"></a><a name="p1873542507141613"></a>显示的优惠商品价格，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p1299208645141613"><a name="p1299208645141613"></a><a name="p1299208645141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
</td>
</tr>
<tr id="row455029897141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">microPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">显示的优惠商品实际价格乘以1,000,000后的微单位价格。例如某个商品实际价格是1.99美元，则该商品对应的微单位价格为：1.99*1000000=1990000。</td>
</tr>
</tbody>
</table>


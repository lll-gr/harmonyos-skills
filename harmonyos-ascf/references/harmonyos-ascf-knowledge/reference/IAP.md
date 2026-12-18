# IAP<a name="ZH-CN_TOPIC_0000002515883070"></a>

-   [has.queryIapEnvStatus](#hasqueryiapenvstatus)
-   [has.createIap](#hascreateiap)
-   [has.finishIap](#hasfinishiap)
-   [has.queryIap](#hasqueryiap)
-   [has.queryIapProducts](#hasqueryiapproducts)
-   [has.isIapSandboxActivated](#hasisiapsandboxactivated)
-   [has.showIapManagedSubscriptions](#hasshowiapmanagedsubscriptions)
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

## has.queryIapEnvStatus<a name="hasqueryiapenvstatus"></a>

has.queryIapEnvStatus\(Object object\)

查询用户登录的账号服务地是否在IAP Kit支持结算的国家/地区中。当前只支持中国大陆。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.5

**参数：**

参数为Object对象，包括以下字段。

<a name="table226783659141613"></a>
<table><thead align="left"><tr id="row1437893765141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1575500716141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1647543963141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row532632626141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table1104132741141613"></a>
<table><thead align="left"><tr id="row1107989057141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row467814955141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row334900482141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860000</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The operation was canceled by the user.</td>
</tr>
<tr id="row333878058141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row1484678528141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row426846920141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row831232563141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row1108287540141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.queryIapEnvStatus({
  success() {
    console.log('iap is support');
  },
  fail(err) {
    console.log('iap is not support');
  }
});
```

## has.createIap<a name="hascreateiap"></a>

has.createIap\(Object object\)

发起购买，支持消耗型商品、非消耗型商品和自动续期订阅商品。在[HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console/index.html#/)创建商品后，使用此接口拉起华为应用内支付收银台，显示商品名称、价格等信息。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.5

**参数：**

参数为Object对象，包括以下字段。

<a name="table1228334711141613"></a>
<table><thead align="left"><tr id="row1731262416141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row2055757005141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">待支付的商品ID。商品ID来源于开发者在<a href="https://developer.huawei.com/consumer/cn/hdc-console#/" target="_blank" rel="noopener noreferrer">HarmonyOS开发者中心</a>中配置商品信息时设置的“商品ID”，具体请参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">配置商品信息</a>。</td>
</tr>
<tr id="row471133180141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p426289571141613"><a name="p426289571141613"></a><a name="p426289571141613"></a>需要查询的商品类型。</p>
<p id="p1915551831141613"><a name="p1915551831141613"></a><a name="p1915551831141613"></a> 0：消耗型商品</p>
<p id="p1675940824141613"><a name="p1675940824141613"></a><a name="p1675940824141613"></a> 1：非消耗型商品</p>
<p id="p1515385591141613"><a name="p1515385591141613"></a><a name="p1515385591141613"></a> 2：自动续期订阅商品</p>
<p id="p1243911588141613"><a name="p1243911588141613"></a><a name="p1243911588141613"></a> 3：非续期订阅商品（<strong id="b2086197038141613"><a name="b2086197038141613"></a><a name="b2086197038141613"></a>起始版本：</strong> 1.0.10）</p>
</td>
</tr>
<tr id="row1896751190141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">developerPayload</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1422821833141613"><a name="p1422821833141613"></a><a name="p1422821833141613"></a>商户侧保留信息。</p>
<p id="p1038834228141613"><a name="p1038834228141613"></a><a name="p1038834228141613"></a>若该字段有值，在支付成功后的回调结果中会原样返回给应用。</p>
<p id="p2027326780141613"><a name="p2027326780141613"></a><a name="p2027326780141613"></a><strong id="b1447056344141613"><a name="b1447056344141613"></a><a name="b1447056344141613"></a>说明：</strong> 该参数长度限制为[0, 256]。</p>
</td>
</tr>
<tr id="row449536779141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">reservedInfo</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1554657963141613"><a name="p1554657963141613"></a><a name="p1554657963141613"></a>要求JSON String格式，商户可以将额外需要传入的字段以key-value的形式设置在JSON String中，并通过该参数传入。</p>
<p id="p1450775281141613"><a name="p1450775281141613"></a><a name="p1450775281141613"></a>例如：let reservedInfo = "{\"key1\":\"value1\",\"key2\":\"value2\"}";</p>
<p id="p1895204747141613"><a name="p1895204747141613"></a><a name="p1895204747141613"></a><strong id="b1587997432141613"><a name="b1587997432141613"></a><a name="b1587997432141613"></a>说明：</strong> 该字段为预留字段，可选传入，开发者暂时无需关注。</p>
</td>
</tr>
<tr id="row1604906306141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">promotionalOfferId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">优惠ID。优惠ID来源于开发者在<a href="https://developer.huawei.com/consumer/cn/hdc-console#/" target="_blank" rel="noopener noreferrer">HarmonyOS开发者中心</a>中配置商品信息时设置的促销优惠标识符，具体请参见<a href="https://developer.huawei.com/consumer/cn/doc/app/promotion-renewal-0000001959074897" target="_blank" rel="noopener noreferrer">设置促销价格</a>。传递该字段且要生效，需传递jwsRepresentation字段包含促销优惠信息。</td>
</tr>
<tr id="row2442398141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">applicationUserName</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">用户账户相关联的混淆字符串，唯一标识用户。传递优惠ID场景，可以传递该字段。</td>
</tr>
<tr id="row713209216141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">jwsRepresentation</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">包含购买参数信息的JWS格式签名数据。购买参数，如促销优惠等。详细说明见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/iap-server-subscribe-offer-sign" target="_blank" rel="noopener noreferrer">生成订阅优惠签名购买参数</a>。</td>
</tr>
<tr id="row581809462141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row924154841141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1553528595141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

<a name="table1142553060141613"></a>
<table><thead align="left"><tr id="row1297341185141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row362310497141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">purchaseData</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">包含支付结果的JSON字符串，包含的参数请参见<a href="#purchasedata">PurchaseData</a>。</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table888479587141613"></a>
<table><thead align="left"><tr id="row1455766996141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row2000778850141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row304985669141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row1610916433141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860000</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The operation was canceled by the user.</td>
</tr>
<tr id="row1074445132141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row2082222394141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row1440192184141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860003</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Invalid product information.</td>
</tr>
<tr id="row1474065602141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row870184448141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row407810025141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860007</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The app to which the product belongs is not released in a specified location.</td>
</tr>
<tr id="row186501135141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860051</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Failed to purchase a product because the user already owns the product.</td>
</tr>
<tr id="row1958093206141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
<tr id="row702701217141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860056</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The user is not allowed to make purchase.</td>
</tr>
<tr id="row176946408141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860059</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Invalid promotional offer id.</td>
</tr>
<tr id="row1864702820141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860060</td>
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
    console.log('createIap success res = ' + JSON.stringify(res));
  },
  fail(err) {
    console.log('createIap fail err = ' + JSON.stringify(err));
  }
});
```

## has.finishIap<a name="hasfinishiap"></a>

has.finishIap\(Object object\)

应用完成已购商品的发货后，调用此接口确认发货，指明此次购买流程结束。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.5

**参数：**

参数为Object对象，包括以下字段。

<a name="table1472273127141613"></a>
<table><thead align="left"><tr id="row719456654141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row2076365266141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p40909336141613"><a name="p40909336141613"></a><a name="p40909336141613"></a>需要查询的商品类型。</p>
<p id="p1075058672141613"><a name="p1075058672141613"></a><a name="p1075058672141613"></a>0：消耗型商品</p>
<p id="p1113990783141613"><a name="p1113990783141613"></a><a name="p1113990783141613"></a>1：非消耗型商品</p>
<p id="p1073616236141613"><a name="p1073616236141613"></a><a name="p1073616236141613"></a>2：自动续期订阅商品</p>
<p id="p642920293141613"><a name="p642920293141613"></a><a name="p642920293141613"></a>3：非续期订阅商品（<strong id="b521959681141613"><a name="b521959681141613"></a><a name="b521959681141613"></a>起始版本：</strong> 1.0.10）</p>
</td>
</tr>
<tr id="row982103660141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">purchaseToken</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1565303963141613"><a name="p1565303963141613"></a><a name="p1565303963141613"></a>购买订单中返回的购买token。</p>
<p id="p1801765128141613"><a name="p1801765128141613"></a><a name="p1801765128141613"></a>单次购买中与具体购买订单一一对应；订阅购买中与订阅Id一一对应。</p>
<p id="p1668279388141613"><a name="p1668279388141613"></a><a name="p1668279388141613"></a>对应请求<a href="#hascreateiap">createIap</a>或<a href="#hasqueryiap">queryIap</a>接口返回。</p>
</td>
</tr>
<tr id="row779703471141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">purchaseOrderId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p27799556141613"><a name="p27799556141613"></a><a name="p27799556141613"></a>购买订单中返回的购买订单ID。</p>
<p id="p1450480785141613"><a name="p1450480785141613"></a><a name="p1450480785141613"></a>对应<a href="#hascreateiap">createIap</a>或<a href="#hasqueryiap">queryIap</a>接口返回。</p>
</td>
</tr>
<tr id="row812195519141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row638806397141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row207092543141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table2005125547141613"></a>
<table><thead align="left"><tr id="row1697261272141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1382450226141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row206682869141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row529169125141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row2074587492141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row1208717527141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row706727502141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row25913124141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row1719607412141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860052</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The purchase cannot be finished because the user has not paid for it.</td>
</tr>
<tr id="row1047950100141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860053</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The purchase has been finished and cannot be finished again.</td>
</tr>
<tr id="row45984389141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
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
    console.log('finishIap success ');
  },
  fail(err) {
    console.log('finishIap fail err = ' + JSON.stringify(err));
  }
});
```

## has.queryIap<a name="hasqueryiap"></a>

has.queryIap\(Object object\)

查询用户已订购商品的购买数据，包括消耗型商品和非消耗型商品，一次请求只能查询一种类型的商品。

-   若查询消耗型商品，IAP仅返回用户已购未消耗的购买数据。若有购买数据返回，说明可能存在因某些异常而导致未进行发货的情况，需要应用判断是否已发货，未发货则需要进行补发货处理。
-   若查询非消耗型商品，IAP返回用户所有已订购商品的购买数据。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.5

**参数：**

参数为Object对象，包括以下字段。

<a name="table786363682141613"></a>
<table><thead align="left"><tr id="row1004222693141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row881488005141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p472633279141613"><a name="p472633279141613"></a><a name="p472633279141613"></a>需要查询的商品类型。</p>
<p id="p314998210141613"><a name="p314998210141613"></a><a name="p314998210141613"></a>0：消耗型商品</p>
<p id="p1938615415141613"><a name="p1938615415141613"></a><a name="p1938615415141613"></a>1：非消耗型商品</p>
<p id="p279920713141613"><a name="p279920713141613"></a><a name="p279920713141613"></a>2：自动续期订阅商品</p>
<p id="p1902626923141613"><a name="p1902626923141613"></a><a name="p1902626923141613"></a>3：非续期订阅商品（<strong id="b446285388141613"><a name="b446285388141613"></a><a name="b446285388141613"></a>起始版本：</strong> 1.0.10）</p>
</td>
</tr>
<tr id="row1344460574141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">continuationToken</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1144622896141613"><a name="p1144622896141613"></a><a name="p1144622896141613"></a>支持分页查询的数据定位标志。</p>
<p id="p564146476141613"><a name="p564146476141613"></a><a name="p564146476141613"></a>第1次查询时可以不传该参数。如果用户拥有的商品数量非常大，当响应中存在continuationToken时，应用必须对当前方法发起另一个调用，并传入本次接收到的continuationToken。如果商品仍未查完，仍需要继续发起调用，直到不再返回continuationToken，表示已经返回全部商品。</p>
</td>
</tr>
<tr id="row1577391179141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">queryType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1749735688141613"><a name="p1749735688141613"></a><a name="p1749735688141613"></a>查询类型。默认值为1。</p>
<p id="p1230429928141613"><a name="p1230429928141613"></a><a name="p1230429928141613"></a>0：消耗型商品、非消耗型商品或自动续期订阅商品的所有购买记录。</p>
<p id="p1551463581141613"><a name="p1551463581141613"></a><a name="p1551463581141613"></a>1：已购买但未交付的消耗型商品、非消耗型商品或自动续期订阅商品。</p>
<p id="p1266186994141613"><a name="p1266186994141613"></a><a name="p1266186994141613"></a>2：购买的非消耗型商品或当前有效的自动续期订阅商品。</p>
<p id="p354725574141613"><a name="p354725574141613"></a><a name="p354725574141613"></a>在沙盒环境下：</p>
<p id="p456857290141613"><a name="p456857290141613"></a><a name="p456857290141613"></a>productType为1时，只返回已购买未确认发货的非消耗型商品。</p>
<p id="p1589541131141613"><a name="p1589541131141613"></a><a name="p1589541131141613"></a>productType为2时，只返回当前生效的自动续期订阅商品。</p>
</td>
</tr>
<tr id="row1813046339141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1194659400141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1607352837141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

<a name="table1296960479141613"></a>
<table><thead align="left"><tr id="row792402924141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row657641765141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">purchaseDataList</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string[]</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><a href="#purchasedata">PurchaseData</a>字符串的数组。</td>
</tr>
<tr id="row36864830141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">continuationToken</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1834482179141613"><a name="p1834482179141613"></a><a name="p1834482179141613"></a>支持分页查询的数据定位标志。</p>
<p id="p286413969141613"><a name="p286413969141613"></a><a name="p286413969141613"></a>如果用户拥有的商品数量非常大，当响应中存在continuationToken时，应用必须对当前方法发起另一个调用，并传入本次接收到的continuationToken。如果商品仍未查完，仍需要继续发起调用，直到不再返回continuationToken，表示已经返回全部商品。</p>
</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table545562146141613"></a>
<table><thead align="left"><tr id="row1230876473141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row288774328141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row1652845753141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row1785868558141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row551328995141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row702460757141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row205877037141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row1591820741141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row898531138141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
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
    console.log('queryIap success res = ' + JSON.stringify(res));
  },
  fail(err) {
    console.log('queryIap fail err = ' + JSON.stringify(err));
  }
});
```

## has.queryIapProducts<a name="hasqueryiapproducts"></a>

has.queryIapProducts\(Object object\)

获取在[HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/)上配置的商品的详情信息。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table537855720141613"></a>
<table><thead align="left"><tr id="row542342612141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row442035624141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1658909442141613"><a name="p1658909442141613"></a><a name="p1658909442141613"></a>需要查询的商品类型。</p>
<p id="p1790689263141613"><a name="p1790689263141613"></a><a name="p1790689263141613"></a> 0：消耗型商品</p>
<p id="p119582550141613"><a name="p119582550141613"></a><a name="p119582550141613"></a> 1：非消耗型商品</p>
<p id="p73350949141613"><a name="p73350949141613"></a><a name="p73350949141613"></a> 2：自动续期订阅商品</p>
<p id="p225847626141613"><a name="p225847626141613"></a><a name="p225847626141613"></a> 3：非续期订阅商品</p>
</td>
</tr>
<tr id="row646223679141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">productIds</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string[]</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1091566412141613"><a name="p1091566412141613"></a><a name="p1091566412141613"></a>待查询商品ID列表。</p>
<p id="p1494923799141613"><a name="p1494923799141613"></a><a name="p1494923799141613"></a>商品ID必须已经在当前应用中创建且唯一。</p>
<p id="p175015222141613"><a name="p175015222141613"></a><a name="p175015222141613"></a>商品ID来源于开发者在<a href="https://developer.huawei.com/consumer/cn/hdc-console/index.html#/" target="_blank" rel="noopener noreferrer">HarmonyOS开发者中心</a>中配置商品信息时设置的商品ID，请参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">配置商品信息</a>。</p>
<p id="p213675163141613"><a name="p213675163141613"></a><a name="p213675163141613"></a><strong id="b97447587141613"><a name="b97447587141613"></a><a name="b97447587141613"></a>说明：</strong> 一次查询最多支持200个商品，商品数量较多时建议分批查询。</p>
</td>
</tr>
<tr id="row587117911141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row212247609141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1505398583141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

返回[Product](#product)数组。

**fail返回值：**

<a name="table1376738601141613"></a>
<table><thead align="left"><tr id="row563154874141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1788775124141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row339886230141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row1360607423141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row1417171529141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row338029003141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860003</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Invalid product information.</td>
</tr>
<tr id="row1389795859141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row1266659075141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row91256834141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860007</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The app to which the product belongs is not released in a specified location.</td>
</tr>
<tr id="row2097005086141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row1025567972141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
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
    console.log('queryIapProducts success res = ' + JSON.stringify(res));
  },
  fail(err) {
    console.log('queryIapProducts fail err = ' + JSON.stringify(err));
  }
});
```

## has.isIapSandboxActivated<a name="hasisiapsandboxactivated"></a>

has.isIapSandboxActivated\(Object object\)

检查沙盒测试能力是否生效。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table835228328141613"></a>
<table><thead align="left"><tr id="row1395350668141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1523577854141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1651458334141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1040702872141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

返回boolean，代表沙盒测试能力是否生效。

**fail返回值：**

<a name="table1178009202141613"></a>
<table><thead align="left"><tr id="row655235289141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row977820771141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row1756155086141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row1394693985141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row1499562931141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row1504554207141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row144826294141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row1743182728141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The country or region of the signed-in HUAWEI ID does not support IAP.</td>
</tr>
<tr id="row716890556141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860057</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The app provision type is not debug.</td>
</tr>
<tr id="row1772102552141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860058</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not test account.</td>
</tr>
</tbody>
</table>

**示例：**

```
has.isIapSandboxActivated({
  success(res) {
    console.log('isIapSandboxActivated success res = ' + JSON.stringify(res));
  },
  fail(err) {
    console.log('isIapSandboxActivated fail err = ' + JSON.stringify(err));
  }
});
```

## has.showIapManagedSubscriptions<a name="hasshowiapmanagedsubscriptions"></a>

has.showIapManagedSubscriptions\(Object object\)

跳转到订阅页或订阅详情页。

**需要权限：**  开发前需要配置[Client ID](https://developer.huawei.com/consumer/cn/doc/atomic-guides/account-atomic-client-id)、[配置签名证书指纹](https://developer.huawei.com/consumer/cn/doc/app/agc-help-signature-info-0000001628566748#section5181019153511)、[开通商户服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-merchant-service)、[开启和激活应用内购买服务](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-enable-in-app-purchases)。

**起始版本：**  1.0.10

**参数：**

参数为Object对象，包括以下字段。

<a name="table132332247141613"></a>
<table><thead align="left"><tr id="row2123221391141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row588072323141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">uiParameter</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 "><a href="#uiwindowparameter">UIWindowParameter</a></td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">包含界面窗口模式的<a href="#uiwindowparameter">UIWindowParameter</a>对象。</td>
</tr>
<tr id="row1647352553141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">groupId</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p870261005141613"><a name="p870261005141613"></a><a name="p870261005141613"></a>订阅组ID，来源于开发者在<a href="https://developer.huawei.com/consumer/cn/hdc-console/index.html#/" target="_blank" rel="noopener noreferrer">HarmonyOS开发者中心</a>中配置管理的订阅组，请参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">新增订阅组</a>。</p>
<p id="p801757921141613"><a name="p801757921141613"></a><a name="p801757921141613"></a><strong id="b1779381264141613"><a name="b1779381264141613"></a><a name="b1779381264141613"></a>说明：</strong></p>
<p id="p817438501141613"><a name="p817438501141613"></a><a name="p817438501141613"></a> - 传递groupId，跳转到订阅详情页。</p>
<p id="p1115341981141613"><a name="p1115341981141613"></a><a name="p1115341981141613"></a> - 不传递groupId，跳转到订阅页。如果用户在应用只有一条订阅数据，此时会跳转到此条订阅的订阅详情页。</p>
</td>
</tr>
<tr id="row1174283254141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1914265305141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row2065218966141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**fail返回值：**

<a name="table1555571999141613"></a>
<table><thead align="left"><tr id="row178036980141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">错误信息</th>
</tr>
</thead>
<tbody><tr id="row1359316320141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">102</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Param error</td>
</tr>
<tr id="row1323687530141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">401</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Parameter error.</td>
</tr>
<tr id="row423581803141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">System internal error.</td>
</tr>
<tr id="row652230062141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The application is not authorized.</td>
</tr>
<tr id="row713019336141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860004</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Too frequent API calls.</td>
</tr>
<tr id="row1845668431141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860005</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">Network connection error.</td>
</tr>
<tr id="row1032170239141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860050</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">The HUAWEI ID is not signed in.</td>
</tr>
<tr id="row1362027691141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">1001860054</td>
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
    console.log('showIapManagedSubscriptions success');
  },
  fail(err) {
    console.log('showIapManagedSubscriptions fail err = ' + JSON.stringify(err));
  }
});
```

## PurchaseData<a name="purchasedata"></a>

包含jws格式的订单信息、订阅状态信息。

**起始版本：**  1.0.5

<a name="table1987644136141613"></a>
<table><thead align="left"><tr id="row1580121600141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row32961206141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1069230982141613"><a name="p1069230982141613"></a><a name="p1069230982141613"></a>商品类型。</p>
<p id="p994545927141613"><a name="p994545927141613"></a><a name="p994545927141613"></a>0：消耗型商品</p>
<p id="p1566209193141613"><a name="p1566209193141613"></a><a name="p1566209193141613"></a>1：非消耗型商品</p>
<p id="p1726838498141613"><a name="p1726838498141613"></a><a name="p1726838498141613"></a>2：自动续期订阅商品</p>
<p id="p257589175141613"><a name="p257589175141613"></a><a name="p257589175141613"></a>3：非续期订阅商品（<strong id="b1258442790141613"><a name="b1258442790141613"></a><a name="b1258442790141613"></a>起始版本：</strong> 1.0.10）</p>
</td>
</tr>
<tr id="row653606886141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">jwsPurchaseOrder</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">包含订单信息的JWS格式数据。可参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/iap-verifying-signature" target="_blank" rel="noopener noreferrer">对返回结果验签</a>解码验签获取相关购买数据的JSON字符串，其包含的参数请参见<a href="#purchaseorderpayload">PurchaseOrderPayload</a>。</td>
</tr>
<tr id="row1899808919141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">jwsSubscriptionStatus</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">包含订阅状态信息的JWS格式数据。可参见<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-references/iap-verifying-signature" target="_blank" rel="noopener noreferrer">对返回结果验签</a>解码验签获取相关订阅状态信息的JSON字符串</td>
</tr>
</tbody>
</table>

## PurchaseOrderPayload<a name="purchaseorderpayload"></a>

订单信息模型，支持消耗型商品、非消耗型商品和自动续期订阅商品。

**起始版本：**  1.0.5

<a name="table455793011141613"></a>
<table><thead align="left"><tr id="row1985749186141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row900777367141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">environment</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1570975460141613"><a name="p1570975460141613"></a><a name="p1570975460141613"></a>环境类型。</p>
<p id="p292955214141613"><a name="p292955214141613"></a><a name="p292955214141613"></a>NORMAL：生产环境</p>
<p id="p1115646958141613"><a name="p1115646958141613"></a><a name="p1115646958141613"></a>SANDBOX：沙盒环境</p>
</td>
</tr>
<tr id="row622007791141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseOrderId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">具体一笔订单中对应的购买订单号ID。</td>
</tr>
<tr id="row2065914441141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseToken</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">购买token，在购买消耗型/非消耗型商品场景中与具体购买订单一一对应，在自动续期订阅商品场景中与订阅ID一一对应。</td>
</tr>
<tr id="row551112966141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">applicationId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">应用ID。</td>
</tr>
<tr id="row878483857141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">productId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品ID。</td>
</tr>
<tr id="row576404206141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">productType</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p535046001141613"><a name="p535046001141613"></a><a name="p535046001141613"></a>商品类型。具体取值如下：</p>
<p id="p1223068985141613"><a name="p1223068985141613"></a><a name="p1223068985141613"></a> 0：消耗型商品</p>
<p id="p910044541141613"><a name="p910044541141613"></a><a name="p910044541141613"></a> 1：非消耗型商品</p>
<p id="p1672909462141613"><a name="p1672909462141613"></a><a name="p1672909462141613"></a> 2：自动续期订阅商品</p>
<p id="p1458354899141613"><a name="p1458354899141613"></a><a name="p1458354899141613"></a> 3：非续期订阅商品（<strong id="b884042267141613"><a name="b884042267141613"></a><a name="b884042267141613"></a>起始版本：</strong> 1.0.10）</p>
</td>
</tr>
<tr id="row659974856141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1940692344141613"><a name="p1940692344141613"></a><a name="p1940692344141613"></a>购买时间，UTC时间戳，以毫秒为单位。</p>
<p id="p1469826633141613"><a name="p1469826633141613"></a><a name="p1469826633141613"></a>如果没有完成购买，则没有值。</p>
</td>
</tr>
<tr id="row1953229094141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">finishStatus</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p559964907141613"><a name="p559964907141613"></a><a name="p559964907141613"></a>发货状态。具体取值如下：</p>
<p id="p1011305360141613"><a name="p1011305360141613"></a><a name="p1011305360141613"></a> 1：已发货</p>
<p id="p592316752141613"><a name="p592316752141613"></a><a name="p592316752141613"></a> 2：未发货</p>
</td>
</tr>
<tr id="row910677807141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">needFinish</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p51891432141613"><a name="p51891432141613"></a><a name="p51891432141613"></a>是否需要确认发货，完成购买。具体取值如下：</p>
<p id="p1601244095141613"><a name="p1601244095141613"></a><a name="p1601244095141613"></a> true：必须确认发货，完成购买</p>
<p id="p881225259141613"><a name="p881225259141613"></a><a name="p881225259141613"></a> false：可选确认发货，完成购买</p>
</td>
</tr>
<tr id="row1148566504141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">price</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">价格，单位：分。</td>
</tr>
<tr id="row229672604141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">currency</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">币种，请参见<a href="https://www.iso.org/iso-4217-currency-codes.html" target="_blank" rel="noopener noreferrer">ISO 4217</a>标准。例如CNY、USD、MYR。</td>
</tr>
<tr id="row197914046141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">developerPayload</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商户侧保留信息，由开发者在调用支付接口时传入。</td>
</tr>
<tr id="row816730406141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseOrderRevocationReasonCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p687561496141613"><a name="p687561496141613"></a><a name="p687561496141613"></a>购买订单撤销原因。</p>
<p id="p264542799141613"><a name="p264542799141613"></a><a name="p264542799141613"></a> 0：其他</p>
<p id="p404896282141613"><a name="p404896282141613"></a><a name="p404896282141613"></a> 1：用户遇到问题退款</p>
</td>
</tr>
<tr id="row1737564330141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">revocationTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">购买订单撤销时间，UTC时间戳，以毫秒为单位。</td>
</tr>
<tr id="row1916885894141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerTypeCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1364238643141613"><a name="p1364238643141613"></a><a name="p1364238643141613"></a>优惠类型。</p>
<p id="p435141323141613"><a name="p435141323141613"></a><a name="p435141323141613"></a> 1：推介促销</p>
<p id="p1388446030141613"><a name="p1388446030141613"></a><a name="p1388446030141613"></a> 2：优惠促销</p>
</td>
</tr>
<tr id="row528215263141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">优惠ID。</td>
</tr>
<tr id="row500700634141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">countryCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">国家/地区码，用于区分国家/地区信息，请参见<a href="https://www.iso.org/iso-3166-country-codes.html" target="_blank" rel="noopener noreferrer">ISO 3166</a>标准。</td>
</tr>
<tr id="row423805874141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">signedTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">签名时间，UTC时间戳，以毫秒为单位。</td>
</tr>
</tbody>
</table>

## SubGroupStatusPayload<a name="subgroupstatuspayload"></a>

订阅组相关的订阅状态信息。

**起始版本：**  1.0.5

<a name="table1990994085141613"></a>
<table><thead align="left"><tr id="row1184211917141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row108742203141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">environment</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p11522945141613"><a name="p11522945141613"></a><a name="p11522945141613"></a>环境类型。</p>
<p id="p1409421420141613"><a name="p1409421420141613"></a><a name="p1409421420141613"></a>NORMAL：生产环境</p>
<p id="p1517923223141613"><a name="p1517923223141613"></a><a name="p1517923223141613"></a>SANDBOX：沙盒环境</p>
</td>
</tr>
<tr id="row1028616455141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">applicationId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">应用ID。</td>
</tr>
<tr id="row2101090005141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">packageName</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">应用包名。</td>
</tr>
<tr id="row618803033141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subGroupId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅组ID。</td>
</tr>
<tr id="row744781801141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">lastSubscriptionStatus</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅组中最后生效的订阅状态<a href="#subscriptionstatus">SubscriptionStatus</a>，比如A切换B，B切换C，此处是C的订阅状态。</td>
</tr>
<tr id="row1329494512141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">historySubscriptionStatusList</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅组最近生效的历史订阅状态<a href="#subscriptionstatus">SubscriptionStatus</a>的列表，比如A切换B，B切换C，这里包含C，B，A三个订阅状态信息。</td>
</tr>
</tbody>
</table>

## SubscriptionStatus<a name="subscriptionstatus"></a>

订阅状态信息。

**起始版本：**  1.0.5

<a name="table2003671552141613"></a>
<table><thead align="left"><tr id="row603746422141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row29619126141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subGroupGenerationId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p338083066141613"><a name="p338083066141613"></a><a name="p338083066141613"></a>订阅组的代ID。</p>
<p id="p1861516148141613"><a name="p1861516148141613"></a><a name="p1861516148141613"></a>- 用户切换订阅商品时，此ID不会改变。</p>
<p id="p391491770141613"><a name="p391491770141613"></a><a name="p391491770141613"></a>- 订阅失效且超出<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-subscription-functions#section1656191811315" target="_blank" rel="noopener noreferrer">保留期</a>后，用户重新购买商品时，此ID会改变。</p>
</td>
</tr>
<tr id="row623493694141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subscriptionId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p971621709141613"><a name="p971621709141613"></a><a name="p971621709141613"></a>商品的订阅ID。以下场景，此ID会发生改变：</p>
<p id="p1435565011141613"><a name="p1435565011141613"></a><a name="p1435565011141613"></a>- 用户切换订阅商品时。</p>
<p id="p1019513065141613"><a name="p1019513065141613"></a><a name="p1019513065141613"></a>- 订阅失效且超出<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-subscription-functions#section1656191811315" target="_blank" rel="noopener noreferrer">保留期</a>后，用户重新购买商品时。</p>
</td>
</tr>
<tr id="row1891057146141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">purchaseToken</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">购买token，在购买消耗型/非消耗型商品场景中与具体购买订单一一对应，在订阅型商品场景中与订阅ID一一对应。</td>
</tr>
<tr id="row188023331141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">status</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p499081699141613"><a name="p499081699141613"></a><a name="p499081699141613"></a>订阅状态。</p>
<p id="p1084708408141613"><a name="p1084708408141613"></a><a name="p1084708408141613"></a> 1：生效中</p>
<p id="p120435994141613"><a name="p120435994141613"></a><a name="p120435994141613"></a> 2：已到期</p>
<p id="p1342910496141613"><a name="p1342910496141613"></a><a name="p1342910496141613"></a> 3：尝试扣费</p>
<p id="p10531232141613"><a name="p10531232141613"></a><a name="p10531232141613"></a> 5：撤销</p>
</td>
</tr>
<tr id="row511567164141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">expiresTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">自动续期订阅商品的过期时间，UTC时间戳，以毫秒为单位。</td>
</tr>
<tr id="row2109055422141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">lastPurchaseOrder</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当前订阅最新的一笔购买订单。购买订单包含的参数请参见<a href="#purchaseorderpayload">PurchaseOrderPayload</a>。</td>
</tr>
<tr id="row463268892141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">recentPurchaseOrderList</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当前订阅最新的购买订单列表，包含续期、折算等产生的购买订单。购买订单包含的参数请参见<a href="#purchaseorderpayload">PurchaseOrderPayload</a>。</td>
</tr>
<tr id="row2037548828141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">renewalInfo</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当前订阅最新的未来扣费计划，包含的参数请参见<a href="#subrenewalinfo">SubRenewalInfo</a>。</td>
</tr>
</tbody>
</table>

## SubRenewalInfo<a name="subrenewalinfo"></a>

订阅的扣费计划信息。

**起始版本：**  1.0.5

<a name="table200028642141613"></a>
<table><thead align="left"><tr id="row314635256141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1675217041141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">environment</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p174850859141613"><a name="p174850859141613"></a><a name="p174850859141613"></a>环境类型。</p>
<p id="p1332208622141613"><a name="p1332208622141613"></a><a name="p1332208622141613"></a>NORMAL：生产环境</p>
<p id="p2103097527141613"><a name="p2103097527141613"></a><a name="p2103097527141613"></a>SANDBOX：沙盒环境</p>
</td>
</tr>
<tr id="row878592265141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subGroupGenerationId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1086130013141613"><a name="p1086130013141613"></a><a name="p1086130013141613"></a>订阅组的代ID。</p>
<p id="p261580180141613"><a name="p261580180141613"></a><a name="p261580180141613"></a>- 用户切换订阅商品时，此ID不会改变。</p>
<p id="p1556181515141613"><a name="p1556181515141613"></a><a name="p1556181515141613"></a>- 订阅失效且超出<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-subscription-functions#section1656191811315" target="_blank" rel="noopener noreferrer">保留期</a>后，用户重新购买商品时，此ID会改变。</p>
</td>
</tr>
<tr id="row1520752778141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">nextRenewPeriodProductId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">下一个计费周期续订的商品ID。</td>
</tr>
<tr id="row641840561141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">productId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当前生效的商品ID。</td>
</tr>
<tr id="row677146255141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">autoRenewStatusCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p2134626642141613"><a name="p2134626642141613"></a><a name="p2134626642141613"></a>自动续期状态。</p>
<p id="p784434541141613"><a name="p784434541141613"></a><a name="p784434541141613"></a> 0：关闭</p>
<p id="p1603622540141613"><a name="p1603622540141613"></a><a name="p1603622540141613"></a> 1：打开</p>
</td>
</tr>
<tr id="row470647770141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">hasInBillingRetryPeriod</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1740351860141613"><a name="p1740351860141613"></a><a name="p1740351860141613"></a>系统是否还在尝试扣费。</p>
<p id="p1746128391141613"><a name="p1746128391141613"></a><a name="p1746128391141613"></a> true：是</p>
<p id="p34372624141613"><a name="p34372624141613"></a><a name="p34372624141613"></a> false：否</p>
</td>
</tr>
<tr id="row1985348600141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">priceIncreaseStatusCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1928913055141613"><a name="p1928913055141613"></a><a name="p1928913055141613"></a>目前涨价状态码。</p>
<p id="p1591567275141613"><a name="p1591567275141613"></a><a name="p1591567275141613"></a> 1：用户暂未同意涨价</p>
<p id="p1819628835141613"><a name="p1819628835141613"></a><a name="p1819628835141613"></a> 2：用户已同意涨价</p>
</td>
</tr>
<tr id="row117963653141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerTypeCode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1437522121141613"><a name="p1437522121141613"></a><a name="p1437522121141613"></a>优惠类型。</p>
<p id="p2066064000141613"><a name="p2066064000141613"></a><a name="p2066064000141613"></a> 1：推介促销</p>
<p id="p2026705062141613"><a name="p2026705062141613"></a><a name="p2026705062141613"></a> 2：优惠促销</p>
</td>
</tr>
<tr id="row1161191094141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">优惠ID。</td>
</tr>
<tr id="row1845875205141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">renewalPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">下期续费价格，取消订阅场景下不返回，单位：分。</td>
</tr>
<tr id="row1781184488141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">currency</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">币种，请参见<a href="https://www.iso.org/iso-4217-currency-codes.html" target="_blank" rel="noopener noreferrer">ISO 4217</a>标准。例如CNY、USD、MYR。</td>
</tr>
<tr id="row2012296295141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">renewalTime</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">续期时间，UTC时间戳，以毫秒为单位。</td>
</tr>
<tr id="row1125332838141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">expirationIntent</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p660294865141613"><a name="p660294865141613"></a><a name="p660294865141613"></a>订阅续期失败的原因。</p>
<p id="p1754630459141613"><a name="p1754630459141613"></a><a name="p1754630459141613"></a> 1：用户取消</p>
<p id="p518269690141613"><a name="p518269690141613"></a><a name="p518269690141613"></a> 2：商品无效</p>
<p id="p235144098141613"><a name="p235144098141613"></a><a name="p235144098141613"></a> 3：签约无效</p>
<p id="p1955929501141613"><a name="p1955929501141613"></a><a name="p1955929501141613"></a> 4：扣费异常</p>
<p id="p1949072697141613"><a name="p1949072697141613"></a><a name="p1949072697141613"></a> 5：用户不同意涨价</p>
<p id="p696138300141613"><a name="p696138300141613"></a><a name="p696138300141613"></a> 6：未知</p>
</td>
</tr>
</tbody>
</table>

## UIWindowParameter<a name="uiwindowparameter"></a>

界面窗口参数。

**起始版本：**  1.0.10

<a name="table572852868141613"></a>
<table><thead align="left"><tr id="row855153002141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row711906970141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">windowScreenMode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p180500955141613"><a name="p180500955141613"></a><a name="p180500955141613"></a>界面窗口模式。</p>
<p id="p1120063633141613"><a name="p1120063633141613"></a><a name="p1120063633141613"></a> 1：界面窗口弹窗模式</p>
<p id="p963634327141613"><a name="p963634327141613"></a><a name="p963634327141613"></a> 2：界面窗口全屏模式</p>
</td>
</tr>
</tbody>
</table>

## Product<a name="product"></a>

包含单个商品详细信息。

**起始版本：**  1.0.10

<a name="table1805506302141613"></a>
<table><thead align="left"><tr id="row1834519751141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row645546561141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">id</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品ID。</td>
</tr>
<tr id="row1615165054141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1522808791141613"><a name="p1522808791141613"></a><a name="p1522808791141613"></a>商品类型。</p>
<p id="p1406687718141613"><a name="p1406687718141613"></a><a name="p1406687718141613"></a> 0：消耗型商品</p>
<p id="p856286479141613"><a name="p856286479141613"></a><a name="p856286479141613"></a> 1：非消耗型商品</p>
<p id="p240329082141613"><a name="p240329082141613"></a><a name="p240329082141613"></a> 2：自动续期订阅商品</p>
<p id="p2051307422141613"><a name="p2051307422141613"></a><a name="p2051307422141613"></a> 3：非续期订阅商品</p>
</td>
</tr>
<tr id="row1477138846141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">name</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1487162830141613"><a name="p1487162830141613"></a><a name="p1487162830141613"></a>商品名称，为配置商品信息时配置的名称。</p>
<p id="p1888232812141613"><a name="p1888232812141613"></a><a name="p1888232812141613"></a>用于显示在应用内支付收银台。</p>
</td>
</tr>
<tr id="row754546802141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">description</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品描述，即配置商品信息时配置的描述信息。</td>
</tr>
<tr id="row1651429128141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">price</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1450795976141613"><a name="p1450795976141613"></a><a name="p1450795976141613"></a>商品的展示价格，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p1958526849141613"><a name="p1958526849141613"></a><a name="p1958526849141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
<p id="p215364019141613"><a name="p215364019141613"></a><a name="p215364019141613"></a>此价格含税。</p>
<p id="p2066612620141613"><a name="p2066612620141613"></a><a name="p2066612620141613"></a>- 当商品为消耗型/非消耗型商品时，若<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段为商品的促销价格，未设置则为商品原价。</p>
<p id="p2074043334141613"><a name="p2074043334141613"></a><a name="p2074043334141613"></a>- 当商品为自动续期订阅商品时，该字段为商品的原价。</p>
<p id="p1102945763141613"><a name="p1102945763141613"></a><a name="p1102945763141613"></a><strong id="b1628632430141613"><a name="b1628632430141613"></a><a name="b1628632430141613"></a>说明：</strong> 该字段已废弃，建议使用localPrice替代。</p>
</td>
</tr>
<tr id="row1256451167141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">localPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p923620930141613"><a name="p923620930141613"></a><a name="p923620930141613"></a>商品的展示价格，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p1044769902141613"><a name="p1044769902141613"></a><a name="p1044769902141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
<p id="p1674709397141613"><a name="p1674709397141613"></a><a name="p1674709397141613"></a>此价格含税。</p>
<p id="p75285881141613"><a name="p75285881141613"></a><a name="p75285881141613"></a>- 当商品为消耗型/非消耗型商品时，若<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段为商品的促销价格，未设置则为商品原价。</p>
<p id="p670433492141613"><a name="p670433492141613"></a><a name="p670433492141613"></a>- 当商品为自动续期订阅商品时，该字段为商品的原价。</p>
</td>
</tr>
<tr id="row251840822141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">microPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p631412680141613"><a name="p631412680141613"></a><a name="p631412680141613"></a>商品实际价格乘以1,000,000后的微单位价格。</p>
<p id="p26051448141613"><a name="p26051448141613"></a><a name="p26051448141613"></a>例如某个商品实际价格是1.99美元，则该商品对应的微单位价格为：1.99*1000000=1990000。</p>
<p id="p823371142141613"><a name="p823371142141613"></a><a name="p823371142141613"></a>- 当商品为消耗型/非消耗型商品或者非续期订阅商品，若<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段为商品微单位促销价格，未设置则为商品微单位原价。</p>
<p id="p139424233141613"><a name="p139424233141613"></a><a name="p139424233141613"></a>- 当商品为自动续期订阅商品时，该字段为商品微单位原价。</p>
</td>
</tr>
<tr id="row826500296141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">originalLocalPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1734788616141613"><a name="p1734788616141613"></a><a name="p1734788616141613"></a>商品的原价，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p1965477528141613"><a name="p1965477528141613"></a><a name="p1965477528141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
<p id="p84416425141613"><a name="p84416425141613"></a><a name="p84416425141613"></a>此价格含税。</p>
<p id="p1295193298141613"><a name="p1295193298141613"></a><a name="p1295193298141613"></a>- 当商品为消耗型/非消耗型商品或者非续期订阅商品，无论是否<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段均为商品原价。</p>
<p id="p1424776213141613"><a name="p1424776213141613"></a><a name="p1424776213141613"></a>- 当商品为自动续期订阅商品时，无此字段返回，开发者无需关注。</p>
</td>
</tr>
<tr id="row1493948996141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">originalMicroPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p781791056141613"><a name="p781791056141613"></a><a name="p781791056141613"></a>商品原价的微单位价格。</p>
<p id="p2097635068141613"><a name="p2097635068141613"></a><a name="p2097635068141613"></a>商品原价乘以1,000,000后的微单位价格。</p>
<p id="p59664674141613"><a name="p59664674141613"></a><a name="p59664674141613"></a>例如某个商品原价是1.99美元，则该商品对应的微单位价格为：1.99*1000000=1990000。</p>
<p id="p1820695103141613"><a name="p1820695103141613"></a><a name="p1820695103141613"></a>- 当商品为消耗型/非消耗型商品或者非续期订阅商品，无论是否<a href="https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/iap-config-product" target="_blank" rel="noopener noreferrer">设置促销价格</a>，该字段均为商品微单位原价。</p>
<p id="p227310686141613"><a name="p227310686141613"></a><a name="p227310686141613"></a>- 当商品为自动续期订阅商品时，无此字段返回，开发者无需关注。</p>
</td>
</tr>
<tr id="row230566547141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">currency</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">用于支付该商品的币种，例如CNY。</td>
</tr>
<tr id="row567766698141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">status</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1242830023141613"><a name="p1242830023141613"></a><a name="p1242830023141613"></a>商品状态。</p>
<p id="p1666470882141613"><a name="p1666470882141613"></a><a name="p1666470882141613"></a> 0：有效状态</p>
<p id="p274489507141613"><a name="p274489507141613"></a><a name="p274489507141613"></a> 1：取消状态，即删除。此状态的商品不可续订，也不可订阅</p>
<p id="p1978665380141613"><a name="p1978665380141613"></a><a name="p1978665380141613"></a> 3：下线状态，不能订阅，但老用户仍可续订</p>
</td>
</tr>
<tr id="row1527455356141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">subscriptionInfo</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 "><a href="#subscriptioninfo">SubscriptionInfo</a></td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">自动续期订阅商品相关的信息。</td>
</tr>
<tr id="row807327095141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">promotionalOffers</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 "><a href="#promotionaloffer">PromotionalOffer</a>[]</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅商品支持的优惠信息列表。</td>
</tr>
<tr id="row1226226280141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">jsonRepresentation</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品详细信息的原始JSON字符串。</td>
</tr>
</tbody>
</table>

## SubscriptionInfo<a name="subscriptioninfo"></a>

订阅信息。

**起始版本：**  1.0.10

<a name="table1065562162141613"></a>
<table><thead align="left"><tr id="row987030478141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row2018089433141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodUnit</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1016979316141613"><a name="p1016979316141613"></a><a name="p1016979316141613"></a>订阅周期单位。</p>
<p id="p535286008141613"><a name="p535286008141613"></a><a name="p535286008141613"></a> 0：天</p>
<p id="p1785943953141613"><a name="p1785943953141613"></a><a name="p1785943953141613"></a> 1：周</p>
<p id="p6395552141613"><a name="p6395552141613"></a><a name="p6395552141613"></a> 2：月</p>
<p id="p1918325860141613"><a name="p1918325860141613"></a><a name="p1918325860141613"></a> 3：年</p>
<p id="p1478108142141613"><a name="p1478108142141613"></a><a name="p1478108142141613"></a> 4：分（预留参数，暂未支持）</p>
</td>
</tr>
<tr id="row1353555044141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodCount</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅周期数量。</td>
</tr>
<tr id="row929049661141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">groupId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅组ID。</td>
</tr>
<tr id="row381845454141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">groupLevel</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">商品等级。</td>
</tr>
<tr id="row20613642141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">hasEligibilityForIntroOffer</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1865881963141613"><a name="p1865881963141613"></a><a name="p1865881963141613"></a>用户是否享受过同组订阅的促销。取值如下：</p>
<p id="p593268800141613"><a name="p593268800141613"></a><a name="p593268800141613"></a> true：已享受过</p>
<p id="p695225870141613"><a name="p695225870141613"></a><a name="p695225870141613"></a> false：未享受过</p>
<p id="p2018408038141613"><a name="p2018408038141613"></a><a name="p2018408038141613"></a>其他：未获取到状态</p>
</td>
</tr>
<tr id="row1920492574141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">introductoryOffer</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 "><a href="#subscriptionoffer">SubscriptionOffer</a></td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">促销信息</td>
</tr>
</tbody>
</table>

## SubscriptionOffer<a name="subscriptionoffer"></a>

促销信息。

**起始版本：**  1.0.10

<a name="table1313259992141613"></a>
<table><thead align="left"><tr id="row1446871292141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row500157068141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">paymentMode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p2071130129141613"><a name="p2071130129141613"></a><a name="p2071130129141613"></a>促销的付费方式。</p>
<p id="p811227894141613"><a name="p811227894141613"></a><a name="p811227894141613"></a> 1：免费试用</p>
<p id="p1883510932141613"><a name="p1883510932141613"></a><a name="p1883510932141613"></a> 2：随用随付</p>
<p id="p1208502971141613"><a name="p1208502971141613"></a><a name="p1208502971141613"></a> 3：提前支付</p>
</td>
</tr>
<tr id="row1354832723141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodUnit</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1748844028141613"><a name="p1748844028141613"></a><a name="p1748844028141613"></a>订阅周期单位。</p>
<p id="p672791058141613"><a name="p672791058141613"></a><a name="p672791058141613"></a> 0：天</p>
<p id="p810958987141613"><a name="p810958987141613"></a><a name="p810958987141613"></a> 1：周</p>
<p id="p1543027842141613"><a name="p1543027842141613"></a><a name="p1543027842141613"></a> 2：月</p>
<p id="p1123722728141613"><a name="p1123722728141613"></a><a name="p1123722728141613"></a> 3：年</p>
<p id="p1348536749141613"><a name="p1348536749141613"></a><a name="p1348536749141613"></a> 4：分（预留参数，暂未支持）</p>
</td>
</tr>
<tr id="row1353006505141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodCount</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">促销期数。</td>
</tr>
<tr id="row1721938919141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">localPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1764899824141613"><a name="p1764899824141613"></a><a name="p1764899824141613"></a>促销价格，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p1136852145141613"><a name="p1136852145141613"></a><a name="p1136852145141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
</td>
</tr>
<tr id="row1244201473141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">microPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1351482990141613"><a name="p1351482990141613"></a><a name="p1351482990141613"></a>促销价格的微单位价格。</p>
<p id="p781400061141613"><a name="p781400061141613"></a><a name="p781400061141613"></a>促销价格乘以1,000,000后的微单位价格。</p>
</td>
</tr>
<tr id="row937896020141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerType</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1475749705141613"><a name="p1475749705141613"></a><a name="p1475749705141613"></a>促销类型。</p>
<p id="p1406831856141613"><a name="p1406831856141613"></a><a name="p1406831856141613"></a> 0：推介促销</p>
<p id="p2105188839141613"><a name="p2105188839141613"></a><a name="p2105188839141613"></a> 1：优惠促销</p>
</td>
</tr>
</tbody>
</table>

## PromotionalOffer<a name="promotionaloffer"></a>

订阅商品支持的自定义优惠信息。

**起始版本：**  1.0.10

<a name="table1002980125141613"></a>
<table><thead align="left"><tr id="row2085436270141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1068769375141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">offerId</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">优惠ID。</td>
</tr>
<tr id="row2053531586141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">paymentMode</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p769159919141613"><a name="p769159919141613"></a><a name="p769159919141613"></a>促销的付费方式。</p>
<p id="p2096172440141613"><a name="p2096172440141613"></a><a name="p2096172440141613"></a> 1：免费试用</p>
<p id="p541669475141613"><a name="p541669475141613"></a><a name="p541669475141613"></a> 2：随用随付</p>
<p id="p2119661424141613"><a name="p2119661424141613"></a><a name="p2119661424141613"></a> 3：提前支付</p>
</td>
</tr>
<tr id="row443759212141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodUnit</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1102974405141613"><a name="p1102974405141613"></a><a name="p1102974405141613"></a>订阅周期单位。</p>
<p id="p367765228141613"><a name="p367765228141613"></a><a name="p367765228141613"></a> 0：天</p>
<p id="p932056344141613"><a name="p932056344141613"></a><a name="p932056344141613"></a> 1：周</p>
<p id="p815932805141613"><a name="p815932805141613"></a><a name="p815932805141613"></a> 2：月</p>
<p id="p248839951141613"><a name="p248839951141613"></a><a name="p248839951141613"></a> 3：年</p>
<p id="p1711386233141613"><a name="p1711386233141613"></a><a name="p1711386233141613"></a> 4：分（预留参数，暂未支持）</p>
</td>
</tr>
<tr id="row687472279141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">periodCount</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">订阅周期数量。</td>
</tr>
<tr id="row1194530311141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">localPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p410011168141613"><a name="p410011168141613"></a><a name="p410011168141613"></a>显示的优惠商品价格，包含商品币种和价格，格式为“币种+商品价格”，例如 EUR 0.15。</p>
<p id="p462304870141613"><a name="p462304870141613"></a><a name="p462304870141613"></a>部分国家/地区会返回“货币符号+商品价格”，例如中国大陆返回“￥0.15”。</p>
</td>
</tr>
<tr id="row1202880631141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">microPrice</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">显示的优惠商品实际价格乘以1,000,000后的微单位价格。例如某个商品实际价格是1.99美元，则该商品对应的微单位价格为：1.99*1000000=1990000。</td>
</tr>
</tbody>
</table>


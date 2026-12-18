# Wi-Fi<a name="ZH-CN_TOPIC_0000002515723152"></a>

-   [has.onWifiConnectedWithPartialInfo](#hasonwificonnectedwithpartialinfo)
-   [has.offWifiConnectedWithPartialInfo](#hasoffwificonnectedwithpartialinfo)
-   [has.onWifiConnected](#hasonwificonnected)
-   [has.offWifiConnected](#hasoffwificonnected)
-   [has.onGetWifiList](#hasongetwifilist)
-   [has.offGetWifiList](#hasoffgetwifilist)
-   [has.getWifiList](#hasgetwifilist)
-   [has.getConnectedWifi](#hasgetconnectedwifi)
-   [has.connectWifi](#hasconnectwifi)
-   [WifiInfo](#wifiinfo)

## has.onWifiConnectedWithPartialInfo<a name="hasonwificonnectedwithpartialinfo"></a>

has.onWifiConnectedWithPartialInfo\(function callback\)

监听连接上Wi-Fi的事件。

**起始版本：**  1.0.14

**需要权限：**  在module.json5文件中声明**ohos.permission.GET\_WIFI\_INFO**。

**参数：**

<a name="table2067961952141614"></a>
<table><thead align="left"><tr id="row707542697141614"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1445203718141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">连接上Wi-Fi的事件的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

<a name="table1232069442141614"></a>
<table><thead align="left"><tr id="row294460627141614"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row600511513141614"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">wifi</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 "><a href="#wifiinfo">WifiInfo</a></td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">只包含SSID属性的WifiInfo对象。</td>
</tr>
</tbody>
</table>

**示例：**

```
const callback = (res) => {
  console.log('onWifiConnectedWithPartialInfo res = ' + JSON.stringify(res));
};

has.onWifiConnectedWithPartialInfo(callback);
```

## has.offWifiConnectedWithPartialInfo<a name="hasoffwificonnectedwithpartialinfo"></a>

has.offWifiConnectedWithPartialInfo\(function callback\)

移除连接上Wi-Fi的事件的监听函数。

**起始版本：**  1.0.14

**需要权限**：在module.json5文件中声明**ohos.permission.GET\_WIFI\_INFO**。

**参数**：

<a name="table232576705141614"></a>
<table><thead align="left"><tr id="row1982228654141614"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row257656893141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">取消监听连接上Wi-Fi的事件的回调函数，不传此参数则移除所有监听函数 。</td>
</tr>
</tbody>
</table>

**示例：**

```
let callback = function (res) {
  console.log('onWifiConnectedWithPartialInfo res = ' + JSON.stringify(res));
};

has.onWifiConnectedWithPartialInfo(callback);
has.offWifiConnectedWithPartialInfo(callback);
has.offWifiConnectedWithPartialInfo();
```

## has.onWifiConnected<a name="hasonwificonnected"></a>

has.onWifiConnected\(function callback\)

监听连接上Wi-Fi的事件。

**起始版本：**  1.0.4

**需要权限：**

1.  在module.json5文件中声明**ohos.permission.GET\_WIFI\_INFO**、**ohos.permission.SET\_WIFI\_INFO**、**ohos.permission.LOCATION**、**ohos.permission.APPROXIMATELY\_LOCATION。**
2.  使用[has.authorize\(\)](授权-6.md#hasauthorize)中申请[scope.userLocation](授权.md#scope-列表)。

**参数：**

<a name="table787663841141614"></a>
<table><thead align="left"><tr id="row1669185629141614"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row895577221141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">连接上Wi-Fi的事件的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

<a name="table1355159133141614"></a>
<table><thead align="left"><tr id="row634930556141614"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row781272217141614"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">wifi</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 "><a href="#wifiinfo">WifiInfo</a></td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">Wi-Fi信息。</td>
</tr>
</tbody>
</table>

**示例：**

```
const callback = (res) => {
  console.log('onWifiConnected res = ' + JSON.stringify(res));
};

has.onWifiConnected(callback);
```

## has.offWifiConnected<a name="hasoffwificonnected"></a>

has.offWifiConnected\(function callback\)

移除连接上Wi-Fi的事件的监听函数。

**起始版本：**  1.0.4

**需要权限**：在module.json5文件中声明**ohos.permission.GET\_WIFI\_INFO**。

**参数**：

<a name="table1560360164141614"></a>
<table><thead align="left"><tr id="row1424367892141614"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1745036775141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">取消监听连接上Wi-Fi的事件的回调函数，不传此参数则移除所有监听函数 。</td>
</tr>
</tbody>
</table>

**示例：**

```
let callback = function (res) {
  console.log('onWifiConnected res = ' + JSON.stringify(res));
};
has.onWifiConnected(callback);
has.offWifiConnected(callback); // 需传入与监听时同一个的函数对象
has.offWifiConnected();
```

## has.onGetWifiList<a name="hasongetwifilist"></a>

has.onGetWifiList\(function callback\)

监听获取到Wi-Fi列表数据事件。

**起始版本：**  1.0.4

**需要权限：**  在module.json5文件中声明**ohos.permission.GET\_WIFI\_INFO**。

**参数：**

<a name="table1842094839141614"></a>
<table><thead align="left"><tr id="row1663458797141614"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row2062381666141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">监听获取到Wi-Fi列表数据事件的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

<a name="table846982846141614"></a>
<table><thead align="left"><tr id="row1787068208141614"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1265891834141614"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">wifiList</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Array&lt;<a href="#wifiinfo">WifiInfo</a>&gt;</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">Wi-Fi列表数据。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.onGetWifiList(
  function (res) {
    console.log('onGetWifiList res = ' + JSON.stringify(res.wifiList));
  }
);
```

## has.offGetWifiList<a name="hasoffgetwifilist"></a>

has.offGetWifiList\(function callback\)

移除获取到Wi-Fi列表数据事件的监听函数。

**起始版本：**  1.0.4

**需要权限：**  在module.json5文件中声明**ohos.permission.GET\_WIFI\_INFO**。

**参数：**

<a name="table39524914141614"></a>
<table><thead align="left"><tr id="row964529315141614"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row40767110141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">取消监听获取到Wi-Fi列表数据事件的回调函数，不传此参数则移除所有监听函数。</td>
</tr>
</tbody>
</table>

**示例：**

```
let listener = function (res) {
  console.log('onGetWifiList res = ' + JSON.stringify(res));
};
has.onGetWifiList(listener);
has.offGetWifiList(listener);
has.offGetWifiList();
```

## has.getWifiList<a name="hasgetwifilist"></a>

has.getWifiList\(Object object\)

请求获取Wi-Fi列表。

**起始版本：**  1.0.4

**需要权限**：

1.  在module.json5文件中声明**ohos.permission.GET\_WIFI\_INFO**、**ohos.permission.SET\_WIFI\_INFO**、**ohos.permission.LOCATION**、**ohos.permission.APPROXIMATELY\_LOCATION。**
2.  使用[has.authorize\(\)](授权-6.md#hasauthorize)中申请[scope.userLocation](授权.md#scope-列表)。

**参数：**

参数为Object对象，包括以下字段。

<a name="table575153028141614"></a>
<table><thead align="left"><tr id="row108219193141614"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row393935735141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1492912055141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1542240678141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.getWifiList({
  success(res) {
    console.log('getWifiList success res = ' + JSON.stringify(res));
  },
  fail(res) {
    console.log('getWifiList fail error = ' + JSON.stringify(res));
  },
  complete() {
    console.log('getWifiList complete');
  }
});
```

## has.getConnectedWifi<a name="hasgetconnectedwifi"></a>

has.getConnectedWifi\(Object object\)

获取已连接中的Wi-Fi信息。

**起始版本：**  1.0.4

**需要权限**：

1.  在module.json5文件中声明**ohos.permission.GET\_WIFI\_INFO**、**ohos.permission.SET\_WIFI\_INFO**、**ohos.permission.LOCATION**、**ohos.permission.APPROXIMATELY\_LOCATION。**
2.  使用[has.authorize\(\)](授权-6.md#hasauthorize)中申请[scope.userLocation](授权.md#scope-列表)。

**参数：**

参数为Object对象，包括以下字段。

<a name="table340649917141614"></a>
<table><thead align="left"><tr id="row978601804141614"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row102584161141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">partialInfo</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">是否需要返回部分Wi-Fi信息，默认false。设置为true时返回的WifiInfo只包含SSID和BSSID字段。</td>
</tr>
<tr id="row250549550141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row131148616141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row249278298141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**success返回值：**

<a name="table1827326808141614"></a>
<table><thead align="left"><tr id="row1652463642141614"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1403171980141614"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">wifi</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 "><a href="#wifiinfo">WifiInfo</a></td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">Wi-Fi信息。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.getConnectedWifi({
  success(res) {
    console.log('getConnectedWifi success res = ' + JSON.stringify(res.wifi));
  },
  fail(res) {
    console.log('getConnectedWifi fail res = ' + JSON.stringify(res));
  },
  complete() {
    console.log('getConnectedWifi complete');
  }
});
```

## has.connectWifi<a name="hasconnectwifi"></a>

has.connectWifi\(Object object\)

连接Wi-Fi。若已知Wi-Fi信息，可以直接使用该接口连接。

**起始版本：**  1.0.4

**需要权限**：

1.  在module.json5文件中声明**ohos.permission.GET\_WIFI\_INFO**、**ohos.permission.SET\_WIFI\_INFO**、**ohos.permission.LOCATION**、**ohos.permission.APPROXIMATELY\_LOCATION。**
2.  使用[has.authorize\(\)](授权-6.md#hasauthorize)中申请[scope.userLocation](授权.md#scope-列表)。

**参数：**

参数为Object对象，包括以下字段。

<a name="table1527160035141614"></a>
<table><thead align="left"><tr id="row673854917141614"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row492734004141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">SSID</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">Wi-Fi设备 SSID。</td>
</tr>
<tr id="row1937479360141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">BSSID</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">Wi-Fi设备 BSSID。</td>
</tr>
<tr id="row1490708303141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">password</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">Wi-Fi设备的密码。</td>
</tr>
<tr id="row363247158141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">manual</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">跳转到系统设置页进行连接，默认值为false。</td>
</tr>
<tr id="row801721766141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1064474233141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1610283726141614"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.connectWifi({
  SSID: 'SSID',
  BSSID: 'BSSID',
  password: 'password',
  success(res) {
    console.log('connectWifi success res = ' + JSON.stringify(res));
  },
  fail(res) {
    console.log('connectWifi fail error = ' + JSON.stringify(res));
  },
  complete() {
    console.log('connectWifi complete');
  }
});
```

## WifiInfo<a name="wifiinfo"></a>

Wifi信息。

**起始版本：**  1.0.4

<a name="table1418538909141614"></a>
<table><thead align="left"><tr id="row673722766141614"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row418230191141614"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">SSID</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">Wi-Fi的SSID。</td>
</tr>
<tr id="row1606611165141614"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">BSSID</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">Wi-Fi的BSSID，随机设备地址。</td>
</tr>
<tr id="row504854508141614"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">secure</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">Wi-Fi是否安全，无效加密类型和开放加密类型为不安全。</td>
</tr>
<tr id="row425770627141614"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">signalStrength</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">Wi-Fi信号强度，取值范围0-1。</td>
</tr>
<tr id="row8978960141614"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">frequency</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">Wi-Fi频段单位MHz。</td>
</tr>
</tbody>
</table>


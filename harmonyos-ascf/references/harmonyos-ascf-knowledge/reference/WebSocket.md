# WebSocket<a name="ZH-CN_TOPIC_0000002547442953"></a>

-   [has.connectSocket](#hasconnectsocket)
-   [has.sendSocketMessage](#hassendsocketmessage)
-   [has.onSocketOpen](#hasonsocketopen)
-   [has.onSocketMessage](#hasonsocketmessage)
-   [has.onSocketError](#hasonsocketerror)
-   [has.onSocketClose](#hasonsocketclose)
-   [has.closeSocket](#hasclosesocket)
-   [SocketTask](#sockettask)
    -   [SocketTask.send](#sockettasksend)
    -   [SocketTask.close](#sockettaskclose)
    -   [SocketTask.onOpen](#sockettaskonopen)
    -   [SocketTask.onClose](#sockettaskonclose)
    -   [SocketTask.onError](#sockettaskonerror)
    -   [SocketTask.onMessage](#sockettaskonmessage)

## has.connectSocket<a name="hasconnectsocket"></a>

has.connectSocket\(Object object\): SocketTask

创建新的WebSocket连接。

>![](public_sys-resources/icon-note.gif) **说明：** 
>-   开发者服务器接口地址，必须是wss协议，并在HarmonyOS开发者中心完成[服务器域名配置](https://developer.huawei.com/consumer/cn/doc/atomic-guides/agc-help-harmonyos-server-domain)。
>-   如果没有全局实例的话，会生成一个对应的全局实例。可以通过 has.sendSocketMessage 进行消息发送。
>-   一个元服务内，最多同时存在5个全局实例。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table1798897751141613"></a>
<table><thead align="left"><tr id="row2130710741141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">属性</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row2105069195141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">url</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">服务器wss接口地址。</td>
</tr>
<tr id="row2021336946141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">header</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">HTTP Header，header中不能设置Referer。</td>
</tr>
<tr id="row682938387141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">protocols</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">Array&lt;string&gt;</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">子协议组。</td>
</tr>
<tr id="row1673294234141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1031621560141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1590536443141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**返回值：**

返回[SocketTask](#sockettask)对象，可以通过socketTask实例来操作socket。

**示例：**

```
has.connectSocket({
  url: 'ws://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
  header: {
    'content-type': 'application/json'
  },
  protocols: ['protocol1']
});
```

## has.sendSocketMessage<a name="hassendsocketmessage"></a>

has.sendSocketMessage\(Object object\)

通过已连接成功的WebSocket连接发送数据。

需要先调用has.connectSocket，并在has.onSocketOpen接收到回调之后才能发送，否则会发送失败。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table1786072209141613"></a>
<table><thead align="left"><tr id="row276904697141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1247185277141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">data</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string | ArrayBuffer</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p297517539141613"><a name="p297517539141613"></a><a name="p297517539141613"></a>发送的内容。</p>
<p id="p2083358478141613"><a name="p2083358478141613"></a><a name="p2083358478141613"></a>从1.0.3版本开始，支持发送ArrayBuffer类型数据。</p>
</td>
</tr>
<tr id="row1100672074141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1175174908141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1769359349141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.sendSocketMessage({
  data: 'Hello'
});
```

## has.onSocketOpen<a name="hasonsocketopen"></a>

has.onSocketOpen\(function callback\)

订阅WebSocket连接打开事件回调。

**起始版本：**  1.0.0

**参数：**

<a name="table1799467296141613"></a>
<table><thead align="left"><tr id="row153012290141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1336872966141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">WebSocket连接打开事件的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

<a name="table1229323393141613"></a>
<table><thead align="left"><tr id="row1617092086141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1883546300141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">header</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">连接成功的HTTP响应Header。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.onSocketOpen((res) => {
  console.info('onSocketOpen success: ', res);
})
```

## has.onSocketMessage<a name="hasonsocketmessage"></a>

has.onSocketMessage\(function callback\)

订阅WebSocket接收到服务器的消息事件回调。

**起始版本：**  1.0.0

**参数：**

<a name="table175901297141613"></a>
<table><thead align="left"><tr id="row175469695141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1674651209141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">WebSocket接收到服务器的消息事件的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

<a name="table197817587141613"></a>
<table><thead align="left"><tr id="row1101693098141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1811423720141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">data</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string | ArrayBuffer</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1067394374141613"><a name="p1067394374141613"></a><a name="p1067394374141613"></a>服务器返回的消息。</p>
<p id="p2039359788141613"><a name="p2039359788141613"></a><a name="p2039359788141613"></a>从1.0.3版本开始，支持接受ArrayBuffer类型数据。</p>
</td>
</tr>
</tbody>
</table>

**示例：**

```
has.onSocketMessage(message => {
  console.log('socket message:', message);
});
```

## has.onSocketError<a name="hasonsocketerror"></a>

has.onSocketError\(function callback\)

订阅WebSocket错误事件回调。

**起始版本：**  1.0.0

**参数：**

<a name="table1002333044141613"></a>
<table><thead align="left"><tr id="row645736878141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row885578208141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">WebSocket错误事件的回调函数。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.onSocketError(error => {
  console.error('socket error:', error);
});
```

## has.onSocketClose<a name="hasonsocketclose"></a>

has.onSocketClose\(function callback\)

订阅WebSocket连接关闭事件回调。

**起始版本：**  1.0.0

**参数：**

<a name="table2021154981141613"></a>
<table><thead align="left"><tr id="row931875295141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1894937251141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">WebSocket连接关闭事件的回调函数。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.onSocketClose(() => {
  console.log('onSocketClose success');
});
```

## has.closeSocket<a name="hasclosesocket"></a>

has.closeSocket\(Object object\)

关闭WebSocket连接。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table1013177233141613"></a>
<table><thead align="left"><tr id="row195287524141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">属性</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1792624100141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">code</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1000（表示正常关闭连接）</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">关闭连接的状态号。</td>
</tr>
<tr id="row475330566141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">reason</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">连接被关闭的原因。</td>
</tr>
<tr id="row410583519141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row319069138141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row66796221141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.connectSocket({
  url: 'ws://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
});
has.onSocketOpen(function () {
  has.closeSocket();
});
has.onSocketClose(function (res) {
  console.log('onSocketClose success');
});
```

## SocketTask<a name="sockettask"></a>

### SocketTask.send<a name="sockettasksend"></a>

SocketTask.send\(Object object\)

通过WebSocket连接发送数据。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table135074054141613"></a>
<table><thead align="left"><tr id="row2099001115141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1172172222141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">data</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string | ArrayBuffer</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1359396001141613"><a name="p1359396001141613"></a><a name="p1359396001141613"></a>需要发送的内容。</p>
<p id="p623271042141613"><a name="p623271042141613"></a><a name="p623271042141613"></a>从1.0.3版本开始，支持发送ArrayBuffer类型数据。</p>
</td>
</tr>
<tr id="row1615626950141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1703305061141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1744971830141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
let socketTask = has.connectSocket({
  url: 'ws://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
  header: {
    'content-type': 'application/json'
  },
  protocols: ['protocol1'],
  method: 'GET',
  success: function () {
    console.debug('on socketTask connect success callback receive');
  }
});
socketTask.send({
  data: 'this is a send message',
  success(res) {
    console.debug('socket send message success, ' + JSON.stringify(res));
  },
  fail(res) {
    console.debug('socket send message error, ' + JSON.stringify(res));
  },
  complete() {
    console.debug('socket send message complete');
  }
});
```

### SocketTask.close<a name="sockettaskclose"></a>

SocketTask.close\(Object object\)

关闭WebSocket连接。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table275739922141613"></a>
<table><thead align="left"><tr id="row1039753654141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1637331536141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">code</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1000</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p360935054141613"><a name="p360935054141613"></a><a name="p360935054141613"></a>关闭连接的状态码，用于标识连接被关闭的原因。</p>
<p id="p2100294688141613"><a name="p2100294688141613"></a><a name="p2100294688141613"></a>- 1000：正常关闭连接。</p>
<p id="p1181626028141613"><a name="p1181626028141613"></a><a name="p1181626028141613"></a>- 1006：webSocket发生错误，关闭连接。</p>
</td>
</tr>
<tr id="row1728205450141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">reason</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">可读的字符串，表示连接被关闭的原因。</td>
</tr>
<tr id="row1721503613141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1969543919141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1256077772141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
let socketTask = has.connectSocket({
  url: 'ws://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
  header: {
    'content-type': 'application/json'
  },
  protocols: ['protocol1'],
  method: 'GET',
  success: function () {
    console.debug('on socketTask connect success callback receive');
  }
});
socketTask.close();
```

### SocketTask.onOpen<a name="sockettaskonopen"></a>

SocketTask.onOpen\(function callback\)

监听WebSocket连接打开事件。

**起始版本：**  1.0.0

**参数：**

<a name="table1921017690141613"></a>
<table><thead align="left"><tr id="row190195710141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row421442659141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">WebSocket连接打开事件的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

<a name="table465641322141613"></a>
<table><thead align="left"><tr id="row58828667141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1055809949141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">header</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">连接成功的HTTP响应Header。</td>
</tr>
</tbody>
</table>

**示例：**

```
let socketTask = has.connectSocket({
  url: 'ws://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
  header: {
    'content-type': 'application/json'
  },
  protocols: ['protocol1'],
  method: 'GET',
  success: function () {
    console.debug('on socketTask connect success callback receive');
  }
});
socketTask.onOpen(function (res) {
  console.debug('on socketTask open receive: res=' + JSON.stringify(res));
});
```

### SocketTask.onClose<a name="sockettaskonclose"></a>

SocketTask.onClose\(function callback\)

监听WebSocket连接关闭事件。

**起始版本：**  1.0.0

**参数：**

<a name="table799046333141613"></a>
<table><thead align="left"><tr id="row1604578782141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1337240631141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">WebSocket连接关闭事件的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

<a name="table1207746138141613"></a>
<table><thead align="left"><tr id="row652158778141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1117360563141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">code</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">关闭连接的状态码，用于标识连接被关闭的原因。</td>
</tr>
<tr id="row429448120141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">reason</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">一个可读的字符串，表示连接被关闭的原因。</td>
</tr>
</tbody>
</table>

**示例：**

```
let socketTask = has.connectSocket({
  url: 'ws://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
  header: {
    'content-type': 'application/json'
  },
  protocols: ['protocol1'],
  method: 'GET',
  success: function () {
    console.debug('on socketTask connect success callback receive');
  }
});
socketTask.onClose(function (res) {
  console.debug('on socketTask close receive, res=' + JSON.stringify(res));
});
```

### SocketTask.onError<a name="sockettaskonerror"></a>

SocketTask.onError\(function callback\)

监听 WebSocket 错误事件。

**起始版本：**  1.0.0

**参数：**

<a name="table1651944524141613"></a>
<table><thead align="left"><tr id="row1168648319141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row841912450141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">WebSocket错误事件的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

<a name="table1513571072141613"></a>
<table><thead align="left"><tr id="row221238062141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1732561297141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">errMsg</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">错误信息。</td>
</tr>
</tbody>
</table>

**示例：**

```
let socketTask = has.connectSocket({
  url: 'ws://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
  header: {
    'content-type': 'application/json'
  },
  protocols: ['protocol1'],
  method: 'GET',
  success: function () {
    console.debug('on socketTask connect success callback receive');
  }
});
socketTask.onError(function (res) {
  console.debug('on socketTask error receive, res=' + JSON.stringify(res));
});
```

### SocketTask.onMessage<a name="sockettaskonmessage"></a>

SocketTask.onMessage\(function callback\)

监听WebSocket接收到服务器的消息事件。

**起始版本：**  1.0.0

**参数：**

<a name="table662058341141613"></a>
<table><thead align="left"><tr id="row107353402141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row282721258141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">callback</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">WebSocket接收到服务器消息事件的回调函数。</td>
</tr>
</tbody>
</table>

**callback返回值：**

<a name="table1082845154141613"></a>
<table><thead align="left"><tr id="row408066814141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row265391084141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">data</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string | ArrayBuffer</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p2136702862141613"><a name="p2136702862141613"></a><a name="p2136702862141613"></a>服务器返回的消息。</p>
<p id="p397139775141613"><a name="p397139775141613"></a><a name="p397139775141613"></a>从1.0.3版本开始，支持接收ArrayBuffer类型数据。</p>
</td>
</tr>
</tbody>
</table>

**示例：**

```
let socketTask = has.connectSocket({
  url: 'ws://www.example.com', // 此处仅为样例，请开发者更换为可用接口地址
  header: {
    'content-type': 'application/json'
  },
  protocols: ['protocol1'],
  method: 'GET',
  success: function () {
    console.debug('on socketTask connect success callback receive');
  }
});
socketTask.onMessage(function (res) {
  console.debug('on socketTask message receive, res=' + JSON.stringify(res));
});
```


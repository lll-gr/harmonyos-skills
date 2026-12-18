# Tab Bar<a name="ZH-CN_TOPIC_0000002547442947"></a>

-   [has.showTabBar](#hasshowtabbar)
-   [has.setTabBarBadge](#hassettabbarbadge)
-   [has.removeTabBarBadge](#hasremovetabbarbadge)
-   [has.hideTabBar](#hashidetabbar)
-   [has.showTabBarRedDot](#hasshowtabbarreddot)
-   [has.hideTabBarRedDot](#hashidetabbarreddot)
-   [has.setTabBarStyle](#hassettabbarstyle)
-   [has.setTabBarItem](#hassettabbaritem)

## has.showTabBar<a name="hasshowtabbar"></a>

has.showTabBar\(Object object\)

显示tabBar。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table1869184803141613"></a>
<table><thead align="left"><tr id="row631088816141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row256478415141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1585441048141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1006755474141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.showTabBar({
  success: function (res) {
    console.log('showTabBar回调成功：' + JSON.stringify(res));
  },
  fail: function (res) {
    console.log('showTabBar回调失败：' + JSON.stringify(res));
  },
  complete: function (res) {
    console.log('showTabBar回调完成：' + JSON.stringify(res));
  }
});
```

## has.setTabBarBadge<a name="hassettabbarbadge"></a>

has.setTabBarBadge\(Object object\)

添加文本到tabBar某一项的右上角。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table1390108831141613"></a>
<table><thead align="left"><tr id="row517246204141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1742642747141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">index</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tabBar的哪一项，从左边算起，起始index为0。</td>
</tr>
<tr id="row965691015141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">text</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p372726596141613"><a name="p372726596141613"></a><a name="p372726596141613"></a>显示的文本，超 4个字符长度则显示成&middot;&middot;&middot;</p>
<p id="p2056478496141613"><a name="p2056478496141613"></a><a name="p2056478496141613"></a><strong id="b1359866393141613"><a name="b1359866393141613"></a><a name="b1359866393141613"></a>注意：</strong></p>
<p id="p1434597096141613"><a name="p1434597096141613"></a><a name="p1434597096141613"></a>1. 中文字符、英文字符占一个字符。</p>
<p id="p199979181141613"><a name="p199979181141613"></a><a name="p199979181141613"></a>2. 若text传入空字符串""，则tabbar指定项右上角不会显示红色角标。</p>
</td>
</tr>
<tr id="row1366856374141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1296104580141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row412242200141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.setTabBarBadge({
  index: 1,
  text: '123',
  success: function (res) {
    console.log('setTabBarBadge 回调成功：' + JSON.stringify(res));
  },
  fail: function (res) {
    console.log('setTabBarBadge 回调失败：' + JSON.stringify(res));
  },
  complete: function (res) {
    console.log('setTabBarBadge 回调完成：' + JSON.stringify(res));
  }
});
```

## has.removeTabBarBadge<a name="hasremovetabbarbadge"></a>

has.removeTabBarBadge\(Object object\)

移除 tabBar 某一项右上角的文本。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table1848213719141613"></a>
<table><thead align="left"><tr id="row1859696230141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1950186025141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">index</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tabBar的哪一项，从左边算起，起始index为0。</td>
</tr>
<tr id="row807948900141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row849593393141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row2124057966141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.removeTabBarBadge({
  index: 1,
  success(res) {
    console.log('removeTabBarBadge 回调成功：' + JSON.stringify(res));
  },
  fail(res) {
    console.log('removeTabBarBadge 回调失败：' + JSON.stringify(res));
  },
  complete(res) {
    console.log('removeTabBarBadge 回调完成：' + JSON.stringify(res));
  }
});
```

## has.hideTabBar<a name="hashidetabbar"></a>

has.hideTabBar\(Object object\)

隐藏tabBar。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table294597820141613"></a>
<table><thead align="left"><tr id="row208994182141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">参数</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row414006548141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row474427972141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1945473381141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.hideTabBar({
  success: function (res) {
    console.log('hideTabBar 回调成功：' + JSON.stringify(res));
  },
  fail: function (res) {
    console.log('hideTabBar 回调失败：' + JSON.stringify(res));
  },
  complete: function (res) {
    console.log('hideTabBar 回调完成：' + JSON.stringify(res));
  }
});
```

## has.showTabBarRedDot<a name="hasshowtabbarreddot"></a>

has.showTabBarRedDot \(Object object\)

显示tabBar某一项的右上角的红点。

**起始版本：**  1.0.15

**参数：**

参数为Object对象，包括以下字段。

<a name="table879440224141613"></a>
<table><thead align="left"><tr id="row1840487114141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row106804869141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">index</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tabBar的哪一项，从左边算起，起始index为0。</td>
</tr>
<tr id="row1368097146141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row1094475012141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row170770711141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.showTabBarRedDot({
  index: 0,
  success: function (res) {
    console.log('showTabBarRedDot回调成功：' + JSON.stringify(res));
  },
  fail: function (res) {
    console.log('showTabBarRedDot回调失败：' + JSON.stringify(res));
  },
  complete: function (res) {
    console.log('showTabBarRedDot回调完成：' + JSON.stringify(res));
  }
});
```

## has.hideTabBarRedDot<a name="hashidetabbarreddot"></a>

has.hideTabBarRedDot \(Object object\)

隐藏tabBar某一项的右上角的红点。

**起始版本：**  1.0.15

**参数：**

参数为Object对象，包括以下字段。

<a name="table875114753141613"></a>
<table><thead align="left"><tr id="row613381089141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row138579004141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">index</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tabBar的哪一项，从左边算起，起始index为0。</td>
</tr>
<tr id="row572543753141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row90446320141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row1209654459141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.hideTabBarRedDot({
  index: 0,
  success: function (res) {
    console.log('hideTabBarRedDot回调成功：' + JSON.stringify(res));
  },
  fail: function (res) {
    console.log('hideTabBarRedDot回调失败：' + JSON.stringify(res));
  },
  complete: function (res) {
    console.log('hideTabBarRedDot回调完成：' + JSON.stringify(res));
  }
});
```

## has.setTabBarStyle<a name="hassettabbarstyle"></a>

has.setTabBarStyle \(Object object\)

动态设置tabBar的整体样式。

**起始版本：**  1.0.15

**参数：**

参数为Object对象，包括以下字段。

<a name="table1886821444141613"></a>
<table><thead align="left"><tr id="row526784145141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row2042145888141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">color</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tab上的文字默认颜色，HexColor。</td>
</tr>
<tr id="row1163273540141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">selectedColor</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tab上的文字选中时的颜色，HexColor。</td>
</tr>
<tr id="row937830198141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">backgroundColor</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tab的背景色，HexColor。</td>
</tr>
<tr id="row1400665654141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">borderStyle</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tabBar上边框的颜色，仅支持 black/white。</td>
</tr>
<tr id="row1415419853141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row470229311141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row990469259141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.setTabBarStyle({
  color: '#FF0000',
  success: function (res) {
    console.log('setTabBarStyle回调成功：' + JSON.stringify(res));
  },
  fail: function (res) {
    console.log('setTabBarStyle回调失败：' + JSON.stringify(res));
  },
  complete: function (res) {
    console.log('setTabBarStyle回调完成：' + JSON.stringify(res));
  }
});
```

## has.setTabBarItem<a name="hassettabbaritem"></a>

has.setTabBarItem \(Object object\)

动态设置tabBar某一项的内容。

**起始版本：**  1.0.15

**参数：**

参数为Object对象，包括以下字段。

<a name="table1613981126141613"></a>
<table><thead align="left"><tr id="row1972179959141613"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1406184952141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">index</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tabBar的哪一项，从左边算起，起始index为0。</td>
</tr>
<tr id="row2016925840141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">text</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">tab上的按钮文字。</td>
</tr>
<tr id="row1539301296141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">iconPath</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">图片路径，icon大小限制为40kb，建议尺寸为81px * 81px，不支持网络图片。</td>
</tr>
<tr id="row1648733620141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">selectedIconPath</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">选中时的图片路径，icon大小限制为40kb，建议尺寸为81px * 81px，不支持网络图片。</td>
</tr>
<tr id="row499593154141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">success</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用成功的回调函数。</td>
</tr>
<tr id="row701178875141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">fail</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用失败的回调函数。</td>
</tr>
<tr id="row714403938141613"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">complete</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">接口调用结束的回调函数（调用成功、失败都会执行）。</td>
</tr>
</tbody>
</table>

**示例：**

```
has.setTabBarItem({
  index: 1,
  text: 'text',
  success: function (res) {
    console.log('setTabBarItem回调成功：' + JSON.stringify(res));
  },
  fail: function (res) {
    console.log('setTabBarItem回调失败：' + JSON.stringify(res));
  },
  complete: function (res) {
    console.log('setTabBarItem回调完成：' + JSON.stringify(res));
  }
});
```


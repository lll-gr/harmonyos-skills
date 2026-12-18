# Page<a name="ZH-CN_TOPIC_0000002547442905"></a>

-   [Page](#page-1)
    -   [onLoad](#onload)
    -   [onPageScroll](#onpagescroll)
    -   [onTabItemTap](#ontabitemtap)
    -   [getTabBar](#gettabbar)
    -   [onShareAppMessage](#onshareappmessage)
    -   [使用page注册页面](#使用page注册页面)
    -   [使用Component注册页面](#使用component注册页面)

-   [getCurrentPages](#getcurrentpages)

ASCF框架中，可以[使用page注册页面](#使用page注册页面)，也可以[使用Component注册页面](#使用component注册页面)。

## Page<a name="page-1"></a>

Page\(Object object\)

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table183907061141612"></a>
<table><thead align="left"><tr id="row115429609141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">属性</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1803751590141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">data</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">页面的初始数据。</td>
</tr>
<tr id="row8052083141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">options</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">页面的组件选项，同<a href="Component.md">Component</a>中的options。</td>
</tr>
<tr id="row1382244290141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onLoad</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">生命周期回调（监听页面加载）。</td>
</tr>
<tr id="row70958791141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onShow</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">生命周期回调（监听页面显示）。</td>
</tr>
<tr id="row1943315357141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onReady</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">生命周期回调（监听页面初次渲染完成）。</td>
</tr>
<tr id="row1310489418141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onHide</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">生命周期回调（监听页面隐藏）。</td>
</tr>
<tr id="row331050587141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onUnload</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">生命周期回调（监听页面卸载）。</td>
</tr>
<tr id="row1047339695141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onPullDownRefresh</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">监听用户下拉动作。</td>
</tr>
<tr id="row539284400141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onReachBottom</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">页面上拉触底事件的处理函数。</td>
</tr>
<tr id="row225171799141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onPageScroll</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">页面滚动触发事件的处理函数。</td>
</tr>
<tr id="row1296871681141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onTabItemTap</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">当前是 tab 页时，点击 tab 时触发。</td>
</tr>
<tr id="row493450089141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">getTabBar</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p46398213141612"><a name="p46398213141612"></a><a name="p46398213141612"></a>获取自定义tabBar实例。</p>
<p id="p450365601141612"><a name="p450365601141612"></a><a name="p450365601141612"></a><strong id="b2051817840141612"><a name="b2051817840141612"></a><a name="b2051817840141612"></a>起始版本：</strong> 1.0.10</p>
</td>
</tr>
<tr id="row637663633141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 "><a href="#onshareappmessage">onShareAppMessage</a></td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1711413755141612"><a name="p1711413755141612"></a><a name="p1711413755141612"></a>用户点击右上角menubar。</p>
<p id="p665791728141612"><a name="p665791728141612"></a><a name="p665791728141612"></a><strong id="b885829169141612"><a name="b885829169141612"></a><a name="b885829169141612"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row805569803141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">其他</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">any</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">开发者可以添加任意的函数或数据到 Object 参数中，在页面的函数中用 this 访问。</td>
</tr>
</tbody>
</table>

### onLoad<a name="onload"></a>

onLoad\(Object query\)

页面加载时触发。一个页面只会调用一次，可以在 onLoad 的参数中获取打开当前页面路径中的参数。

**起始版本：**  1.0.0

**参数：**

<a name="table1646847462141612"></a>
<table><thead align="left"><tr id="row469755179141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row287995567141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">query</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">Object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p1577643189141612"><a name="p1577643189141612"></a><a name="p1577643189141612"></a>query 来源于 has.navigateTo 和 has.redirectTo 等接口 url 字段的参数部分（例如：path?key1=value1&amp;key2=value2）。</p>
<p id="p1000577784141612"><a name="p1000577784141612"></a><a name="p1000577784141612"></a>基础库会将该部分字符串内容解析为 Object。</p>
</td>
</tr>
</tbody>
</table>

### onPageScroll<a name="onpagescroll"></a>

onPageScroll\(Object object\)

监听用户滑动页面事件。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table715851949141612"></a>
<table><thead align="left"><tr id="row151203153141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">属性</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row2063268892141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">scrollTop</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">Number</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">页面在垂直方向已滚动的距离（单位px）。</td>
</tr>
</tbody>
</table>

### onTabItemTap<a name="ontabitemtap"></a>

onTabItemTap\(Object item\)

点击 tab 时触发。

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table1499514531141612"></a>
<table><thead align="left"><tr id="row347220946141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1795010008141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">index</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">String</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">被点击tabItem的序号，从0开始。</td>
</tr>
<tr id="row629567698141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">pagePath</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">String</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">被点击tabItem的页面路径。</td>
</tr>
<tr id="row1851757109141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">text</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">String</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">被点击tabItem的按钮文字。</td>
</tr>
</tbody>
</table>

**示例：**

```
Page({
  onTabItemTap(item) {
    console.info(item.index);
    console.info(item.pagePath);
    console.info(item.text);
  }
});
```

### getTabBar<a name="gettabbar"></a>

getTabBar\(\)

获取自定义 tabBar 实例。

**起始版本：**  1.0.10

示例：

```
Page({
  onShow() {
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({ selected: 1 });
    }
  }
});
```

### onShareAppMessage<a name="onshareappmessage"></a>

onShareAppMessage\(Object object\)

监听用户点击页面内转发按钮（button 组件 open-type="share"）或右上角menubar的行为，并自定义转发内容。

**起始版本：**  1.0.16

**注意事项：**  不支持在onShareAppMessage里面调用系统同步接口。

**依赖关系：**  HarmonyOS SDK版本≥6.0.0\(20\) 且 ROM版本 ≥ 6.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table1242370241141612"></a>
<table><thead align="left"><tr id="row1649966277141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row1716339148141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">webViewUrl</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">String</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">页面中包含web-view组件时，返回当前web-view的url。</td>
</tr>
</tbody>
</table>

**返回值**：

返回系统信息的Object对象，包括以下字段。

<a name="table613540636141612"></a>
<table><thead align="left"><tr id="row1730084649141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">名称</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row282031141141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">title</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">默认值为当前元服务名称。</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">转发标题</td>
</tr>
<tr id="row397203642141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">path</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">当前页面path ，必须是以 / 开头的完整路径。</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">转发路径</td>
</tr>
</tbody>
</table>

**示例：**

```
Page({
  onShareAppMessage() {
    return {
      title: '自定义转发标题',
      path: '/page/user?id=123'
    }
  }
});
```

### 使用page注册页面<a name="使用page注册页面"></a>

```
// index.js
Page({
  data: {
    text: 'This is page data.'
  },
  onLoad: function(options) {
    // 页面创建时执行
  },
  onShow: function() {
    // 页面显示时执行
  },
  onReady: function() {
    // 页面首次渲染完成时执行
  },
  onHide: function() {
    // 页面隐藏时执行
  },
  onUnload: function() {
    // 页面销毁时执行
  },
  onPullDownRefresh: function() {
    // 下拉刷新时执行
  },
  onReachBottom: function() {
    // 页面到达底部时执行
  },
  onPageScroll: function() {
    // 页面滚动时执行
  },
  onTabItemTap(item) {
    // tabBar 点击切换时执行
  },
  // 事件回调
  handleTap: function() {
    this.setData(
      {
        text: 'new text'
      },
      function() {
        // setData 更新完界面后触发
      }
    );
  },
  // 其他自定义数据
  extraData: {
    hi: 'extra data'
  }
});
```

### 使用Component注册页面<a name="使用component注册页面"></a>

使用 Component 构造页面，可以使用 Component 更多的特性，如 behaviors 等。

>![](public_sys-resources/icon-note.gif) **说明：** 
>自定义方法和页面生命周期需要在methods中定义。

```
Component({
  data: {
    text: 'page data'
  },
  methods: {
    onLoad: function(options) {
      // 页面创建时执行
    },
    onPullDownRefresh: function() {
      // 下拉刷新时执行
    },
    // 事件响应函数
    handleTap: function() {
      // ...
    }
  }
});
```

## getCurrentPages<a name="getcurrentpages"></a>

getCurrentPages\(\)

获取当前页面栈。数组最后一个元素为当前显示页面。

>![](public_sys-resources/icon-caution.gif) **注意：** 
>-   请勿尝试修改页面栈，否则会导致页面路由混乱。
>-   请勿在 App.onLaunch 和第一次 App.onShow 前调用 getCurrentPages\(\)，此时页面栈还没有生成。

**起始版本：**  1.0.0


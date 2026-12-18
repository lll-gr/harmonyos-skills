# App<a name="ZH-CN_TOPIC_0000002515883010"></a>

每个ASCF框架元服务都需要在 app.js 中调用App方法注册ASCF框架（并且仅能调用一次），并绑定生命周期回调函数、添加错误监听函数等。在Object参数中可以定义生命周期回调、全局数据、全局方法等。

**Object参数说明**

<a name="table1320325772141612"></a>
<table><thead align="left"><tr id="row1604508734141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">属性</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row653030344141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onLaunch</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">监听ASCF框架加载。ASCF框架初始化完成时触发，全局只触发一次。</td>
</tr>
<tr id="row1928080690141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onShow</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">监听ASCF框架显示，首次加载或切换到前台时触发。ASCF框架加载完后，或从后台切换到前台显示时触发。也可以使用has.onAppShow添加监听。参数：与has.onAppShow一致。</td>
</tr>
<tr id="row1320751980141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onHide</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">监听ASCF框架隐藏，切后台时触发。也可以使用has.onAppHide添加监听。</td>
</tr>
<tr id="row1850546692141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onError</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">监听未处理的报错。也可以使用has.onError绑定监听。参数：与has.onError一致。</td>
</tr>
<tr id="row937472130141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onPageNotFound</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">页面不存在的监听函数。</td>
</tr>
<tr id="row399416582141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">onLazyLoadError</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p96614430141612"><a name="p96614430141612"></a><a name="p96614430141612"></a>监听异步组件加载失败事件。</p>
<p id="p417070945141612"><a name="p417070945141612"></a><a name="p417070945141612"></a><strong id="b1656951251141612"><a name="b1656951251141612"></a><a name="b1656951251141612"></a>起始版本：</strong> 1.0.8</p>
</td>
</tr>
<tr id="row467321960141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">其他</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">any</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">开发者可以添加任意的函数或数据变量到Object参数中，可以使用this访问。</td>
</tr>
</tbody>
</table>

示例代码如下：

```
// app.js
App({
  onLaunch(options) {
    // ascf加载完时触发
  },
  onShow(options) {
    // 显示时触发
  },
  onHide() {
    // 隐藏时触发
  },
  onError(msg) {
    console.error(msg);
  },
  globalData: 'global data'
});
```

整个ASCF框架共享同一个App实例，开发者可以通过getApp方法获取全局唯一的App实例。

```
// xxx.js
const app = getApp();
console.info(app.globalData); // global data
```


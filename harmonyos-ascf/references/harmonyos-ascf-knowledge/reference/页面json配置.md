# 页面json配置<a name="ZH-CN_TOPIC_0000002547442901"></a>

每一个ASCF框架页面也可以使用 .json 文件来对本页面的窗口表现进行配置。页面中配置项在当前页面会覆盖 app.json 的 window 中相同的配置项。文件内容为一个 JSON 对象，包含如下属性。

在app.json中配置如下属性将在所有页面生效，如果仅需个别页面生效，请在页面对应的.json文件中配置。

<a name="table1713195480141612"></a>
<table><thead align="left"><tr id="row884409197141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">属性</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row154339824141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">navigationBarBackgroundColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">HexColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#ffffff</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">导航栏背景颜色，如 #ffffff。</td>
</tr>
<tr id="row1927695798141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">navigationBarTextStyle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">black</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p351186866141612"><a name="p351186866141612"></a><a name="p351186866141612"></a>导航栏标题颜色。</p>
<p id="p1738427025141612"><a name="p1738427025141612"></a><a name="p1738427025141612"></a>当API version 12时，仅当navigationStyle = "custom"时，可设置black或white，其他情况仅支持black。</p>
<p id="p1965872899141612"><a name="p1965872899141612"></a><a name="p1965872899141612"></a>当API version 13及以上时，可设置成black或white。</p>
</td>
</tr>
<tr id="row1696275439141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">navigationBarTitleText</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">导航栏标题文字内容。</td>
</tr>
<tr id="row850959339141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">navigationStyle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">default</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2011933574141612"><a name="p2011933574141612"></a><a name="p2011933574141612"></a>导航栏样式，仅支持以下值：</p>
<p id="p2083734642141612"><a name="p2083734642141612"></a><a name="p2083734642141612"></a>- default：默认样式。</p>
<p id="p2070474869141612"><a name="p2070474869141612"></a><a name="p2070474869141612"></a>- custom：自定义导航栏，只保留右上角胶囊按钮。</p>
</td>
</tr>
<tr id="row1891474371141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">backgroundColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">HexColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#ffffff</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">窗口的背景色。</td>
</tr>
<tr id="row168610910141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enablePullDownRefresh</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否开启当前页面下拉刷新。</td>
</tr>
<tr id="row1070683554141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">backgroundTextStyle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">dark</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">下拉loading的样式，仅支持dark/light。</td>
</tr>
<tr id="row398750334141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">onReachBottomDistance</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">50</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">页面上拉触底事件触发时距页面底部距离，单位为px。</td>
</tr>
<tr id="row763972168141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">disableScroll</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p885434656141612"><a name="p885434656141612"></a><a name="p885434656141612"></a>设置为true则页面整体不能上下滚动。</p>
<p id="p684410790141612"><a name="p684410790141612"></a><a name="p684410790141612"></a>只在页面配置中有效，无法在app.json中设置。</p>
</td>
</tr>
<tr id="row11613339141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">usingComponents</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Object</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">页面自定义组件配置。</td>
</tr>
</tbody>
</table>


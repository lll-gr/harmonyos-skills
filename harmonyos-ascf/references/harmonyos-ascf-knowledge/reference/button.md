# button<a name="ZH-CN_TOPIC_0000002515883030"></a>

-   [属性](#属性)
    -   [open-type属性合法值](#open-type属性合法值)
    -   [错误码信息](#错误码信息)

-   [示例](#示例)

按钮。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table1445677797141612"></a>
<table><thead align="left"><tr id="row1890751073141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row935940746141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">size</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">default</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1027524781141612"><a name="p1027524781141612"></a><a name="p1027524781141612"></a>按钮的大小。有效值如下：</p>
<p id="p1968061129141612"><a name="p1968061129141612"></a><a name="p1968061129141612"></a>default：默认大小</p>
<p id="p1744875749141612"><a name="p1744875749141612"></a><a name="p1744875749141612"></a>mini：小尺寸</p>
</td>
</tr>
<tr id="row296484423141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">default</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p768980090141612"><a name="p768980090141612"></a><a name="p768980090141612"></a>按钮的样式类型。有效值如下：</p>
<p id="p377289386141612"><a name="p377289386141612"></a><a name="p377289386141612"></a>primary：蓝色</p>
<p id="p7130927141612"><a name="p7130927141612"></a><a name="p7130927141612"></a>default：白色</p>
<p id="p1858614560141612"><a name="p1858614560141612"></a><a name="p1858614560141612"></a>warn：红色</p>
</td>
</tr>
<tr id="row1579070355141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">plain</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否镂空。</td>
</tr>
<tr id="row1112044336141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">disabled</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否禁用。</td>
</tr>
<tr id="row253497989141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">loading</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">文字前是否带 loading 图标。</td>
</tr>
<tr id="row1990009599141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">form-type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1992298093141612"><a name="p1992298093141612"></a><a name="p1992298093141612"></a>用于 <a href="form.md">form</a> 组件，点击分别会触发组件的 submit/reset 事件</p>
<p id="p54870046141612"><a name="p54870046141612"></a><a name="p54870046141612"></a>- submit：表单提交</p>
<p id="p18754593141612"><a name="p18754593141612"></a><a name="p18754593141612"></a>- reset：重置表单</p>
</td>
</tr>
<tr id="row932382848141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">open-type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">元服务开放的能力，有效值详见<a href="#open-type属性合法值">open-type属性合法值</a>。</td>
</tr>
<tr id="row148350573141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-class</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">button-hover</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">指定按钮按下去的样式类。当 hover-class="none" 时，没有点击态效果。</td>
</tr>
<tr id="row1525132387141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-stop-propagation</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否阻止本节点的祖先节点出现点击态。</td>
</tr>
<tr id="row641569609141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-start-time</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">20</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">按住后多久出现点击态，单位毫秒。</td>
</tr>
<tr id="row1163828632141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-stay-time</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">70</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">手指松开后点击态保留时间，单位毫秒。</td>
</tr>
<tr id="row656959548141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">app-bundle-name</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p442672336141612"><a name="p442672336141612"></a><a name="p442672336141612"></a>open-type=launchApp时有效，表示待启动Ability所在的应用Bundle名称。</p>
<p id="p1202389378141612"><a name="p1202389378141612"></a><a name="p1202389378141612"></a><strong id="b1470653733141612"><a name="b1470653733141612"></a><a name="b1470653733141612"></a>起始版本：</strong> 1.0.6</p>
</td>
</tr>
<tr id="row1842846510141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">app-module-name</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p46902344141612"><a name="p46902344141612"></a><a name="p46902344141612"></a>open-type=launchApp时有效，表示待启动Ability所属的模块名称。</p>
<p id="p545418947141612"><a name="p545418947141612"></a><a name="p545418947141612"></a><strong id="b1446782337141612"><a name="b1446782337141612"></a><a name="b1446782337141612"></a>起始版本：</strong> 1.0.6</p>
</td>
</tr>
<tr id="row1440790544141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">app-ability-name</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1934994476141612"><a name="p1934994476141612"></a><a name="p1934994476141612"></a>open-type=launchApp时有效，表示待启动Ability名称。</p>
<p id="p2037320146141612"><a name="p2037320146141612"></a><a name="p2037320146141612"></a><strong id="b15033496141612"><a name="b15033496141612"></a><a name="b15033496141612"></a>起始版本：</strong> 1.0.6</p>
</td>
</tr>
<tr id="row1077280900141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">app-parameters</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Object</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1472135811141612"><a name="p1472135811141612"></a><a name="p1472135811141612"></a>open-type=launchApp时有效，表示启动Ability时的自定义参数。</p>
<p id="p1311072855141612"><a name="p1311072855141612"></a><a name="p1311072855141612"></a><strong id="b246927313141612"><a name="b246927313141612"></a><a name="b246927313141612"></a>起始版本：</strong> 1.0.6</p>
</td>
</tr>
<tr id="row1095512161141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">activity-type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1730818210141612"><a name="p1730818210141612"></a><a name="p1730818210141612"></a>open-type=liveActivity时有效，表示子场景ID，当open-type=liveActivity时，该参数必填。取值参考<a href="https://developer.huawei.com/consumer/cn/doc/atomic-guides/push-as-timeline#section442012142311" target="_blank" rel="noopener noreferrer">服务动态场景模板</a>。</p>
<p id="p430500444141612"><a name="p430500444141612"></a><a name="p430500444141612"></a><strong id="b60611931141612"><a name="b60611931141612"></a><a name="b60611931141612"></a>起始版本：</strong> 1.0.20</p>
</td>
</tr>
<tr id="row663373523141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindgetphonenumber</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">获取用户手机号的回调，open-type="getPhoneNumber"时有效。</td>
</tr>
<tr id="row66074259141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindopensetting</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">打开授权设置页面后的回调，open-type="openSetting"时有效，回调数据与<a href="设置.md#hasopensetting">has.openSetting</a>返回的一致。</td>
</tr>
<tr id="row1504798489141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindlaunchapp</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1783959646141612"><a name="p1783959646141612"></a><a name="p1783959646141612"></a>打开应用成功时的回调，open-type="launchApp"时有效。</p>
<p id="p874597336141612"><a name="p874597336141612"></a><a name="p874597336141612"></a><strong id="b1551187537141612"><a name="b1551187537141612"></a><a name="b1551187537141612"></a>起始版本：</strong> 1.0.6</p>
</td>
</tr>
<tr id="row955004365141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindcreateliveactivity</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1575707342141612"><a name="p1575707342141612"></a><a name="p1575707342141612"></a>获取服务动态授权码的回调，open-type="liveActivity"时有效，event.detail = { code }。</p>
<p id="p274771922141612"><a name="p274771922141612"></a><a name="p274771922141612"></a><strong id="b574168381141612"><a name="b574168381141612"></a><a name="b574168381141612"></a>起始版本：</strong> 1.0.20</p>
</td>
</tr>
<tr id="row1030336827141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindgetphonenumberandrisklevel</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1972715655141612"><a name="p1972715655141612"></a><a name="p1972715655141612"></a>获取手机号和风险等级的回调，open-type="getPhoneNumberAndRiskLevel"时有效，event.detail = { code }。</p>
<p id="p282454052141612"><a name="p282454052141612"></a><a name="p282454052141612"></a><strong id="b375466124141612"><a name="b375466124141612"></a><a name="b375466124141612"></a>起始版本：</strong> 1.0.20</p>
</td>
</tr>
<tr id="row2096751424141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">binderror</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1469201960141612"><a name="p1469201960141612"></a><a name="p1469201960141612"></a>当使用开放能力发生错误时的回调，仅在opent-type为launchApp、liveActivity或getPhoneNumberAndRiskLevel时有效，event.detail = { errCode, errMsg }。</p>
<p id="p583098885141612"><a name="p583098885141612"></a><a name="p583098885141612"></a><strong id="b479230200141612"><a name="b479230200141612"></a><a name="b479230200141612"></a>起始版本：</strong> 1.0.6</p>
</td>
</tr>
</tbody>
</table>

### open-type属性合法值<a name="open-type属性合法值"></a>

<a name="table1229344209141612"></a>
<table><thead align="left"><tr id="row897665915141612"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">合法值</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">说明</th>
</tr>
</thead>
<tbody><tr id="row1379890874141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">getPhoneNumber</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">获取用户手机号码，当open-type等于该值时，为保障用户隐私，button组件采用同层渲染ArkUI原生functionalButton组件的方式实现。</td>
</tr>
<tr id="row731186170141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">openSetting</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">打开授权设置页面。</td>
</tr>
<tr id="row1742110536141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">launchApp</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 "><p id="p902689723141612"><a name="p902689723141612"></a><a name="p902689723141612"></a>打开应用，可以通过app-bundle-name，app-module-name，app-ability-name，app-parameters属性打开指定应用。当前只支持打开系统应用，或者在元服务跳转三方应用的场景下只能打开同系列开发者的应用，否则会遭到系统生态管控拦截，提示应用无法打开。</p>
<p id="p517422605141612"><a name="p517422605141612"></a><a name="p517422605141612"></a><strong id="b1347113873141612"><a name="b1347113873141612"></a><a name="b1347113873141612"></a>起始版本：</strong> 1.0.6</p>
</td>
</tr>
<tr id="row527125036141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">share</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 "><p id="p846335210141612"><a name="p846335210141612"></a><a name="p846335210141612"></a>触发用户分享，用户点击按钮后触发Page.onShareAppMessage事件，只支持分享首页。</p>
<p id="p607651216141612"><a name="p607651216141612"></a><a name="p607651216141612"></a><strong id="b993720048141612"><a name="b993720048141612"></a><a name="b993720048141612"></a>起始版本：</strong> 1.0.16 </p>
<p id="p338857890141612"><a name="p338857890141612"></a><a name="p338857890141612"></a><strong id="b2027120290141612"><a name="b2027120290141612"></a><a name="b2027120290141612"></a>依赖关系：</strong> HarmonyOS SDK版本≥6.0.0(20) 且ROM版本 ≥ 6.0.0。</p>
</td>
</tr>
<tr id="row1820583511141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">liveActivity</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 "><p id="p566770557141612"><a name="p566770557141612"></a><a name="p566770557141612"></a>获取服务动态授权码，用于<a href="向用户推送信息.md#推送服务动态">推送服务动态</a>。当open-type等于该值时，必须同时指定activity-type属性。</p>
<p id="p1209050131141612"><a name="p1209050131141612"></a><a name="p1209050131141612"></a><strong id="b2129284582141612"><a name="b2129284582141612"></a><a name="b2129284582141612"></a>起始版本：</strong> 1.0.20 </p>
<p id="p1300165559141612"><a name="p1300165559141612"></a><a name="p1300165559141612"></a><strong id="b1633096323141612"><a name="b1633096323141612"></a><a name="b1633096323141612"></a>依赖关系：</strong> HarmonyOS SDK版本≥6.0.0(20) 且ROM版本 ≥ 6.0.0。</p>
</td>
</tr>
<tr id="row354020594141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">getPhoneNumberAndRiskLevel</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 "><p id="p200225287141612"><a name="p200225287141612"></a><a name="p200225287141612"></a>获取手机号和风险等级。</p>
<p id="p1791203628141612"><a name="p1791203628141612"></a><a name="p1791203628141612"></a><strong id="b1649750254141612"><a name="b1649750254141612"></a><a name="b1649750254141612"></a>起始版本：</strong> 1.0.20 </p>
<p id="p118008541141612"><a name="p118008541141612"></a><a name="p118008541141612"></a><strong id="b1276192914141612"><a name="b1276192914141612"></a><a name="b1276192914141612"></a>依赖关系：</strong> HarmonyOS SDK版本≥6.0.2(22) 且ROM版本 ≥ 6.0.2。</p>
</td>
</tr>
</tbody>
</table>

### 错误码信息<a name="错误码信息"></a>

错误码是通过binderror回调获取到的错误信息，可通过event.detail.errCode字段获取。

<a name="table1757691261141612"></a>
<table><thead align="left"><tr id="row440741158141612"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">错误码</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">说明</th>
</tr>
</thead>
<tbody><tr id="row9003553141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">126</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">当前能力不支持。</td>
</tr>
<tr id="row483305344141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">20001</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">获取服务动态授权码失败。该错误仅在open-type="liveActivity"的按钮触发时发生。</td>
</tr>
<tr id="row1595465099141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">20002</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">获取手机号和风险等级失败。该错误仅在open-type="getPhoneNumberAndRiskLevel"的按钮触发时发生。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view class="container">
  <scroll-view class="myScoll" scroll-y="true" scroll-x="true">
    <button type="{{setType}}" size="{{setSize}}" loading="{{loading}}" plain="{{plain}}" disabled="{{disabled}}" bindtap="showToast" hover-class="{{hover}}"> 按钮样式 </button>
    <view class="ascf-cell ascf-cell_switch">
      <view class="ascf-cell__bd">镂空</view>
      <view class="ascf-cell__ft">
        <switch checked="{{plain}}" bindchange="changePlain"/>
      </view>
    </view>
    <view class="ascf-cell ascf-cell_switch">
      <view class="ascf-cell__bd">禁用</view>
      <view class="ascf-cell__ft">
        <switch checked="{{disabled}}" bindchange="changeDisabled"/>
      </view>
    </view>
    <view class="ascf-cell ascf-cell_switch">
      <view class="ascf-cell__bd">loading图标</view>
      <view class="ascf-cell__ft">
        <switch checked="{{loading}}" bindchange="changeLoading"/>
      </view>
    </view>
    <view style="margin-left: 30rpx;">按钮大小设置</view>
    <view style="flex-direction:row;">
      <button size="mini" type="primary" style="margin-left: 30rpx;" bindtap="setMini">mini</button>
      <button size="mini" type="primary" style="margin-left: 30rpx;" bindtap="setDefault">default</button>
    </view>
    <view style="margin-left: 30rpx;">按钮样式设置</view>
    <view style="flex-direction:row;">
      <button size="mini" type="primary" style="margin-left: 30rpx;" bindtap="setDefault1">default</button>
      <button size="mini" type="primary" style="margin-left: 30rpx;" bindtap="setPrimary">primary</button>
      <button size="mini" type="primary" style="margin-left: 30rpx;" bindtap="setWarn">warn</button>
    </view>
    <view style="margin-left: 30rpx;">点击态验证</view>
    <view style="flex-direction:row;">
      <button size="mini" style="margin-left: 30rpx;" bindtap="setNone" hover-class="none">none</button>
      <button size="mini" style="margin-left: 30rpx;" bindtap="setHover" hover-class="button-hover">button-hover</button>
      <button size="mini" style="margin-left: 30rpx;" bindtap="setOther" hover-class="other-button-hover">自定义</button>
    </view>
    <view class="viewclass" hover-class="wsui-btn__hover_list">
      <button bindtap="showToast" hover-class="click_hover" hover-stop-propagation="{{isstop}}" hover-start-time="{{starttime}}" hover-stay-time="{{staytime}}"> 点击态 </button>
    </view>
    <view class="ascf-cell ascf-cell_switch">
      <view class="ascf-cell__bd">是否阻止本节点的祖先节点出现点击态</view>
      <view class="ascf-cell__ft">
        <switch checked="{{isstop}}" bindchange="changeisstop"/>
      </view>
    </view>
    <view class="page-section-title">
      <text>hover-start-time(ms)</text>
      <text class="info">{{starttime}}</text>
    </view>
    <slider bindchange="starttimeChange" value="{{starttime}}" min="0" max="1000"/>
    <view class="page-section-title">
      <text>hover-stay-time(ms)</text>
      <text class="info">{{staytime}}</text>
    </view>
    <slider bindchange="staytimeChange" value="{{staytime}}" min="0" max="1000"/>
    <button type="primary" open-type="launchApp" bindlaunchapp="handleLaunchAppSuccess" binderror="handleLaunchAppError" app-bundle-name="com.huawei.hmos.calendar" app-ability-name="MainAbility">打开日历</button>
    <view class="page-body">
      <view class="btn-area" id="buttonContainer">
        <button type="primary">页面主操作 Normal</button>
        <button type="primary" loading="true">页面主操作 Loading</button>
        <button type="primary" disabled="true">页面主操作 Disabled</button>
        <button type="default">页面次要操作 Normal</button>
        <button type="default" disabled="true">页面次要操作 Disabled</button>
        <button type="warn">警告类操作 Normal</button>
        <button type="warn" disabled="true">警告类操作 Disabled</button>
        <view class="button-sp-area">
          <button type="primary" plain="true">按钮</button>
          <button type="primary" disabled="true" plain="true">不可点击的按钮</button>
          <button type="default" plain="true">按钮</button>
          <button type="default" disabled="true" plain="true">按钮</button>
          <button class="mini-btn" type="primary" size="mini">按钮</button>
          <button class="mini-btn" type="default" size="mini">按钮</button>
          <button class="mini-btn" type="warn" size="mini">按钮</button>
        </view>
      </view>
    </view>
  </scroll-view>
</view>
```

js文件：

```
const types = ['default', 'primary', 'warn'];
const pageObject = {
  data: {
    defaultSize: 'default',
    primarySize: 'default',
    warnSize: 'default',
    disabled: false,
    plain: false,
    loading: false,
    setSize: 'default',
    setType: 'default',
    hover: 'button-hover',
    isstop: true,
    starttime: 20,
    staytime: 70
  },
  showToast() {
    has.showToast({
      title: '点击按钮',
    })
  },
  setPlain() {
    this.setData({
      plain: !this.data.plain
    })
  },
  setLoading() {
    this.setData({
      loading: !this.data.loading
    })
  },
  setMini() {
    this.setData({
      setSize: 'mini'
    })
  },
  setDefault() {
    this.setData({
      setSize: 'default'
    })
  },
  setDefault1() {
    this.setData({
      setType: 'default',
    })
  },
  setPrimary() {
    this.setData({
      setType: 'primary',
    })
  },
  setWarn() {
    this.setData({
      setType: 'warn',
    })
  },
  changePlain() {
    this.setData({
      plain: !this.data.plain
    })
  },
  changeDisabled() {
    this.setData({
      disabled: !this.data.disabled
    })
  },
  changeLoading() {
    this.setData({
      loading: !this.data.loading
    })
  },
  setNone() {
    this.setData({
      hover: 'none'
    })
    has.showToast({
      title: 'none',
    })
  },
  setHover() {
    this.setData({
      hover: 'button-hover'
    })
    has.showToast({
      title: 'button-hover',
    })
  },
  setOther() {
    this.setData({
      hover: 'other-button-hover'
    })
    has.showToast({
      title: '点击按钮变蓝',
    })
  },
  changeisstop() {
    this.setData({
      isstop: !this.data.isstop
    })
  },
  starttimeChange(e) {
    this.setData({
      starttime: e.detail.value
    })
  },
  staytimeChange(e) {
    this.setData({
      staytime: e.detail.value
    })
  },
  handleLaunchAppSuccess: function (t) {
    console.info('handleLaunchAppSuccess');
  },
  handleLaunchAppError: function (t) {
    console.info('handleLaunchAppError');
  }
};
for (let i = 0; i < types.length; ++i) {
  (function(type){
    pageObject[type] = function () {
      const key = type + 'Size'
      const changedData = {}
      changedData[key] =
        this.data[key] === 'default' ? 'mini' : 'default'
      this.setData(changedData)
    }
  }(types[i]))
};
Page(pageObject);
```

css文件:

```
button{
  margin-top: 30rpx;
  margin-bottom: 30rpx;
}
.button-sp-area{
  margin: 0 auto;
  width: 60%;
}
.mini-btn{
  margin-right: 10rpx;
}
/** 添加自定义button点击态样式类**/
.other-button-hover {
  opacity: 0.9;
  background: blue;
}
.page-section-title{
  margin-top: 60rpx;
  position: relative;
}
.info{
  position: absolute;
  right: 0;
  color: #353535;
  font-size: 30rpx;
}
.viewclass{
  margin: 10px;
  width: 300px;
  height:60px;
  background-color: gray;
}
.wsui-btn__hover_list {
    opacity: 0.8;
    background: #faf602;
}
.click_hover{
  opacity: 0.9;
  background: pink;
}
.myScoll {
  width: 100%;
  background-color: #F0F4F3;
  height: 1300rpx;
  white-space: nowrap;
}
```


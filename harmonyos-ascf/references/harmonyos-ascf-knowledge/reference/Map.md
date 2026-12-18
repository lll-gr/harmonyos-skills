# Map<a name="ZH-CN_TOPIC_0000002515723116"></a>

-   [属性](#属性)
    -   [Marker说明](#marker说明)
    -   [Marker上的callout说明](#marker上的callout说明)
    -   [Marker上的label说明](#marker上的label说明)
    -   [polygon说明](#polygon说明)
    -   [Circle说明](#circle说明)
    -   [polyline说明](#polyline说明)

-   [示例](#示例)

地图组件。

使用前，需参考[开发准备](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/map-config-agc)完成基本准备工作。

如果需要在地图上显示用户位置，需要申请位置权限或是使用位置控件，申请方式请参考[开启“我的位置”按钮 方式二](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/map-location#section550812311069)。

**起始版本：**  1.0.0

**关联文档：** [has.createMapContext](地图-4.md#hascreatemapcontext)

## 属性<a name="属性"></a>

<a name="table1804413098141613"></a>
<table><thead align="left"><tr id="row1171882991141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1918226745141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">latitude</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">39.908692</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p9666184141613"><a name="p9666184141613"></a><a name="p9666184141613"></a>中心纬度。默认为天安门的纬度。</p>
<p id="p38360713141613"><a name="p38360713141613"></a><a name="p38360713141613"></a><strong id="b225700489141613"><a name="b225700489141613"></a><a name="b225700489141613"></a>说明：</strong> 中国大陆及港澳地区，请使用gcj02，其他地区请使用wgs84。</p>
</td>
</tr>
<tr id="row20256234141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">longitude</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">116.397477</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p982216366141613"><a name="p982216366141613"></a><a name="p982216366141613"></a>中心经度。默认为天安门的经度。</p>
<p id="p457182977141613"><a name="p457182977141613"></a><a name="p457182977141613"></a><strong id="b886559346141613"><a name="b886559346141613"></a><a name="b886559346141613"></a>说明：</strong> 中国大陆及港澳地区，请使用gcj02，其他地区请使用wgs84。</p>
</td>
</tr>
<tr id="row392006000141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scale</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">16</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">缩放级别，取值范围为2-20。</td>
</tr>
<tr id="row347786138141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">markers</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Array&lt;marker&gt;</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">标记点，详见<a href="#marker说明">Marker说明</a>。</td>
</tr>
<tr id="row1598020184141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">circles</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Array&lt;circle&gt;</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">圆，详见<a href="#circle说明">Circle说明</a>。</td>
</tr>
<tr id="row1415321045141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">polyline</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Array&lt;polyline&gt;</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">路线，详见<a href="#polyline说明">polyline说明</a>。</td>
</tr>
<tr id="row1565342983141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">show-location</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否显示当前定位点。</td>
</tr>
<tr id="row1261155486141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">show-compass</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p723218822141613"><a name="p723218822141613"></a><a name="p723218822141613"></a>是否显示指南针。</p>
<p id="p604028203141613"><a name="p604028203141613"></a><a name="p604028203141613"></a><strong id="b222517220141613"><a name="b222517220141613"></a><a name="b222517220141613"></a>起始版本：</strong> 1.0.18</p>
</td>
</tr>
<tr id="row756212312141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enable-rotate</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2099635224141613"><a name="p2099635224141613"></a><a name="p2099635224141613"></a>是否支持旋转。</p>
<p id="p1893126416141613"><a name="p1893126416141613"></a><a name="p1893126416141613"></a><strong id="b1117350406141613"><a name="b1117350406141613"></a><a name="b1117350406141613"></a>起始版本：</strong> 1.0.18</p>
</td>
</tr>
<tr id="row1946524822141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enable-scroll</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p590560404141613"><a name="p590560404141613"></a><a name="p590560404141613"></a>是否支持拖动。</p>
<p id="p1647577893141613"><a name="p1647577893141613"></a><a name="p1647577893141613"></a><strong id="b1890700723141613"><a name="b1890700723141613"></a><a name="b1890700723141613"></a>起始版本：</strong> 1.0.18</p>
</td>
</tr>
<tr id="row1525628986141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enable-zoom</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1393103702141613"><a name="p1393103702141613"></a><a name="p1393103702141613"></a>是否支持缩放。</p>
<p id="p1007002071141613"><a name="p1007002071141613"></a><a name="p1007002071141613"></a><strong id="b47601892141613"><a name="b47601892141613"></a><a name="b47601892141613"></a>起始版本：</strong> 1.0.18</p>
</td>
</tr>
<tr id="row2130387189141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">polygons</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Array&lt;polygon&gt;</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1518598459141613"><a name="p1518598459141613"></a><a name="p1518598459141613"></a>多边形，详见<a href="#polygon说明">polygon说明</a>。</p>
<p id="p1203560270141613"><a name="p1203560270141613"></a><a name="p1203560270141613"></a><strong id="b538980272141613"><a name="b538980272141613"></a><a name="b538980272141613"></a>起始版本：</strong> 1.0.18</p>
</td>
</tr>
<tr id="row1064310206141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enable-center-scale</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p945880074141613"><a name="p945880074141613"></a><a name="p945880074141613"></a>指定中心点缩放地图。true表示使用组件中心点。false表示使用手势中心点。</p>
<p id="p2093755583141613"><a name="p2093755583141613"></a><a name="p2093755583141613"></a><strong id="b89567835141613"><a name="b89567835141613"></a><a name="b89567835141613"></a>起始版本：</strong> 1.0.19</p>
</td>
</tr>
<tr id="row158951030141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindtap</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">点击地图时触发。</td>
</tr>
<tr id="row192643185141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindmarkertap</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">点击标记点时触发，e.detail = {markerId}。</td>
</tr>
<tr id="row915455549141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindupdated</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当地图渲染更新完成时触发。</td>
</tr>
<tr id="row605502541141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindregionchange</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1153001200141613"><a name="p1153001200141613"></a><a name="p1153001200141613"></a>当视野发生变化时触发。</p>
<p id="p1693656506141613"><a name="p1693656506141613"></a><a name="p1693656506141613"></a><strong id="b420893491141613"><a name="b420893491141613"></a><a name="b420893491141613"></a>起始版本：</strong> 1.0.8</p>
</td>
</tr>
<tr id="row2099290017141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindcallouttap</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1907102671141613"><a name="p1907102671141613"></a><a name="p1907102671141613"></a>点击标记点对应的气泡时触发，e.detail = {markerId}。</p>
<p id="p1268065535141613"><a name="p1268065535141613"></a><a name="p1268065535141613"></a><strong id="b1462245130141613"><a name="b1462245130141613"></a><a name="b1462245130141613"></a>起始版本：</strong> 1.0.10</p>
</td>
</tr>
</tbody>
</table>

**bindregionchange返回值：**

<a name="table473949483141613"></a>
<table><thead align="left"><tr id="row1319392783141613"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">名称</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">说明</th>
</tr>
</thead>
<tbody><tr id="row507072480141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p920937881141613"><a name="p920937881141613"></a><a name="p920937881141613"></a>表示事件触发的类型。</p>
<p id="p1924466392141613"><a name="p1924466392141613"></a><a name="p1924466392141613"></a>在视野变化开始时触发：begin</p>
<p id="p891206107141613"><a name="p891206107141613"></a><a name="p891206107141613"></a>在视野变化结束时触发：end</p>
</td>
</tr>
<tr id="row220282307141613"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">causedBy</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p643223680141613"><a name="p643223680141613"></a><a name="p643223680141613"></a>表示导致视野变化的原因。</p>
<p id="p2113279904141613"><a name="p2113279904141613"></a><a name="p2113279904141613"></a>begin阶段返回causedBy：</p>
<p id="p661941791141613"><a name="p661941791141613"></a><a name="p661941791141613"></a> 1. 手势触发：gesture</p>
<p id="p518079322141613"><a name="p518079322141613"></a><a name="p518079322141613"></a>2. 调用接口：update</p>
<p id="p503742660141613"><a name="p503742660141613"></a><a name="p503742660141613"></a> end阶段返回causedBy：</p>
<p id="p1640575973141613"><a name="p1640575973141613"></a><a name="p1640575973141613"></a>1. 拖动地图：drag</p>
<p id="p1632068001141613"><a name="p1632068001141613"></a><a name="p1632068001141613"></a>2. 缩放：scale</p>
<p id="p250919867141613"><a name="p250919867141613"></a><a name="p250919867141613"></a>3. 调用接口：update</p>
</td>
</tr>
</tbody>
</table>

### Marker说明<a name="marker说明"></a>

<a name="table1887081345141613"></a>
<table><thead align="left"><tr id="row1037638617141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1026068512141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">id</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">标记点 id。marker 点击事件回调会返回此 id。</td>
</tr>
<tr id="row938279204141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">latitude</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1238328526141613"><a name="p1238328526141613"></a><a name="p1238328526141613"></a>纬度，浮点数。范围 -90 ~ 90。</p>
<p id="p910161532141613"><a name="p910161532141613"></a><a name="p910161532141613"></a><strong id="b1025139409141613"><a name="b1025139409141613"></a><a name="b1025139409141613"></a>说明：</strong> 中国大陆及港澳地区，请使用 gcj02，其他地区请使用 wgs84。</p>
</td>
</tr>
<tr id="row888148096141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">longitude</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p264411000141613"><a name="p264411000141613"></a><a name="p264411000141613"></a>经度，浮点数。范围 -180 ~ 180。</p>
<p id="p2118561715141613"><a name="p2118561715141613"></a><a name="p2118561715141613"></a><strong id="b705448226141613"><a name="b705448226141613"></a><a name="b705448226141613"></a>说明：</strong> 中国大陆及港澳地区，请使用 gcj02，其他地区请使用 wgs84。</p>
</td>
</tr>
<tr id="row2030949851141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">title</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1099143212141613"><a name="p1099143212141613"></a><a name="p1099143212141613"></a>标注点名，点击时显示。</p>
<p id="p270217947141613"><a name="p270217947141613"></a><a name="p270217947141613"></a>从1.0.10开始，支持callout属性，如果callout存在，title将被忽略。</p>
</td>
</tr>
<tr id="row57754299141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">zIndex</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">显示层级。</td>
</tr>
<tr id="row1048076454141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">iconPath</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">支持网络路径、本地路径、代码包路径。</td>
</tr>
<tr id="row1900721413141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">rotate</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">0</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">顺时针旋转的角度。范围 0 ~ 360，默认为 0。</td>
</tr>
<tr id="row360027362141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">alpha</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">标注的透明度。默认 1，无透明，范围 0 ~ 1。</td>
</tr>
<tr id="row827321500141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">anchor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Object</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">经纬度在标注图标的锚点。默认底边中点。{x, y}，x 表示横向(0-1)，y 表示竖向(0-1)。{x: 0.5, y: 1} 表示底边中点。</td>
</tr>
<tr id="row1529960259141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">clickable</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">标记是否可以点击。默认值为false，异常值按默认值处理。true：可点击；false：不可点击。</td>
</tr>
<tr id="row1834033742141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">callout</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Object</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p332246743141613"><a name="p332246743141613"></a><a name="p332246743141613"></a>标记点上方的气泡窗口。详见<a href="#marker上的callout说明">callout说明</a>。</p>
<p id="p1312532631141613"><a name="p1312532631141613"></a><a name="p1312532631141613"></a><strong id="b855333319141613"><a name="b855333319141613"></a><a name="b855333319141613"></a>起始版本：</strong> 1.0.10</p>
</td>
</tr>
<tr id="row1919180528141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">label</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">Array&lt;Object&gt;</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1083298741141613"><a name="p1083298741141613"></a><a name="p1083298741141613"></a>在标记点旁边增加标签。详见<a href="#marker上的label说明">label说明</a>。</p>
<p id="p103919800141613"><a name="p103919800141613"></a><a name="p103919800141613"></a><strong id="b897739525141613"><a name="b897739525141613"></a><a name="b897739525141613"></a>起始版本：</strong> 1.0.10</p>
</td>
</tr>
</tbody>
</table>

### Marker上的callout说明<a name="marker上的callout说明"></a>

<a name="table1258913073141613"></a>
<table><thead align="left"><tr id="row164628989141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row884025540141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">content</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">文本。</td>
</tr>
<tr id="row1090339730141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">padding</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">0</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">文本边缘留白，支持传入单位（rpx/px），默认单位：px。</td>
</tr>
<tr id="row1314802717141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bgColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#FFFFFF（白色）</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">背景色。</td>
</tr>
<tr id="row435989349141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">color</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#000000（黑色）</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">文本颜色。</td>
</tr>
<tr id="row1542681734141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fontSize</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">15</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">文字大小，支持传入单位（rpx/px），默认单位：px。</td>
</tr>
<tr id="row361207826141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">weight</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">Normal</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p731759082141613"><a name="p731759082141613"></a><a name="p731759082141613"></a>文本的字体粗细。</p>
<p id="p221942728141613"><a name="p221942728141613"></a><a name="p221942728141613"></a>有效值：</p>
<p id="p910720025141613"><a name="p910720025141613"></a><a name="p910720025141613"></a>Lighter：字体较细。</p>
<p id="p1313637864141613"><a name="p1313637864141613"></a><a name="p1313637864141613"></a>Normal：字体粗细正常。</p>
<p id="p865003182141613"><a name="p865003182141613"></a><a name="p865003182141613"></a>Regular：字体粗细正常。</p>
<p id="p32389723141613"><a name="p32389723141613"></a><a name="p32389723141613"></a>Medium：字体粗细适中。</p>
<p id="p479064995141613"><a name="p479064995141613"></a><a name="p479064995141613"></a>Bold：字体较粗。</p>
<p id="p2075773438141613"><a name="p2075773438141613"></a><a name="p2075773438141613"></a>Bolder：字体非常粗。</p>
</td>
</tr>
<tr id="row1179256972141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fontStyle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">Normal</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1933774085141613"><a name="p1933774085141613"></a><a name="p1933774085141613"></a>定义标题字体样式。</p>
<p id="p1708564098141613"><a name="p1708564098141613"></a><a name="p1708564098141613"></a>有效值：</p>
<p id="p1114328043141613"><a name="p1114328043141613"></a><a name="p1114328043141613"></a>Normal：标准字体样式。</p>
<p id="p1767648090141613"><a name="p1767648090141613"></a><a name="p1767648090141613"></a>Italic：斜体。</p>
</td>
</tr>
<tr id="row45063687141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">textAlign</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">center</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p719313503141613"><a name="p719313503141613"></a><a name="p719313503141613"></a>文本对齐方式。</p>
<p id="p2040340521141613"><a name="p2040340521141613"></a><a name="p2040340521141613"></a>有效值：</p>
<p id="p539132296141613"><a name="p539132296141613"></a><a name="p539132296141613"></a>Start：居左。</p>
<p id="p2012389837141613"><a name="p2012389837141613"></a><a name="p2012389837141613"></a>End：居右。</p>
<p id="p1782141876141613"><a name="p1782141876141613"></a><a name="p1782141876141613"></a>Center：居中。</p>
</td>
</tr>
<tr id="row495386662141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">borderWidth</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">0</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">边框宽度，支持传入单位（rpx/px），默认单位：px。</td>
</tr>
<tr id="row1517505497141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">borderColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#FFFFFF（白色）</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">边框颜色。</td>
</tr>
<tr id="row1830161027141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">borderRadius</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">0</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">边框圆角，支持传入单位（rpx/px），默认单位：px。</td>
</tr>
</tbody>
</table>

### Marker上的label说明<a name="marker上的label说明"></a>

<a name="table957833979141613"></a>
<table><thead align="left"><tr id="row80664668141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1457486721141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">content</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">文本。</td>
</tr>
<tr id="row1476154261141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">color</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#000000（黑色）</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">标题字体颜色。</td>
</tr>
<tr id="row37751428141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fontSize</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">15</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">标题字体大小，支持传入单位（rpx/px），默认单位：px。</td>
</tr>
<tr id="row2117420718141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">strokeColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#FFFFFF（白色）</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">标题描边颜色。</td>
</tr>
<tr id="row1024344437141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">strokeWidth</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">2</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">标题描边宽度，取值范围大于0，小于等于10，支持传入单位（rpx/px），默认单位：px 。</td>
</tr>
<tr id="row580751923141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fontStyle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">REGULAR</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p811713912141613"><a name="p811713912141613"></a><a name="p811713912141613"></a>标题字体样式。</p>
<p id="p887306625141613"><a name="p887306625141613"></a><a name="p887306625141613"></a>有效值：</p>
<p id="p693220039141613"><a name="p693220039141613"></a><a name="p693220039141613"></a>REGULAR：普通。</p>
<p id="p205506644141613"><a name="p205506644141613"></a><a name="p205506644141613"></a>BOLD：粗体。</p>
<p id="p1011775150141613"><a name="p1011775150141613"></a><a name="p1011775150141613"></a>ITALIC：斜体。</p>
<p id="p1472313534141613"><a name="p1472313534141613"></a><a name="p1472313534141613"></a>BOLD_ITALIC：粗斜体。</p>
<p id="p1777215963141613"><a name="p1777215963141613"></a><a name="p1777215963141613"></a>MEDIUM：中等粗。</p>
<p id="p1667733885141613"><a name="p1667733885141613"></a><a name="p1667733885141613"></a>MEDIUM_ITALIC：中等粗斜体。</p>
</td>
</tr>
</tbody>
</table>

### polygon说明<a name="polygon说明"></a>

<a name="table2032183218141613"></a>
<table><thead align="left"><tr id="row1226507682141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1021520295141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">points</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">array</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">经纬度数组[{latitude: 0, longitude: 0}]。</td>
</tr>
<tr id="row987364321141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">strokeWidth</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2059480292141613"><a name="p2059480292141613"></a><a name="p2059480292141613"></a>描边的宽度，支持传入单位（rpx/px），默认单位：vp 。</p>
<p id="p214770357141613"><a name="p214770357141613"></a><a name="p214770357141613"></a><strong id="b1964591963141613"><a name="b1964591963141613"></a><a name="b1964591963141613"></a>说明：</strong> 当传入string类型不指定像素单位时，默认单位vp，如'10'，等同于10；传入number类型时，默认单位vp。</p>
</td>
</tr>
<tr id="row1494984908141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">strokeColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#0A59F7CC</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">描边的颜色。</td>
</tr>
<tr id="row1513009435141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fillColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#0A59F71A</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">填充颜色。</td>
</tr>
<tr id="row597088172141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">zIndex</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">设置多边形 Z 轴数值。</td>
</tr>
</tbody>
</table>

### Circle说明<a name="circle说明"></a>

<a name="table152862168141613"></a>
<table><thead align="left"><tr id="row2106483508141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row253457432141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">latitude</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1369288785141613"><a name="p1369288785141613"></a><a name="p1369288785141613"></a>纬度，浮点数，范围 -90 ~ 90。</p>
<p id="p1078789847141613"><a name="p1078789847141613"></a><a name="p1078789847141613"></a><strong id="b2087598519141613"><a name="b2087598519141613"></a><a name="b2087598519141613"></a>说明：</strong> 中国大陆及港澳地区，请使用 gcj02，其他地区请使用 wgs84。</p>
</td>
</tr>
<tr id="row495255225141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">longitude</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2033382831141613"><a name="p2033382831141613"></a><a name="p2033382831141613"></a>经度，浮点数，范围 -180 ~ 180。</p>
<p id="p574665375141613"><a name="p574665375141613"></a><a name="p574665375141613"></a><strong id="b1990534108141613"><a name="b1990534108141613"></a><a name="b1990534108141613"></a>说明：</strong> 中国大陆及港澳地区，请使用 gcj02，其他地区请使用 wgs84。</p>
</td>
</tr>
<tr id="row998882546141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">color</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#000000ff</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">描边的颜色。</td>
</tr>
<tr id="row2068632322141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">fillColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#00000000</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">填充颜色。</td>
</tr>
<tr id="row1569323669141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">radius</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">圆的半径，单位 “米”。</td>
</tr>
<tr id="row684896500141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">strokeWidth</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1567166701141613"><a name="p1567166701141613"></a><a name="p1567166701141613"></a>描边的宽度，支持传入单位（rpx/px），默认单位：vp。</p>
<p id="p1737001381141613"><a name="p1737001381141613"></a><a name="p1737001381141613"></a><strong id="b1160383234141613"><a name="b1160383234141613"></a><a name="b1160383234141613"></a>说明：</strong> 当传入string类型不指定像素单位时，默认单位vp，如'10'，等同于10；传入number类型时，默认单位vp。</p>
</td>
</tr>
<tr id="row482575703141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">zIndex</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">z轴排序，用于描述压盖关系。</td>
</tr>
</tbody>
</table>

### polyline说明<a name="polyline说明"></a>

<a name="table1555573591141613"></a>
<table><thead align="left"><tr id="row1598531796141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row611349928141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">points</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">array</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p166040097141613"><a name="p166040097141613"></a><a name="p166040097141613"></a>[{latitude: 0, longitude: 0}]经纬度数组。</p>
<p id="p697544762141613"><a name="p697544762141613"></a><a name="p697544762141613"></a><strong id="b1016652162141613"><a name="b1016652162141613"></a><a name="b1016652162141613"></a>说明：</strong> 中国大陆及港澳地区，请使用 gcj02，其他地区请使用 wgs84。</p>
</td>
</tr>
<tr id="row415607336141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">width</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2005593994141613"><a name="p2005593994141613"></a><a name="p2005593994141613"></a>线的宽度，支持传入单位（rpx/px），默认单位：vp。</p>
<p id="p402833041141613"><a name="p402833041141613"></a><a name="p402833041141613"></a><strong id="b1092532230141613"><a name="b1092532230141613"></a><a name="b1092532230141613"></a>说明：</strong> 当传入string类型不指定像素单位时，默认单位vp，如'10'，等同于10；传入number类型时，默认单位vp。</p>
</td>
</tr>
<tr id="row255484382141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">color</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">"#000000ff"</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">线的颜色。</td>
</tr>
<tr id="row1750631719141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">dottedLine</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否虚线</td>
</tr>
<tr id="row66630860141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">zIndex</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">z轴坐标。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

**示例1（设置marker标记）：**

hxml文件：

```
<view>
  <map
    id="map"
    style="width: 100%; height: 100vh"
    latitude="{{ latitude }}"
    longitude="{{ longitude }}"
    markers="{{ markers }}"
    scale="{{ scale }}"
    show-location="{{ showLocation }}"
    bindmarkertap="bindmarkertap"
    bindtap="bindtap"
    bindupdated="bindupdated"/>
</view>
```

js代码：

```
Page({
  data: {
    showLocation: true,
    latitude: 23.106574,
    longitude: 113.324587,
    scale: 10,
    markers: [
      {
        id: 0,
        latitude: 23.13065, //纬度
        longitude: 113.3274, //经度
        title: '我是marker标记点', //标注点名
        zIndex: 1,
        iconPath: 'xxx/xxx.png', //显示的图标
        rotate: 10, // 旋转度数
        alpha: 1, //透明度
        anchor: { x: 0.5, y: 1 },
        clickable: true
      }
    ]
  },
  bindmarkertap(e) {
    console.info('markertap标记=', e);
  },
  bindtap(e) {
    console.info('bindtap标记=', e);
  },
  bindupdated(e) {
    console.info('bindupdated标记=', e);
  }
});
```

**示例2（设置marker标记上的气泡callout）：**

hxml文件：

```
<view>
  <map
    id="map"
    style="width: 100%; height: 100vh"
    latitude="{{ latitude }}"
    longitude="{{ longitude }}"
    scale="{{ scale }}"
    markers="{{ markers }}"
    bindcallouttap="bindcallouttap"/>
</view>
```

js代码：

```
Page({
  data: {
    latitude: 23.106574,
    longitude: 113.324587,
    scale: 10,
    markers: [
      {
        id: 0,
        latitude: 23.13065, //纬度
        longitude: 113.3274, //经度
        zIndex: 1,
        iconPath: 'xxx/xxx.png', //显示的图标
        clickable: true,
        callout: {
          content: 'callout标题',
          padding: 5,
          bgColor: '#FFFFFF',
          color: '#000000',
          fontSize: 15,
          weight: 'Normal',
          fontStyle: 'Normal',
          textAlign: 'Center',
          borderWidth: 2,
          borderColor: '#FF0000',
          borderRadius: 10
        }
      }
    ]
  },
  bindcallouttap(e) {
    console.info('bindcallouttap标记=', e);
  }
});
```

**示例3（设置marker标记旁边的标签label）：**

hxml文件：

```
<view>
  <map
    id="map"
    style="width: 100%; height: 100vh"
    latitude="{{ latitude }}"
    longitude="{{ longitude }}"
    scale="{{ scale }}"
    markers="{{ markers }}"/>
</view>
```

js代码：

```
Page({
  data: {
    latitude: 23.106574,
    longitude: 113.324587,
    scale: 10,
    markers: [
      {
        id: 0,
        latitude: 23.13065, //纬度
        longitude: 113.3274, //经度
        zIndex: 1,
        iconPath: 'xxx/xxx.png', //显示的图标
        clickable: true,
        label: [
          {
            content: 'label标题',
            color: '#000000',
            fontSize: 15,
            strokeColor: '#FF0000',
            strokeWidth: 10,
            fontStyle: 'REGULAR',
          }
        ]
      }
    ]
  }
});
```

**示例4（设置circle）：**

hxml文件：

```
<view>
  <map
    id="map"
    style="width: 100%; height: 100vh"
    latitude="{{ latitude }}"
    longitude="{{ longitude }}"
    scale="{{ scale }}"
    circles="{{ circles }}"/>
</view>
```

js代码：

```
Page({
  data: {
    latitude: 23.106574,
    longitude: 113.324587,
    scale: 12,
    circles: [{
      latitude: 23.106574,
      longitude: 113.324587,
      color: '#000000ff',
      fillColor: '#ff0000',
      radius: 1000,
      strokeWidth: 10,
      zIndex: 1
    }]
  }
});
```

**示例5（设置多边形polygon）：**

hxml文件：

```
<view>
  <map
    id="map"
    style="width: 100%; height: 100vh"
    latitude="{{ latitude }}"
    longitude="{{ longitude }}"
    scale="{{ scale }}"
    polygons="{{ polygons }}"/>
</view>
```

js代码：

```
Page({
  data: {
    latitude: 23.106574,
    longitude: 113.324587,
    scale: 12,
    polygons: [{
      points: [
        { longitude: 113.314587, latitude: 23.116574 },
        { longitude: 113.314587, latitude: 23.096574 },
        { longitude: 113.334587, latitude: 23.096574 },
        { longitude: 113.334587, latitude: 23.116574 }
      ],
      strokeWidth: 10,
      strokeColor: '#000000',
      fillColor: '#FF0000',
      zIndex: 10
    }]
  }
});
```

**示例6（设置路线polyline）：**

hxml文件：

```
<view>
  <map
    id="map"
    style="width: 100%; height: 100vh;"
    latitude="{{ latitude }}"
    longitude="{{ longitude }}"
    polyline="{{ polyline }}"
    scale="{{ scale }}"
    show-location='{{ showLocation }}'/>
</view>
```

js代码：

```
Page({
  data: {
    showLocation: true,
    latitude: 30.490487597079223,
    longitude: 114.53563002817789,
    scale: 12,
    polyline: [{
      points: [
        { latitude: 30.490487597079223, longitude: 114.53563002817789 },
        { latitude: 30.490559597079223, longitude: 114.55880402817789 }
      ],
      color: '#FF0000',
      zIndex: 0
    }]
  }
});
```


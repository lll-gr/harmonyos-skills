# scroll-view<a name="ZH-CN_TOPIC_0000002547362927"></a>

-   [约束与限制](#约束与限制)
-   [属性](#属性)
-   [事件](#事件)
-   [示例](#示例)

可滚动视图区域，相当于web中设置了overflow属性的div元素。

**起始版本：**  1.0.0

## 约束与限制<a name="约束与限制"></a>

使用竖向滚动时，需要通过CSS设置height，给scroll-view一个固定高度。组件属性的长度单位默认为px。

## 属性<a name="属性"></a>

<a name="table2053075088141612"></a>
<table><thead align="left"><tr id="row1652343896141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1825006104141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scroll-x</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">允许横向滚动。</td>
</tr>
<tr id="row286326158141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scroll-y</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">允许纵向滚动。</td>
</tr>
<tr id="row256570275141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">upper-threshold</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">50</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">距顶部/左边多远时，触发 scrolltoupper 事件。</td>
</tr>
<tr id="row1793984310141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">lower-threshold</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">50</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">距底部/右边多远时，触发 scrolltolower 事件。</td>
</tr>
<tr id="row1739669354141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scroll-top</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">设置竖向滚动条位置。</td>
</tr>
<tr id="row1310215419141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scroll-left</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">设置横向滚动条位置。</td>
</tr>
<tr id="row1467130133141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scroll-into-view</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">值应为某子元素id（id不能以数字开头）。设置哪个方向可滚动，则在哪个方向滚动到该元素。</td>
</tr>
<tr id="row964572816141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scroll-with-animation</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">在设置滚动条位置时使用动画过渡。</td>
</tr>
<tr id="row666894305141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">show-scrollbar</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">滚动条显隐控制。</td>
</tr>
<tr id="row1016480882141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">refresher-enabled</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">开启自定义下拉刷新。</td>
</tr>
<tr id="row1271733357141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">refresher-threshold</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">45</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">设置自定义下拉刷新阈值。</td>
</tr>
<tr id="row755574115141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">refresher-default-style</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">"black"</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">设置自定义下拉刷新默认样式，支持设置 black | white | none， none 表示不使用默认样式。</td>
</tr>
<tr id="row1422347650141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">refresher-background</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">设置自定义下拉刷新区域背景颜色，默认为透明。</td>
</tr>
<tr id="row1291656200141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">refresher-triggered</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">设置当前下拉刷新状态，true 表示下拉刷新已经被触发，false 表示下拉刷新未被触发。</td>
</tr>
</tbody>
</table>

## 事件<a name="事件"></a>

<a name="table336665236141612"></a>
<table><thead align="left"><tr id="row221901837141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">名称</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1859454486141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">bindscrolltoupper</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">滚动到顶部/左边时触发。</td>
</tr>
<tr id="row900750814141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">bindscrolltolower</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">滚动到底部/右边时触发。</td>
</tr>
<tr id="row1479577514141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">bindscroll</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">滚动时触发。</td>
</tr>
<tr id="row687878072141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">bindrefresherpulling</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">自定义下拉刷新控件被下拉。</td>
</tr>
<tr id="row2072473070141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">bindrefresherrefresh</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">自定义下拉刷新被触发。</td>
</tr>
<tr id="row61194106141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">bindrefresherrestore</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">自定义下拉刷新被复位。</td>
</tr>
<tr id="row1152654960141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">bindrefresherabort</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">自定义下拉刷新被中止。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件

```
<scroll-view
  scroll-y="{{scrollY}}"
  style="height: 50px"
  upper-threshold="50"
  lower-threshold="30px"
  bindscrolltoupper="scrollToUpperEvent"
  bindscrolltolower="scrollToLowerEvent"
  bindscroll="scrollEvent"
  bindrefresherpulling="refresherPullingEvent"
  bindrefresherrefresh="refresherRefreshEvent"
  bindrefresherrestore="refresherRestoreEvent"
  bindrefresherabort="refresherAbortEvent">
  <view id="demo1" class="scroll-view-item demo-text-1">1</view>
  <view id="demo2" class="scroll-view-item demo-text-2">2</view>
  <view id="demo3" class="scroll-view-item demo-text-3">3</view>
</scroll-view>
<view>自定义下拉刷新事件</view>
<scroll-view
  class="page-section page-section-gap"
  scroll-y="{{scrollY}}"
  refresher-enabled="{{true}}"
  style="height: 500px"
  upper-threshold="50"
  lower-threshold="30px"
  bindscrolltoupper="scrollToUpperEvent"
  bindscrolltolower="scrollToLowerEvent"
  bindscroll="scrollEvent"
  bindrefresherpulling="refresherPullingEvent"
  bindrefresherrefresh="refresherRefreshEvent"
  bindrefresherrestore="refresherRestoreEvent"
  bindrefresherabort="refresherAbortEvent">
  <view id="demo1" class="scroll-view-item demo-text-1">3</view>
  <view id="demo2" class="scroll-view-item demo-text-2">4</view>
  <view id="demo3" class="scroll-view-item demo-text-3">5</view>
</scroll-view>
```

js文件：

```
Page({
  data: {
    scrollY: true,
    height: 50
  },
  scrollToUpperEvent(event) {
    // event.detail内容举例为：{"direction":""}
    console.info('scroll-view组件滚动到顶部/左边时触发，携带值为：', event.detail);
  },
  scrollToLowerEvent(event) {
    // event.detail内容举例为：{"direction":""}
    console.info('scroll-view组件滚动到底部/右边时触发，携带值为：', event.detail);
  },
  scrollEvent(event) {
    // event.detail内容举例为：{"scrollTop":0,"scrollLeft":0,"scrollWidth":0,"scrollHeight":0,"deltaY":0,"deltaX":0}
    console.info('scroll-view组件滚动时触发，携带值为：', event.detail);
  },
  refresherPullingEvent(event) {
    // event.detail内容举例为：{"distance":0}
    console.info('scroll-view组件自定义下拉刷新控件被下拉触发，携带值为：', event.detail);
  },
  refresherRefreshEvent(event) {
    // event.detail内容举例为：{"distance":0}
    console.info('scroll-view组件自定义下拉刷新被触发，携带值为：', event.detail);
  },
  refresherRestoreEvent(event) {
    // event.detail内容举例为：{"distance":0}
    console.info('scroll-view组件自定义下拉刷新被复位触发，携带值为：', event.detail);
  },
  refresherAbortEvent(event) {
    // event.detail内容举例为：{"distance":0}
    console.info('scroll-view组件自定义下拉刷新被中止触发，携带值为：', event.detail);
  }
});
```


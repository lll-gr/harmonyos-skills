# movable-view<a name="ZH-CN_TOPIC_0000002547442919"></a>

-   [约束与限制](#约束与限制)
-   [属性](#属性)
-   [示例](#示例)

可移动的视图容器，在页面中可以拖拽滑动。

**起始版本：**  1.0.0

## 约束与限制<a name="约束与限制"></a>

movable-view必须在[movable-area](movable-area.md)组件中，并且必须是直接子节点，否则不能移动。

## 属性<a name="属性"></a>

<a name="table1619887107141612"></a>
<table><thead align="left"><tr id="row1134478187141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1168899433141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">direction</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">none</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">movable-view的移动方向，属性值有all、vertical、horizontal、none。</td>
</tr>
<tr id="row1281798993141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">inertia</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">movable-view是否带有惯性。</td>
</tr>
<tr id="row334469032141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">out-of-bounds</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">超过可移动区域后，movable-view是否还可以移动。</td>
</tr>
<tr id="row243438765141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">x</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">定义x轴方向的偏移，如果x的值不在可移动范围内，会自动移动到可移动范围；改变x的值会触发动画。</td>
</tr>
<tr id="row1695930370141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">y</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">定义y轴方向的偏移，如果y的值不在可移动范围内，会自动移动到可移动范围；改变y的值会触发动画。</td>
</tr>
<tr id="row1070815239141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">damping</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">20</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">阻尼系数，用于控制x或y改变时的动画和过界回弹的动画，值越大移动越快。</td>
</tr>
<tr id="row430950274141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">friction</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">2</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">摩擦系数，用于控制惯性滑动的动画，值越大摩擦力越大，滑动越快停止；必须大于0，否则会被设置成默认值。</td>
</tr>
<tr id="row926288944141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">disabled</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否禁用。</td>
</tr>
<tr id="row1262998416141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scale</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否支持双指缩放，默认缩放手势生效区域是在movable-view内。</td>
</tr>
<tr id="row1832410798141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scale-min</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">0.1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p828885194141612"><a name="p828885194141612"></a><a name="p828885194141612"></a>定义缩放倍数最小值。</p>
<p id="p462173384141612"><a name="p462173384141612"></a><a name="p462173384141612"></a><strong id="b1489592194141612"><a name="b1489592194141612"></a><a name="b1489592194141612"></a>起始版本：</strong> 1.0.3</p>
</td>
</tr>
<tr id="row1992275372141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scale-max</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">10</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p904082671141612"><a name="p904082671141612"></a><a name="p904082671141612"></a>定义缩放倍数最大值。</p>
<p id="p286155717141612"><a name="p286155717141612"></a><a name="p286155717141612"></a><strong id="b35107166141612"><a name="b35107166141612"></a><a name="b35107166141612"></a>起始版本：</strong> 1.0.3</p>
</td>
</tr>
<tr id="row128242564141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">scale-value</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">定义缩放倍数，取值范围为 0.1 ~ 10。</td>
</tr>
<tr id="row796252911141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">animation</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否使用动画。</td>
</tr>
<tr id="row304641641141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindchange</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">拖动过程中触发的事件，event.detail = {x, y, source}。</td>
</tr>
<tr id="row1192786194141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindscale</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">缩放过程中触发的事件，event.detail = {x, y, scale}。</td>
</tr>
<tr id="row1384375204141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindhtouchmove</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">初次手指触摸后移动为横向的移动时触发，如果catch此事件，则意味着touchmove事件也被catch（暂不支持）。</td>
</tr>
<tr id="row58332093141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindvtouchmove</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">初次手指触摸后移动为纵向的移动时触发，如果catch此事件，则意味着touchmove事件也被catch（暂不支持）。</td>
</tr>
</tbody>
</table>

bindchange返回的source表示产生移动的原因，其取值如下表所示：

<a name="table1403041636141612"></a>
<table><thead align="left"><tr id="row1112378350141612"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">值</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">描述</th>
</tr>
</thead>
<tbody><tr id="row1115312466141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">touch</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">拖动。</td>
</tr>
<tr id="row1305005809141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">touch-out-of-bounds</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">超出移动范围。</td>
</tr>
<tr id="row1268449874141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">out-of-bounds</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">超出移动范围后的回弹。</td>
</tr>
<tr id="row582060259141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">friction</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">惯性。</td>
</tr>
<tr id="row1072752555141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">空字符串</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">通过setData方法设置的原因。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

```
<view class="container">
  <view class="page-body">
    <view class="page-section">
      <view class="page-section-title">可超出边界</view>
      <movable-area
        style="width: 200px; height: 200px;
        background-color: green"
        scale-area="{{true}}"  >
        <movable-view
          direction="all"
          out-of-bounds
          style="width: 50px; height: 50px; background-color: red"
          damping  >
          text
        </movable-view>
      </movable-area>
    </view>
    <view class="page-section">
      <view class="page-section-title">可放缩</view>
      <movable-area
        scale-area
        style="width: 200px; height: 200px; background-color: green" >
        <movable-view
          direction="all"
          bindchange="onChange"
          bindscale="onScale"
          scale
          scale-value="{{scale}}"
          style="width: 50px; height: 50px; background-color: red">
          text
        </movable-view>
      </movable-area>
    </view>
    <view class="page-section">
      <view class="page-section-title">只可以纵向移动</view>
      <movable-area
        style="width: 200px; height: 200px; background-color: green">
        <movable-view
          direction="vertical"
          friction="1"
          style="width: 50px; height: 50px; background-color: red" >
          text
        </movable-view>
      </movable-area>
    </view>
  </view>
</view>
```


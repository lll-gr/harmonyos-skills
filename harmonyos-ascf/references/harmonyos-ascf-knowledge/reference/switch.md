# switch<a name="ZH-CN_TOPIC_0000002515883036"></a>

-   [属性](#属性)
-   [示例](#示例)

开关选择器。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table1835918753141613"></a>
<table><thead align="left"><tr id="row952010734141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1801631150141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">checked</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否选中。</td>
</tr>
<tr id="row919050872141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">disabled</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否禁用。</td>
</tr>
<tr id="row1767507034141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">switch</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">样式，有效值：switch，checkbox。</td>
</tr>
<tr id="row1656269021141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">color</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#0A59F7</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">switch 的颜色，同css的color。</td>
</tr>
<tr id="row2107667500141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindchange</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">点击导致checked改变时会触发change事件，event.detail={value}。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view class="page-body">
  <view class="page-section page-section-gap">
    <view class="page-section-title">默认样式</view>
    <view class="body-view">
      <view class="page-section-title">开启状态</view>
      <switch checked bindchange="switch1Change" />
      <view class="page-section-title">关闭状态</view>
      <switch bindchange="switch2Change" />
      <view class="page-section-title">关闭状态下禁用状态</view>
      <switch disabled></switch>
      <view class="page-section-title">开启状态下禁用状态</view>
      <switch checked disabled></switch>
    </view>
  </view>
  <view class="page-section">
    <view class="page-section-title">推荐展示样式</view>
    <view class="ascf-cells">
      <view class="ascf-cell ascf-cell_switch">
        <view class="ascf-cell__bd">开启中</view>
        <view class="ascf-cell__ft">
          <switch checked />
        </view>
      </view>
      <view class="ascf-cell ascf-cell_switch">
        <view class="ascf-cell__bd">关闭</view>
        <view class="ascf-cell__ft">
          <switch />
        </view>
      </view>
      <view class="ascf-cell ascf-cell_switch">
        <view class="ascf-cell__bd">开启中</view>
        <view class="ascf-cell__ft">
          <switch type="checkbox" checked />
        </view>
      </view>
      <view class="ascf-cell ascf-cell_switch">
        <view class="ascf-cell__bd">关闭</view>
        <view class="ascf-cell__ft">
          <switch type="checkbox" />
        </view>
      </view>
    </view>
  </view>
  <view class="page-section">
    <view class="page-section-title">动态设置</view>
    <view class="ascf-cells">
      <view class="ascf-cell ascf-cell_switch">
        <view class="ascf-cell__bd">{{isChecked?'开启中':'关闭'}}</view>
        <view class="ascf-cell__ft">
          <switch
            checked="{{isChecked}}"
            disabled="{{isDisabled}}"
            type="{{setType}}"
            color="{{setColor}}"
            bindchange="bindchange"/>
        </view>
      </view>
    </view>
  </view>
  <view style="margin-left: 30rpx; margin-top: 30rpx"
    >bindchange事件触发：{{switchData}}</view>
  <view style="flex-direction: row">
    <button
      size="mini"
      type="primary"
      style="margin-left: 30rpx"
      bindtap="changeChecked">
      {{isChecked?'开启中':'关闭'}}
    </button>
    <button
      size="mini"
      type="primary"
      style="margin-left: 30rpx"
      bindtap="changeDisabled">
      {{isDisabled?'启用':'禁用'}}
    </button>
    <button
      size="mini"
      type="primary"
      style="margin-left: 30rpx"
      bindtap="changeType">
      {{isType?'switch':'checkbox'}}样式
    </button>
    <button
      size="mini"
      type="primary"
      style="margin-left: 30rpx"
      bindtap="changeColor">
      {{!isColor?'设置':'取消'}}颜色
    </button>
  </view>
</view>
```

js文件：

```
Page({
  data: {
    switchData: '',
    isChecked: true,
    isDisabled: false,
    isType: true,
    setType: 'switch',
    isColor: false,
    setColor: '#04BE02'
  },
  switch1Change(e) {
    console.info('switch1 发生 change 事件，携带值为', e.detail.value);
  },
  switch2Change(e) {
    console.info('switch2 发生 change 事件，携带值为', e.detail.value);
  },
  switch3Change(e) {
    console.info('switch3 发生 change 事件，携带值为', e.detail.value);
  },
  switch4Change(e) {
    console.info('switch4 发生 change 事件，携带值为', e.detail.value);
  },
  bindchange(e) {
    this.setData({
      switchData: e.detail.value
    });
  },
  changeChecked() {
    this.setData({
      isChecked: !this.data.isChecked
    });
  },
  changeDisabled() {
    this.setData({
      isDisabled: !this.data.isDisabled
    });
  },
  changeType() {
    this.setData({
      setType: !this.data.isType ? 'switch' : 'checkbox',
      isType: !this.data.isType
    });
  },
  changeColor() {
    this.setData({
      setColor: this.data.isColor ? '#04BE02' : 'red',
      isColor: !this.data.isColor
    });
  }
});
```


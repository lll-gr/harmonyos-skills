# progress<a name="ZH-CN_TOPIC_0000002515883028"></a>

-   [属性](#属性)
-   [示例](#示例)

进度条。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table1231424406141612"></a>
<table><thead align="left"><tr id="row1012544036141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row141186646141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">percent</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">0</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">百分比0~100。</td>
</tr>
<tr id="row1249665559141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">show-info</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">在进度条右侧显示百分比。</td>
</tr>
<tr id="row454140042141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">border-radius</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">0</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">圆角大小。</td>
</tr>
<tr id="row1536991668141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">font-size</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">16</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">右侧百分比字体大小。</td>
</tr>
<tr id="row479494769141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">stroke-width</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number|string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">4</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">进度条线的宽度。</td>
</tr>
<tr id="row501719016141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">color</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#0A59F7</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">进度条进行中颜色，同activeColor。</td>
</tr>
<tr id="row344664278141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">activeColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">#0A59F7</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">已选择的进度条的颜色。</td>
</tr>
<tr id="row771390080141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">backgroundColor</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">rgba(0,0,0,0.098)</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">未选择的进度条的颜色。</td>
</tr>
<tr id="row956005280141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">active</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">进度条从左往右的动画。</td>
</tr>
<tr id="row1291456633141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">active-mode</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">backwards</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2012363929141612"><a name="p2012363929141612"></a><a name="p2012363929141612"></a>- backwards: 动画从头播放。</p>
<p id="p1542996717141612"><a name="p1542996717141612"></a><a name="p1542996717141612"></a>- forwards：动画从上次结束的位置开始接续播放。</p>
<p id="p989338549141612"><a name="p989338549141612"></a><a name="p989338549141612"></a><strong id="b1824046716141612"><a name="b1824046716141612"></a><a name="b1824046716141612"></a>起始版本：</strong> 1.0.3</p>
</td>
</tr>
<tr id="row345002809141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">duration</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">30</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">进度增加1%所需毫秒数。</td>
</tr>
<tr id="row2084330530141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindactiveend</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">动画完成事件。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view class="container">
  <view class="page-body">
    <view class="page-section">
      <view style="padding: 0 40rpx" class="page-section-title">动态设置</view>
      <view class="page-section-spacing">
        <progress
          percent="{{percent}}"
          show-info="{{showInfo}}"
          border-radius="{{borderRadius}}"
          font-size="{{fontSize}}"
          stroke-width="{{strokeWidth}}"
          color="{{color}}"
          activeColor="{{activeColor}}"
          backgroundColor="{{backgroundColor}}"
          active="{{active}}"
          active-mode="{{activeMode}}"
          bindactiveend="activeEndEvent"
          duration="{{duration}}"/>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set active-mode:动画播放方式。</view>
        <view class="weui-cell weui-cell_input">
          <input value="{{activeMode}}" bindchange="setActiveMode" placeholder="backwards/forwards"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set show-info :显示百分比。</view>
        <view class="weui-cell weui-cell_input">
          <input value="{{showInfo}}" bindchange="setShowInfo" placeholder="true/false"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set active:进度条从左往右的动画。</view>
        <view class="weui-cell weui-cell_input">
          <input value="{{active}}" bindchange="setActive" placeholder="true/false"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set percent:百分比0~100。</view>
        <view class="weui-cell weui-cell_input">
          <input class="weui-input" value="{{percent}}" bindblur="setPercent"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set border-radius:圆角大小。</view>
        <view class="weui-cell weui-cell_input">
          <input type="text" value="{{borderRadius}}" bindblur="setBorderRadius"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set font-size:右侧百分比字体大小。</view>
        <view class="weui-cell weui-cell_input">
          <input type="text" value="{{fontSize}}" bindblur="setFontSize"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set stroke-width:进度条线的宽度。</view>
        <view class="weui-cell weui-cell_input">
          <input class="weui-input" value="{{strokeWidth}}" bindblur="setStrokeWidth"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set duration:进度增加1%所需毫秒数。</view>
        <view class="weui-cell weui-cell_input">
          <input class="weui-input" value="{{duration}}" bindblur="setDuration"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set color:进度条进行中颜色。</view>
        <view class="weui-cell weui-cell_input">
          <input type="text" value="{{color}}" bindblur="setColor"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set activeColor:已选择的进度条的颜色。</view>
        <view class="weui-cell weui-cell_input">
          <input type="text" value="{{activeColor}}" bindblur="setActiveColor"/>
        </view>
      </view>

      <view class="page-section-setting">
        <view class="page-section-title">set backgroundColor:未选择的进度条的颜色。</view>
        <view class="weui-cell weui-cell_input">
          <input type="text" value="{{backgroundColor}}" bindblur="setBackgroundColor"/>
        </view>
      </view>
    </view>
  </view>
</view>
```

js文件：

```
const dataNormalize = (str) => {
  let json;
  try {
    json = JSON.parse(str);
  } catch {
    console.error('dataNormalize error');
  }
  const baseObject = {
    [str]: json ? json : str,
    'object': {},
    'null': null,
    'undefined': undefined,
    'false': false
  };
  return baseObject[str];
};

Page({
  data: {
    showInfo: false,
    active: true,
    activeMode: 'backwards',
    percent: 100,
    borderRadius: 0,
    fontSize: 16,
    strokeWidth: 4,
    duration: 30,
    color: '#0A59F7',
    activeColor: '#0A59F7',
    backgroundColor: '#00000019'
  },
  setActiveMode(event) {
    console.info('setActiveMode', event.detail.value);
    this.setData({
      activeMode: dataNormalize(event.detail.value)
    });
  },
  setShowInfo(event) {
    console.info('setShowInfo', event.detail.value);
    this.setData({
      showInfo: dataNormalize(event.detail.value)
    });
  },
  setActive(event) {
    console.info('setActive', event.detail.value);
    this.setData({
      active: dataNormalize(event.detail.value)
    });
  },
  setPercent(event) {
    console.info('setPercent', event.detail.value);
    this.setData({
      percent: dataNormalize(event.detail.value)
    });
  },
  setBorderRadius(event) {
    console.info('setBorderRadius', event.detail.value);
    this.setData({
      borderRadius: dataNormalize(event.detail.value)
    });
  },
  setFontSize(event) {
    console.info('setFontSize', event.detail.value);
    this.setData({
      fontSize: dataNormalize(event.detail.value)
    });
  },
  setStrokeWidth(event) {
    console.info('setStrokeWidth', e.detail.value);
    this.setData({
      strokeWidth: dataNormalize(event.detail.value)
    });
  },
  setDuration(event) {
    console.info('setDuration', event.detail.value);
    this.setData({
      duration: dataNormalize(event.detail.value)
    });
  },
  setColor(event) {
    console.info('setColor', event.detail.value);
    this.setData({
      color: dataNormalize(event.detail.value)
    });
  },
  setActiveColor(event) {
    console.info('setActiveColor', event.detail.value);
    this.setData({
      activeColor: dataNormalize(event.detail.value)
    });
  },
  setBackgroundColor(event) {
    console.info('setBackgroundColor', event.detail.value);
    this.setData({
      backgroundColor: dataNormalize(event.detail.value)
    });
  },
  activeEndEvent(event) {
    // event.detail内容举例为：{"curPercent":0}
    console.info('progress组件发生了activeEnd事件，携带数据为：', event.detail);
  }
});
```

css文件：

```
.page-section {
  width: 100%;
  margin-bottom: 60rpx;
}

.page-section-setting {
  border-radius: 40rpx;
  border: 1px solid #ccc;
  margin: 20rpx 10rpx;
  padding: 20rpx 0;
}

.page-section-title {
  font-size: 32rpx;
  margin-bottom: 10rpx;
  padding: 20rpx;
  font-weight: 800;
  color: #0A59F7;
}

.swiper-item {
  display: block;
  height: 100%;
}

.view-example {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 400rpx;
  height: 300rpx;
  margin: 0 auto;
  padding: 20rpx;
  border: 1px solid #ccc;
}

.bg-red {
  background-color: red;
}

.bg-blue {
  background-color: blue;
}

.bg-green {
  background-color: green;
}

button {
  margin-left: 40rpx;
}

switch {
  margin-left: 40rpx;
}

.weui-cell_input {
  background-color: rgba(0, 0, 0, 0.047);
  margin: 0 40rpx;
}
```


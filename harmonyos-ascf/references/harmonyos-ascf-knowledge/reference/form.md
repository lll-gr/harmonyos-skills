# form<a name="ZH-CN_TOPIC_0000002515723106"></a>

-   [属性](#属性)
-   [示例](#示例)

表单。用于提交组件内的用户输入的[switch](switch.md)、[input](input.md)、[checkbox](checkbox.md)、[slider](slider.md)、[radio](radio.md)、[picker](picker.md)。

当点击form表单中，“form-type”为“submit”的button组件时，会将表单组件中的value值进行提交，需要在表单组件中加上name来作为key。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table789120789141612"></a>
<table><thead align="left"><tr id="row73621116141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row839978630141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindsubmit</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">携带form中的数据触发submit事件。</td>
</tr>
<tr id="row1542341513141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindreset</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">表单重置时会触发reset事件。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<form bindsubmit="formSubmit" bindreset="formReset">
  <view class="page-section page-section-gap">
    <view class="page-section-title">switch</view>
    <switch name="switch" />
  </view>
  <view class="page-section page-section-gap">
    <view class="page-section-title">radio</view>
    <radio-group name="radio">
      <label>
        <radio value="radio1" />选项一
      </label>
      <label>
        <radio value="radio2" />选项二
      </label>
    </radio-group>
  </view>
  <view class="page-section page-section-gap">
    <view class="page-section-title">checkbox</view>
    <checkbox-group name="checkbox">
      <label>
        <checkbox value="checkbox1" />选项一
      </label>
      <label>
        <checkbox value="checkbox2" />选项二
      </label>
    </checkbox-group>
  </view>
  <view class="page-section page-section-gap">
    <view class="page-section-title">slider</view>
    <slider value="50" name="slider" show-value></slider>
  </view>
  <view class="page-section">
    <view class="page-section-title">input</view>
    <view class="ascf-cells">
      <view class="ascf-cell ascf-cell_input">
        <view class="ascf-cell__bd" style="margin: 30rpx 30rpx">
          <input class="ascf-input" name="input" placeholder="这是一个输入框" />
        </view>
      </view>
    </view>
  </view>
  <view class="btn-area">
    <button style="margin: 30rpx 0" type="primary" formType="submit">
      Submit
    </button>
    <button style="margin: 30rpx 0" formType="reset">Reset</button>
  </view>
</form>
```

js文件：

```
Page({
  data: {
    formSubmitResult: '',
    formResetResult: ''
  },
  formSubmit(event) {
    // event.detail.value内容举例为：{"switch":false,"radio":"","checkbox":[],"slider":0,"input":""}
    console.info('form发生了submit事件，携带数据为：', event.detail.value);
    this.setData({
      formSubmitResult: event.detail.value
    });
  },
  formReset(event) {
    // event.detail内容举例为：{"target":{"tagName":"","id":"","offsetLeft":0,"offsetTop":0,"dataset":{}}}
    console.info('form发生了reset事件，携带数据为：', event.detail);
    this.setData({
      formResetResult: event.detail
    });
  }
});
```


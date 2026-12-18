# radio-group<a name="ZH-CN_TOPIC_0000002547362937"></a>

-   [属性](#属性)
-   [示例](#示例)

单项选择器，内部由多个radio组成。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table1256685164141613"></a>
<table><thead align="left"><tr id="row1298097080141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row185471335141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindchange</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">radio-group中选中项发生改变时触发 change 事件，detail = {value:[选中的radio的value的数组]}。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view>
  <view>推荐展示样式</view>
  <view>
    <radio-group bindchange="radioChange">
      <label has:for="{{items}}" has:key="{{item.value}}">
        <view>
          <radio value="{{item.value}}" checked="true" />
        </view>
        <view>{{item.name}}</view>
      </label>
    </radio-group>
  </view>
</view>
```

js文件：

```
Page({
  data: {
    items: [
      { value: 'USA', name: '美国' },
      { value: 'CHN', name: '中国', checked: 'true' },
      { value: 'BRA', name: '巴西' },
      { value: 'JPN', name: '日本' },
      { value: 'ENG', name: '英国' },
      { value: 'FRA', name: '法国' },
    ],
  },
  radioChange(e) {
    console.info('radio发生change事件，携带value值为：', e.detail.value);
    const items = this.data.items;
    for (let i = 0, len = items.length; i < len; ++i) {
      items[i].checked = items[i].value === e.detail.value;
    };
    this.setData({
      items
    });
  }
});
```


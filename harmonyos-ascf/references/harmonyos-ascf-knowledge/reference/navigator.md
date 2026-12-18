# navigator<a name="ZH-CN_TOPIC_0000002515883038"></a>

-   [属性](#属性)
-   [示例](#示例)

页面链接，通过组件的方式进行页面跳转。

**起始版本：**  1.0.0

## 属性<a name="属性"></a>

<a name="table1494404030141613"></a>
<table><thead align="left"><tr id="row945078628141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1774972985141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">target</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">self</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p276730889141613"><a name="p276730889141613"></a><a name="p276730889141613"></a>在哪个目标上发生跳转，默认当前元服务。</p>
<p id="p2010474251141613"><a name="p2010474251141613"></a><a name="p2010474251141613"></a>- self：当前元服务</p>
</td>
</tr>
<tr id="row1396851937141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">url</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当前元服务内的跳转链接。</td>
</tr>
<tr id="row1105746664141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">open-type</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">navigate</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">跳转方式，详细内容参见下方“open-type合法值说明”。</td>
</tr>
<tr id="row596652436141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">delta</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">1</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当 open-type 为 'navigateBack' 时有效，表示回退的层数。</td>
</tr>
<tr id="row1702498175141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-class</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">navigator-hover</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">指定点击时的样式类。</td>
</tr>
<tr id="row884086492141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-stop-propagation</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">指定是否阻止本节点的祖先节点出现点击态。</td>
</tr>
<tr id="row1063670486141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-start-time</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">50</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">按住后多久出现点击态，单位毫秒。</td>
</tr>
<tr id="row1022541463141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">hover-stay-time</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">600</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">手指松开后点击态保留时间，单位毫秒。</td>
</tr>
</tbody>
</table>

**open-type合法值说明：**

<a name="table1230259493141613"></a>
<table><thead align="left"><tr id="row2054200658141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">值</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">描述</th>
</tr>
</thead>
<tbody><tr id="row1347389567141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">navigate</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">和<a href="路由.md#hasnavigateto">has.navigateTo</a>接口实现效果相同。</td>
</tr>
<tr id="row431062417141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">redirect</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">和<a href="路由.md#hasredirectto">has.redirectTo</a>接口实现效果相同。</td>
</tr>
<tr id="row152031341141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">switchTab</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">和<a href="路由.md#hasswitchtab">has.switchTab</a>接口实现效果相同。</td>
</tr>
<tr id="row840401683141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">reLaunch</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">和<a href="路由.md#hasrelaunch">has.reLaunch</a>接口实现效果相同。</td>
</tr>
<tr id="row537178194141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">navigateBack</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">和<a href="路由.md#hasnavigateback">has.navigateBack</a>接口实现效果相同。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view class="container">
  <view class="index-bd">
    <view class="kind-list">
      <block has:for-items="{{list}}" has:key="{{item.id}}">
        <view class="kind-list-item">
          <view id="{{item.id}}" class="kind-list-item-hd {{item.open ? 'kind-list-item-hd-show' : ''}}"
                bindtap="kindToggle">
            <view class="kind-list-text">{{item.name}}</view>
          </view>
          <view class="kind-list-item-bd {{item.open ? 'kind-list-item-bd-show' : ''}}">
            <view class="navigator-box {{item.open ? 'navigator-box-show' : ''}}">
              <block has:if="{{item.case === 0}}">
                <navigator url="./arr" hover-class="navigator-hover" class="navigator">
                  <view class="navigator-text">默认hover状态</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <navigator
                  url="./"
                  hover-class="none"
                  open-type="navigate"
                  class="navigator">
                  <view class="navigator-text">hover-class="none"的navigator</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <navigator
                  url="./"
                  open-type="navigate"
                  hover-start-time="{{starttime}}"
                  hover-stay-time="{{stayTime}}"
                  hover-class="other-navigator-hover"
                  class="navigator">
                  <view class="navigator-text">自定义hove和停留时间</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <view class="viewclass" hover-class="ascf-btn__hover_list">
                  <navigator
                    url="./"
                    hover-class="other-navigator-hover"
                    hover-stop-propagation="{{isStop}}"
                    hover-start-time="{{starttime}}"
                    hover-stay-time="{{stayTime}}"
                    class="navigator">
                    <view class="navigator-text">阻止父级出现点击态</view>
                    <view class="navigator-arrow"></view>
                  </navigator>
                </view>
              </block>
              <view class="ascf-cell ascf-cell_switch">
                <view class="ascf-cell__bd">是否阻止本节点的祖先节点出现点击态</view>
                <view class="ascf-cell__ft">
                  <switch checked="{{isStop}}" bindchange="changeIsStop"/>
                </view>
              </view>
              <block has:if="{{item.case === 1}}">
                <navigator url="navigate/navigate" hover-class="navigator-hover" class="navigator">
                  <view class="navigator-text">相对路径</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <navigator
                  url="/page/component/pages/view/view"
                  hover-class="none"
                  open-type="navigate"
                  class="navigator">
                  <view class="navigator-text">绝对路径</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <navigator url="navigate/navigate?title=navigate&value=我是参数" open-type="navigate" class="navigator">
                  <view class="navigator-text">携带参数</view>
                  <view class="navigator-arrow"></view>
                </navigator>
              </block>
              <block has:if="{{item.case === 2}}">
                <navigator url="redirect/redirect" open-type="redirect" class="navigator">
                  <view class="navigator-text">相对路径</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <navigator url="/page/component/pages/view/view" open-type="redirect" class="navigator">
                  <view class="navigator-text">绝对路径</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <navigator url="redirect/redirect?title=redirect&value=我是参数" open-type="redirect" class="navigator">
                  <view class="navigator-text">携带参数</view>
                  <view class="navigator-arrow"></view>
                </navigator>
              </block>
              <block has:if="{{item.case === 3}}">
                <navigator url="/page/component/index" open-type="switchTab" class="navigator">
                  <view class="navigator-text">当前Tab</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <navigator url="/page/API/index" open-type="switchTab" class="navigator">
                  <view class="navigator-text">其他Tab</view>
                  <view class="navigator-arrow"></view>
                </navigator>
              </block>
              <block has:if="{{item.case === 4}}">
                <navigator url="reLaunch/reLaunch" open-type="reLaunch" class="navigator">
                  <view class="navigator-text">相对路径</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <navigator url="/page/component/pages/view/view" open-type="reLaunch" class="navigator">
                  <view class="navigator-text">绝对路径</view>
                  <view class="navigator-arrow"></view>
                </navigator>
                <navigator url="reLaunch/reLaunch?title=redirect&value=我是参数" open-type="reLaunch" class="navigator">
                  <view class="navigator-text">携带参数</view>
                  <view class="navigator-arrow"></view>
                </navigator>
              </block>
              <block has:if="{{item.case === 5}}">
                <navigator url="navigateBack1/navigateBack1?title=navigateBack1" class="navigator">
                  <view class="navigator-text">返回验证</view>
                  <view class="navigator-arrow"></view>
                </navigator>
              </block>
              <block has:if="{{item.case === 6}}">
                <navigator url="hoverclass/hoverclass" class="navigator">
                  <view class="navigator-text">点击态验证</view>
                  <view class="navigator-arrow"></view>
                </navigator>
              </block>
            </view>
          </view>
        </view>
      </block>
    </view>
  </view>
</view>
```

js文件：

```
Page({
  onShareAppMessage() {
    return {
      title: '导航',
      path: 'page/component/pages/navigator/navigator'
    };
  },
  data: {
    list: [
      {
        id: 'navigate11',
        name: '测试hover参数和hover-stop-propagation',
        open: false,
        case: 0
      },
      {
        id: 'navigate',
        name: '跳转方式navigate-保留当前页面',
        open: false,
        case: 1
      },
      {
        id: 'redirect',
        name: '跳转方式redirect-关闭当前页面',
        open: false,
        case: 2
      },
      {
        id: 'switchTab',
        name: '跳转方式switchTab',
        open: false,
        case: 3
      },
      {
        id: 'reLaunch',
        name: '跳转方式reLaunch-关闭所有页面',
        open: false,
        case: 4
      },
      {
        id: 'navigateBack',
        name: '跳转方式navigateBack-返回',
        open: false,
        case: 5
      },
      {
        id: 'hover-class',
        name: '点击态',
        open: false,
        case: 6
      }
    ],
    isStop: true,
    starttime: 1000.6,
    stayTime: 2000.5
  },
  kindToggle(e) {
    const id = e.currentTarget.id;
    const list = this.data.list;
    for (let i = 0, len = list.length; i < len; ++i) {
      if (list[i].id === id) {
        list[i].open = !list[i].open;
      } else {
        list[i].open = false;
      }
    }
    this.setData({
      list
    });
  },
  changeIsStop() {
    this.setData({
      isStop: !this.data.isStop
    });
  }
});
```

css文件：

```
.ascf-agree__link {
  display: inline;
  color: #586c94;
}

.other-navigator-hover {
  opacity: 0.9;
  background: blue;
  color: red;
}

.viewclass {
  margin: 20px 0;
  width: 300px;
  height: 80px;
  background-color: gray;
}

.ascf-btn__hover_list {
  opacity: 0.8;
  background: #faf602;
}
```


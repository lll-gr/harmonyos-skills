# app.json全局配置<a name="ZH-CN_TOPIC_0000002515883006"></a>

-   [resolveAlias](#resolvealias)

app.json用于描述整个工程的配置信息，基本配置示例如下：

```
{
  "pages": ["page/index/index"],
  "window": {
    "navigationBarTitleText": "ascf",
    "navigationBarTextStyle": "black"
  }
}
```

app.json的完整属性如下：

<a name="table1046699584141612"></a>
<table><thead align="left"><tr id="row1110408986141612"><th class="cellrowborder" valign="top" width="16.666666666666664%" id="mcps1.1.7.1.1">节点</th>
<th class="cellrowborder" valign="top" width="16.666666666666664%" id="mcps1.1.7.1.2">属性</th>
<th class="cellrowborder" valign="top" width="16.666666666666664%" id="mcps1.1.7.1.3">类型</th>
<th class="cellrowborder" valign="top" width="16.666666666666664%" id="mcps1.1.7.1.4">默认值</th>
<th class="cellrowborder" valign="top" width="16.666666666666664%" id="mcps1.1.7.1.5">必填</th>
<th class="cellrowborder" valign="top" width="16.666666666666664%" id="mcps1.1.7.1.6">描述</th>
</tr>
</thead>
<tbody><tr id="row58936404141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">entryPagePath</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">默认启动首页，默认为pages中第一项。不支持带页面路径参数。</td>
</tr>
<tr id="row613741783141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">pages</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string[]</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">是</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">页面路径列表。</td>
</tr>
<tr id="row1474165123141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">window</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">Object</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">全局的默认窗口表现。</td>
</tr>
<tr id="row957419720141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">tabBar</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">Object</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">底部 tab 栏的表现。</td>
</tr>
<tr id="row1055698899141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">subpackages</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">Object[]</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 "><p id="p357876050141612"><a name="p357876050141612"></a><a name="p357876050141612"></a>分包结构配置。编译后保留pages字段，其他对齐。</p>
<p id="p1507788264141612"><a name="p1507788264141612"></a><a name="p1507788264141612"></a>"subpackages": [{"resource": "packageMore","root": "packageMore""pages": ["more/more"]}]</p>
</td>
</tr>
<tr id="row355863839141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">usingComponents</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">Object</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">全局自定义组件配置。</td>
</tr>
<tr id="row2115855091141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 "><a href="#resolvealias">resolveAlias</a></td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">Object</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 "><p id="p931367186141612"><a name="p931367186141612"></a><a name="p931367186141612"></a>自定义模块映射规则。</p>
<p id="p1743352647141612"><a name="p1743352647141612"></a><a name="p1743352647141612"></a><strong id="b306826852141612"><a name="b306826852141612"></a><a name="b306826852141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.4</p>
</td>
</tr>
<tr id="row1743724361141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 "><a href="按需注入和用时注入.md">lazyCodeLoading</a></td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 "><p id="p1444288515141612"><a name="p1444288515141612"></a><a name="p1444288515141612"></a>配置自定义组件代码按需注入，目前仅支持"requiredComponents"。</p>
<p id="p1546595895141612"><a name="p1546595895141612"></a><a name="p1546595895141612"></a><strong id="b1492138671141612"><a name="b1492138671141612"></a><a name="b1492138671141612"></a>起始版本：</strong> 1.0.13</p>
<p id="p46432192141612"><a name="p46432192141612"></a><a name="p46432192141612"></a><strong id="b1538787445141612"><a name="b1538787445141612"></a><a name="b1538787445141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.6</p>
</td>
</tr>
<tr id="row421426978141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">requiredBackgroundModes</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string[]</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 "><p id="p1622817433141612"><a name="p1622817433141612"></a><a name="p1622817433141612"></a>申明需要后台运行的能力，类型为数组。目前支持以下项目：</p>
<p id="p1280071346141612"><a name="p1280071346141612"></a><a name="p1280071346141612"></a>audio: 后台音乐播放</p>
</td>
</tr>
<tr id="row453590772141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">window</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">navigationBarBackgroundColor</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">HexColor</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">#ffffff</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">导航栏背景颜色。</td>
</tr>
<tr id="row1756290227141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">window</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">navigationBarTextStyle</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">black</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 "><p id="p1611531330141612"><a name="p1611531330141612"></a><a name="p1611531330141612"></a>导航栏标题颜色。</p>
<p id="p810073469141612"><a name="p810073469141612"></a><a name="p810073469141612"></a>当API version 12时，仅当navigationStyle = "custom"时，可设置black或white，其他情况仅支持black。</p>
<p id="p23660050141612"><a name="p23660050141612"></a><a name="p23660050141612"></a>当API version 13及以上时，可设置成black或white。</p>
</td>
</tr>
<tr id="row500829337141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">window</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">navigationBarTitleText</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">导航栏标题文字内容。</td>
</tr>
<tr id="row1876826363141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">window</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">navigationStyle</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">default</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 "><p id="p1059253983141612"><a name="p1059253983141612"></a><a name="p1059253983141612"></a>导航栏样式，仅支持以下值：</p>
<p id="p1835439052141612"><a name="p1835439052141612"></a><a name="p1835439052141612"></a>- default默认样式</p>
<p id="p187885412141612"><a name="p187885412141612"></a><a name="p187885412141612"></a>- custom自定义导航栏，只保留右上角胶囊按钮。</p>
</td>
</tr>
<tr id="row510869377141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">window</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">backgroundColor</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">HexColor</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">#ffffff</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">窗口的背景色。</td>
</tr>
<tr id="row1262164149141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">window</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">backgroundTextStyle</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">dark</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">下拉loading的样式，仅支持dark/light。</td>
</tr>
<tr id="row1597628426141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">window</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">onReachBottomDistance</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">number</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">50</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">页面上拉触底事件触发时距页面底部距离，单位为px。</td>
</tr>
<tr id="row1699299028141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">window</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">enablePullDownRefresh</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">boolean</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">false</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">是否开启全局的下拉刷新。</td>
</tr>
<tr id="row495690696141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">color</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">HexColor</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">#ffffff</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">是</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">tab上的文字默认颜色，仅支持十六进制颜色。</td>
</tr>
<tr id="row204799508141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">selectedColor</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">HexColor</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">#000000</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">是</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">tab上的文字选中时的颜色，仅支持十六进制颜色。</td>
</tr>
<tr id="row1821392231141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">backgroundColor</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">HexColor</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">#ffffff</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">是</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">tab的背景色，仅支持十六进制颜色。</td>
</tr>
<tr id="row628026480141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">position</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">bottom</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">tabBar的位置，仅支持 bottom/top。</td>
</tr>
<tr id="row1934577179141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">borderStyle</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">black</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">tabbar上边框的颜色， 仅支持black/white。</td>
</tr>
<tr id="row1072679438141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">list</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">Array</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">是</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">tab的列表。</td>
</tr>
<tr id="row1208642609141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">custom</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">boolean</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">false</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 "><p id="p476887498141612"><a name="p476887498141612"></a><a name="p476887498141612"></a>是否开启自定义tabBar功能。</p>
<p id="p487980829141612"><a name="p487980829141612"></a><a name="p487980829141612"></a><strong id="b552559449141612"><a name="b552559449141612"></a><a name="b552559449141612"></a>起始版本：</strong> 1.0.10</p>
</td>
</tr>
<tr id="row295796734141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar.list</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">pagePath</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">是</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">页面路径，必须在pages中先定义。</td>
</tr>
<tr id="row1564505620141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar.list</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">text</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">是</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">tab上按钮文字。</td>
</tr>
<tr id="row1083313547141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar.list</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">iconPath</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">图片路径，icon大小限制为 40kb，建议尺寸为 81px * 81px，不支持网络图片。</td>
</tr>
<tr id="row1307666970141612"><td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.1 ">tabBar.list</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.2 ">selectedIconPath</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.3 ">string</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.4 ">-</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.5 ">否</td>
<td class="cellrowborder" valign="top" width="16.666666666666664%" headers="mcps1.1.7.1.6 ">选中时的图片路径，icon大小限制为 40kb，建议尺寸为 81px * 81px，不支持网络图片。</td>
</tr>
</tbody>
</table>

## resolveAlias<a name="resolvealias"></a>

resolveAlias配置项可用于自定义模块路径的映射规则。

配置完成后，它会对require中的模块路径按照所设定的映射规则进行匹配，进而转换为对应的配置路径。

倘若存在多条规则同时匹配，选取最长的规则映射。

```
{
  "resolveAlias": {
    "~/*": "/*",
    "~/index/*": "index/*",
    "@utils/*": "utils/*",
    "subBView/*": "subpackageB/view/*"
  }
}
```

>![](public_sys-resources/icon-caution.gif) **注意：** 
>resolveAlias进行的是路径匹配，其中的key和value需以 /\* 结尾。

配置了上述路径映射规则，会做如下匹配并转换。

-   \~/component.js -\> component.js

-   \~/index/components.js -\> index/components.js

-   @utils/test.js -\> utils/test.js

-   subBView/test.js -\> subpackageB/view/test.js


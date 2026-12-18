# image<a name="ZH-CN_TOPIC_0000002547362941"></a>

-   [约束与限制](#约束与限制)
-   [属性](#属性)
-   [示例](#示例)

图片。

**起始版本：**  1.0.0

## 约束与限制<a name="约束与限制"></a>

image组件默认宽度320px，高度240px。

## 属性<a name="属性"></a>

<a name="table1198212879141613"></a>
<table><thead align="left"><tr id="row211128209141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row2073492926141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">src</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">图片资源地址。支持线上资源和本地资源，支持png，jpg，jpeg，gif，svg，bmp，webp。</td>
</tr>
<tr id="row1262004939141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">mode</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">scaleToFill</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">图片裁剪、缩放的模式。详细内容参见“mode合法值说明”。</td>
</tr>
<tr id="row323286491141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">binderror</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当错误发生时触发，event.detail = {errMsg}。</td>
</tr>
<tr id="row1957119782141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindload</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当图片载入完毕时触发，event.detail = {height, width}。</td>
</tr>
<tr id="row1907494237141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">lazy-load</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p84182261141613"><a name="p84182261141613"></a><a name="p84182261141613"></a>图片懒加载，在进入视区时才开始加载。</p>
<p id="p806608697141613"><a name="p806608697141613"></a><a name="p806608697141613"></a><strong id="b286044356141613"><a name="b286044356141613"></a><a name="b286044356141613"></a>起始版本：</strong> 1.0.9</p>
</td>
</tr>
</tbody>
</table>

**mode合法值说明**：

<a name="table1368046828141613"></a>
<table><thead align="left"><tr id="row255997337141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">值</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">描述</th>
</tr>
</thead>
<tbody><tr id="row331385732141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">scaleToFill</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">缩放模式，不保持纵横比缩放图片，使图片的宽高完全拉伸至填满image元素。</td>
</tr>
<tr id="row755292578141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">aspectFit</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">缩放模式，保持纵横比缩放图片，使图片的长边能完全显示出来。也就是说，可以完整地将图片显示出来。</td>
</tr>
<tr id="row828626392141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">aspectFill</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">缩放模式，保持纵横比缩放图片，只保证图片的短边能完全显示出来。也就是说，图片通常只在水平或垂直方向是完整的，另一个方向将会发生截取。</td>
</tr>
<tr id="row1567440060141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">widthFix</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">缩放模式，宽度不变，高度自动变化，保持原图宽高比不变。</td>
</tr>
<tr id="row515597400141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">heightFix</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">缩放模式，高度不变，宽度自动变化，保持原图宽高比不变。</td>
</tr>
<tr id="row1680662056141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">top</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">裁剪模式，不缩放图片，只显示图片的顶部区域。</td>
</tr>
<tr id="row1879270437141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">bottom</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">裁剪模式，不缩放图片，只显示图片的底部区域。</td>
</tr>
<tr id="row1953599119141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">center</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">裁剪模式，不缩放图片，只显示图片的中间区域。</td>
</tr>
<tr id="row1585359209141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">left</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">裁剪模式，不缩放图片，只显示图片的左边区域。</td>
</tr>
<tr id="row275677176141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">right</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">裁剪模式，不缩放图片，只显示图片的右边区域。</td>
</tr>
<tr id="row454419143141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">top left</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">裁剪模式，不缩放图片，只显示图片的左上边区域。</td>
</tr>
<tr id="row220621267141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">top right</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">裁剪模式，不缩放图片，只显示图片的右上边区域。</td>
</tr>
<tr id="row966895911141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">bottom left</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">裁剪模式，不缩放图片，只显示图片的左下边区域。</td>
</tr>
<tr id="row2134493672141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">bottom right</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">裁剪模式，不缩放图片，只显示图片的右下边区域。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view>
  <view has:for="{{ array }}" has:for-item="item">
    <view>{{item.text}}</view>
    <view>
      <image
          style="width: 200px; height: 200px; background-color: #eeeeee"
          mode="{{ item.mode }}"
          src="{{ src }}"
          binderror="binderror"
          bindload="bindload"
          ></image>
    </view>
  </view>
</view>
```

js文件：

```
Page({
  data: {
    array: [
      {
        mode: 'scaleToFill',
        text: 'scaleToFill：不保持纵横比缩放图片，使图片完全适应',
      },
      {
        mode: 'aspectFit',
        text: 'aspectFit：保持纵横比缩放图片，使图片的长边能完全显示出来',
      },
      {
        mode: 'aspectFill',
        text: 'aspectFill：保持纵横比缩放图片，只保证图片的短边能完全显示出来',
      },
      {
        mode: 'widthFix',
        text: 'widthFix：宽度不变，高度自动变化，保持原图宽高比不变',
      },
      {
        mode: 'top',
        text: 'top：不缩放图片，只显示图片的顶部区域',
      },
      {
        mode: 'bottom',
        text: 'bottom：不缩放图片，只显示图片的底部区域',
      },
      {
        mode: 'center',
        text: 'center：不缩放图片，只显示图片的中间区域',
      },
      {
        mode: 'left',
        text: 'left：不缩放图片，只显示图片的左边区域',
      },
      {
        mode: 'right',
        text: 'right：不缩放图片，只显示图片的右边区域',
      },
      {
        mode: 'top left',
        text: 'top left：不缩放图片，只显示图片的左上边区域',
      },
      {
        mode: 'top right',
        text: 'top right：不缩放图片，只显示图片的右上边区域',
      },
      {
        mode: 'bottom left',
        text: 'bottom left：不缩放图片，只显示图片的左下边区域',
      },
      {
        mode: 'bottom right',
        text: 'bottom right：不缩放图片，只显示图片的右下边区域',
      },
    ],
    src: 'https://www.example.com/example.jpg', // 此处仅为样例，请开发者更换为可用图片资源地址
  },
  binderror: function(e) {
    console.info('加载失败', e.detail);
  },
  bindload: function(e) {
    console.info('加载完成', e.detail);
  },
});
```


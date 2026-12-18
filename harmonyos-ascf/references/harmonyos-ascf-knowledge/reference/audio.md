# audio<a name="ZH-CN_TOPIC_0000002547442935"></a>

-   [属性](#属性)
-   [示例](#示例)

用于播放音频文件并控制其播放状态的组件。

**起始版本：**  1.0.16

**关联文档：** [has.createAudioContext](音频.md#hascreateaudiocontext)

## 属性<a name="属性"></a>

<a name="table160032769141613"></a>
<table><thead align="left"><tr id="row1676929213141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row822652104141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">id</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">audio 组件的唯一标识符。</td>
</tr>
<tr id="row1676547342141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">src</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">要播放音频的资源地址。目前支持在线地址、项目路径、沙箱路径。</td>
</tr>
<tr id="row157388675141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">loop</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否循环播放。</td>
</tr>
<tr id="row1357258515141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">controls</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否显示默认控件。</td>
</tr>
<tr id="row266866228141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">poster</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">默认控件上的音频封面的图片资源地址。目前支持在线地址、项目路径、沙箱路径。</td>
</tr>
<tr id="row729716841141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">name</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">默认控件上的音频名字。</td>
</tr>
<tr id="row1664185126141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">author</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">默认控件上的作者名字。</td>
</tr>
<tr id="row368310282141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">binderror</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当发生错误时触发 error 事件，detail = {errMsg:MediaError.code}。</td>
</tr>
<tr id="row334106854141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindplay</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当开始/继续播放时触发play事件。</td>
</tr>
<tr id="row1046119250141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindpause</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当暂停播放时触发 pause 事件。</td>
</tr>
<tr id="row2071881039141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindtimeupdate</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当播放进度改变时触发 timeupdate 事件，detail = {currentTime, duration}。</td>
</tr>
<tr id="row661977659141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindended</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当播放到末尾时触发 ended 事件。</td>
</tr>
</tbody>
</table>

**binderror的返回信息event.detail：**

<a name="table782301345141613"></a>
<table><thead align="left"><tr id="row2052121941141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">字段</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">说明</th>
</tr>
</thead>
<tbody><tr id="row1039943388141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">errMsg</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 "><p id="p1054956650141613"><a name="p1054956650141613"></a><a name="p1054956650141613"></a>报错信息。</p>
<p id="p5640577141613"><a name="p5640577141613"></a><a name="p5640577141613"></a>返回值说明：</p>
<p id="p1958075919141613"><a name="p1958075919141613"></a><a name="p1958075919141613"></a>'MEDIA_ERR_ABORTED'：获取资源被用户禁止。</p>
<p id="p1191918622141613"><a name="p1191918622141613"></a><a name="p1191918622141613"></a>'MEDIA_ERR_NETWORK'：网络错误。</p>
<p id="p1133151389141613"><a name="p1133151389141613"></a><a name="p1133151389141613"></a>'MEDIA_ERR_DECODE'：解码错误。</p>
<p id="p627959702141613"><a name="p627959702141613"></a><a name="p627959702141613"></a>'MEDIA_ERR_SRC_NOT_SUPPORTED'：不合适资源。</p>
</td>
</tr>
</tbody>
</table>

**bindtimeupdate的返回信息event.detail：**

<a name="table1949212678141613"></a>
<table><thead align="left"><tr id="row864536323141613"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">字段</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">说明</th>
</tr>
</thead>
<tbody><tr id="row263985935141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">currentTime</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">当前播放位置，单位：秒。</td>
</tr>
<tr id="row833430723141613"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">duration</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">总时长，单位：秒。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<audio
  id="myAudio"
  poster="{{ posterImg }}"
  src="{{ srcStr }}"
  controls
  loop
  binderror="errorHandle"
  bindplay="playHandle"
  bindpause="pauseHandle"
  bindtimeupdate="timeupdateHandle"
  bindended="endedHandle"
></audio>
```

js文件：

```
Page({
  data: {
    posterImg: 'https://www.example.com/example.jpg', // 此处仅为样例，请开发者更换为可用图片资源地址
    srcStr: 'https://www.example.com/test.mp3', // 此处仅为样例，请开发者更换为可用音频资源地址
  },
  errorHandle(e) {
    console.error('audio error', e.detail);
  },
  playHandle(e) {
    console.info('audio play', e);
  },
  pauseHandle(e) {
    console.info('audio pause', e);
  },
  timeupdateHandle(e) {
    console.info('audio timeupdate', e.detail);
  },
  endedHandle(e) {
    console.info('audio ended', e);
  }
});
```

效果图：

![](figures/zh-cn_image_0000002518386084.png)


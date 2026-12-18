# video<a name="ZH-CN_TOPIC_0000002515723114"></a>

-   [属性](#属性)
-   [投屏限制](#投屏限制)
-   [示例](#示例)

用于播放视频文件并控制其播放状态的组件。

**起始版本：**  1.0.0

**关联文档：** [has.createVideoContext](视频.md#hascreatevideocontext)

## 属性<a name="属性"></a>

<a name="table2003671316141613"></a>
<table><thead align="left"><tr id="row1603163493141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row153595311141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">src</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p429630976141613"><a name="p429630976141613"></a><a name="p429630976141613"></a>视频的数据源。</p>
<p id="p509333050141613"><a name="p509333050141613"></a><a name="p509333050141613"></a>支持的格式有mp4，从1.0.16开始，增加支持mpeg-ts、mkv。</p>
<p id="p1314982716141613"><a name="p1314982716141613"></a><a name="p1314982716141613"></a>支持网络视频地址和本地视频地址（internal://开头）。</p>
<p id="p473164777141613"><a name="p473164777141613"></a><a name="p473164777141613"></a>从1.0.20版本开始，支持代码包内视频地址。</p>
</td>
</tr>
<tr id="row537352419141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">duration</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2026736616141613"><a name="p2026736616141613"></a><a name="p2026736616141613"></a>指定视频时长，单位s。</p>
<p id="p916059491141613"><a name="p916059491141613"></a><a name="p916059491141613"></a><strong id="b1957233106141613"><a name="b1957233106141613"></a><a name="b1957233106141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1415061630141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">controls</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1758799001141613"><a name="p1758799001141613"></a><a name="p1758799001141613"></a>是否显示默认播放控件。</p>
<p id="p2015037772141613"><a name="p2015037772141613"></a><a name="p2015037772141613"></a>包括播放/暂停按钮、播放进度、时间、静音按钮、全屏按钮，1.0.16版本增加支持投屏按钮。</p>
</td>
</tr>
<tr id="row99558702141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">autoplay</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2113322915141613"><a name="p2113322915141613"></a><a name="p2113322915141613"></a>是否自动播放。</p>
<p id="p1709189425141613"><a name="p1709189425141613"></a><a name="p1709189425141613"></a>在1.0.15及之前的版本中，需要同步开启静音播放，不支持在非静音状态下自动播放。</p>
<p id="p191259548141613"><a name="p191259548141613"></a><a name="p191259548141613"></a>从1.0.16版本开始，不再有上述限制。</p>
</td>
</tr>
<tr id="row1530331725141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">loop</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否循环播放。</td>
</tr>
<tr id="row522707085141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">muted</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">是否静音播放。</td>
</tr>
<tr id="row1520444092141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">initial-time</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">0</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p635945950141613"><a name="p635945950141613"></a><a name="p635945950141613"></a>指定视频初始播放位置，单位s。</p>
<p id="p1843013897141613"><a name="p1843013897141613"></a><a name="p1843013897141613"></a><strong id="b1058953652141613"><a name="b1058953652141613"></a><a name="b1058953652141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row420086211141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">object-fit</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">contain</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2044762518141613"><a name="p2044762518141613"></a><a name="p2044762518141613"></a>当视频大小与 video 容器大小不一致时，视频的表现形式。</p>
<p id="p1692025017141613"><a name="p1692025017141613"></a><a name="p1692025017141613"></a>contain：保持宽高比进行缩小或者放大，使得视频完全显示在显示边界内。</p>
<p id="p1227384020141613"><a name="p1227384020141613"></a><a name="p1227384020141613"></a>cover：保持宽高比进行缩小或者放大，使得视频两边都大于或等于显示边界。</p>
<p id="p520596950141613"><a name="p520596950141613"></a><a name="p520596950141613"></a>fill：不保持宽高比进行放大缩小，使得视频充满显示边界。</p>
<p id="p1790605714141613"><a name="p1790605714141613"></a><a name="p1790605714141613"></a><strong id="b880069552141613"><a name="b880069552141613"></a><a name="b880069552141613"></a>起始版本：</strong> 1.0.3</p>
</td>
</tr>
<tr id="row984080806141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">poster</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1887252239141613"><a name="p1887252239141613"></a><a name="p1887252239141613"></a>视频未播放时的预览图片路径，默认显示视频第一帧，支持网络图片。</p>
<p id="p168206326141613"><a name="p168206326141613"></a><a name="p168206326141613"></a>poster值加载错误时：</p>
<p id="p398780065141613"><a name="p398780065141613"></a><a name="p398780065141613"></a>在1.0.15及之前的版本，视频封面黑屏处理。</p>
<p id="p1116275776141613"><a name="p1116275776141613"></a><a name="p1116275776141613"></a>从1.0.16开始，默认显示视频第一帧。</p>
</td>
</tr>
<tr id="row972216063141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">direction</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">number</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p607107948141613"><a name="p607107948141613"></a><a name="p607107948141613"></a>设置全屏时视频的方向，不指定则根据宽高比自动判断。</p>
<p id="p796681313141613"><a name="p796681313141613"></a><a name="p796681313141613"></a>0：正常竖向。</p>
<p id="p492287716141613"><a name="p492287716141613"></a><a name="p492287716141613"></a>90：屏幕逆时针90度。</p>
<p id="p77728529141613"><a name="p77728529141613"></a><a name="p77728529141613"></a>-90：屏幕顺时针90度。</p>
<p id="p872868546141613"><a name="p872868546141613"></a><a name="p872868546141613"></a><strong id="b1971205289141613"><a name="b1971205289141613"></a><a name="b1971205289141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1112839240141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">show-casting-button</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1633024944141613"><a name="p1633024944141613"></a><a name="p1633024944141613"></a>显示投屏按钮。开始播放后才显示，只支持网络视频投屏。</p>
<p id="p1534702088141613"><a name="p1534702088141613"></a><a name="p1534702088141613"></a><strong id="b1450656049141613"><a name="b1450656049141613"></a><a name="b1450656049141613"></a>需要权限：</strong> 开启投屏播放，需要如下配置：</p>
<p id="p114822879141613"><a name="p114822879141613"></a><a name="p114822879141613"></a>在module.json5中声明<strong id="b2142227609141613"><a name="b2142227609141613"></a><a name="b2142227609141613"></a>ohos.permission.KEEP_BACKGROUND_RUNNING</strong>权限。</p>
<p id="p776687235141613"><a name="p776687235141613"></a><a name="p776687235141613"></a>在module.json5中声明<strong id="b840162487141613"><a name="b840162487141613"></a><a name="b840162487141613"></a>backgroundModes</strong>配置项。</p>
<p id="p2092173194141613"><a name="p2092173194141613"></a><a name="p2092173194141613"></a>"module": {"abilities": [{"backgroundModes": ["audioPlayback"]}]}</p>
<p id="p1630516723141613"><a name="p1630516723141613"></a><a name="p1630516723141613"></a>在<a href="app-json全局配置.md">app.json</a>中配置<strong id="b966703714141613"><a name="b966703714141613"></a><a name="b966703714141613"></a>requiredBackgroundModes</strong>属性。  </p>
<p id="p1569815947141613"><a name="p1569815947141613"></a><a name="p1569815947141613"></a>  </p>
<p id="p847616437141613"><a name="p847616437141613"></a><a name="p847616437141613"></a>"requiredBackgroundModes": ["audio"]</p>
<p id="p2078795706141613"><a name="p2078795706141613"></a><a name="p2078795706141613"></a><strong id="b1697747266141613"><a name="b1697747266141613"></a><a name="b1697747266141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row771049857141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">show-fullscreen-btn</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p657423446141613"><a name="p657423446141613"></a><a name="p657423446141613"></a>是否显示全屏按钮。</p>
<p id="p1073586741141613"><a name="p1073586741141613"></a><a name="p1073586741141613"></a><strong id="b211906739141613"><a name="b211906739141613"></a><a name="b211906739141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1521106503141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">show-play-btn</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p629098701141613"><a name="p629098701141613"></a><a name="p629098701141613"></a>是否显示视频底部控制栏的播放按钮。</p>
<p id="p214037848141613"><a name="p214037848141613"></a><a name="p214037848141613"></a><strong id="b705956150141613"><a name="b705956150141613"></a><a name="b705956150141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1136126023141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">play-btn-position</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">bottom</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1573586648141613"><a name="p1573586648141613"></a><a name="p1573586648141613"></a>播放按钮的位置。</p>
<p id="p179094365141613"><a name="p179094365141613"></a><a name="p179094365141613"></a>bottom：底部控制栏上。</p>
<p id="p5680986141613"><a name="p5680986141613"></a><a name="p5680986141613"></a>center：视频中间。</p>
<p id="p1073087531141613"><a name="p1073087531141613"></a><a name="p1073087531141613"></a><strong id="b1309542056141613"><a name="b1309542056141613"></a><a name="b1309542056141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1129162672141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">title</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p218914425141613"><a name="p218914425141613"></a><a name="p218914425141613"></a>视频的标题，全屏时在顶部展示。</p>
<p id="p1007171755141613"><a name="p1007171755141613"></a><a name="p1007171755141613"></a><strong id="b846105881141613"><a name="b846105881141613"></a><a name="b846105881141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1692589833141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">show-screen-lock-button</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p991196170141613"><a name="p991196170141613"></a><a name="p991196170141613"></a>是否显示锁屏按钮，仅在全屏时显示。</p>
<p id="p619766880141613"><a name="p619766880141613"></a><a name="p619766880141613"></a><strong id="b2050315269141613"><a name="b2050315269141613"></a><a name="b2050315269141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1804205422141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enable-auto-rotation</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p481376796141613"><a name="p481376796141613"></a><a name="p481376796141613"></a>是否开启手机横屏时自动全屏，当系统设置开启自动旋转时生效。</p>
<p id="p2052252875141613"><a name="p2052252875141613"></a><a name="p2052252875141613"></a><strong id="b690022912141613"><a name="b690022912141613"></a><a name="b690022912141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row2124049697141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enable-progress-gesture</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1079406298141613"><a name="p1079406298141613"></a><a name="p1079406298141613"></a>是否开启控制进度的手势。</p>
<p id="p2104560809141613"><a name="p2104560809141613"></a><a name="p2104560809141613"></a><strong id="b1217619435141613"><a name="b1217619435141613"></a><a name="b1217619435141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1237591284141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">vslide-gesture-in-fullscreen</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">true</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p239053237141613"><a name="p239053237141613"></a><a name="p239053237141613"></a>在全屏模式下，是否开启亮度与音量调节手势。</p>
<p id="p117639873141613"><a name="p117639873141613"></a><a name="p117639873141613"></a><strong id="b461892303141613"><a name="b461892303141613"></a><a name="b461892303141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1623653437141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">vslide-gesture</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1962741336141613"><a name="p1962741336141613"></a><a name="p1962741336141613"></a>在非全屏模式下，是否开启亮度与音量调节手势。</p>
<p id="p932704508141613"><a name="p932704508141613"></a><a name="p932704508141613"></a><strong id="b1207692675141613"><a name="b1207692675141613"></a><a name="b1207692675141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1474547642141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">show-mute-btn</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p918366472141613"><a name="p918366472141613"></a><a name="p918366472141613"></a>是否显示静音按钮。</p>
<p id="p234652115141613"><a name="p234652115141613"></a><a name="p234652115141613"></a><strong id="b1599325130141613"><a name="b1599325130141613"></a><a name="b1599325130141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1797843187141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">enable-play-gesture</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1316204472141613"><a name="p1316204472141613"></a><a name="p1316204472141613"></a>是否开启播放手势，即双击切换播放/暂停。</p>
<p id="p44674671141613"><a name="p44674671141613"></a><a name="p44674671141613"></a><strong id="b80550882141613"><a name="b80550882141613"></a><a name="b80550882141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row421318942141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindplay</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当开始/继续播放时触发play事件。</td>
</tr>
<tr id="row260108941141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindpause</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当暂停播放时触发 pause 事件。</td>
</tr>
<tr id="row442079346141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindended</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">当播放到末尾时触发 ended 事件。</td>
</tr>
<tr id="row1388468251141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindtimeupdate</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p436269317141613"><a name="p436269317141613"></a><a name="p436269317141613"></a>播放进度变化时触发，event.detail = {currentTime, duration} ，currentTime单位秒，duration单位秒。触发频率 200ms 一次。</p>
<p id="p1456985770141613"><a name="p1456985770141613"></a><a name="p1456985770141613"></a><strong id="b1770546893141613"><a name="b1770546893141613"></a><a name="b1770546893141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1672703736141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindfullscreenchange</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1110964966141613"><a name="p1110964966141613"></a><a name="p1110964966141613"></a>视频进入和退出全屏时触发，event.detail = {fullScreen, direction}，direction 有效值为 vertical 或 horizontal。</p>
<p id="p617595873141613"><a name="p617595873141613"></a><a name="p617595873141613"></a><strong id="b1084769671141613"><a name="b1084769671141613"></a><a name="b1084769671141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row2120242268141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindwaiting</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p187479814141613"><a name="p187479814141613"></a><a name="p187479814141613"></a>视频出现缓冲时触发。</p>
<p id="p827627715141613"><a name="p827627715141613"></a><a name="p827627715141613"></a><strong id="b1417650685141613"><a name="b1417650685141613"></a><a name="b1417650685141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1534552610141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">binderror</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p439044805141613"><a name="p439044805141613"></a><a name="p439044805141613"></a>视频播放出错时触发。</p>
<p id="p513907619141613"><a name="p513907619141613"></a><a name="p513907619141613"></a><strong id="b212859112141613"><a name="b212859112141613"></a><a name="b212859112141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row473509056141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindprogress</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p435740375141613"><a name="p435740375141613"></a><a name="p435740375141613"></a>加载进度变化时触发，只支持一段加载。event.detail = {buffered}，buffered为百分比。</p>
<p id="p1693184095141613"><a name="p1693184095141613"></a><a name="p1693184095141613"></a><strong id="b487398078141613"><a name="b487398078141613"></a><a name="b487398078141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1164069278141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindloadedmetadata</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p4953079141613"><a name="p4953079141613"></a><a name="p4953079141613"></a>视频元数据加载完成时触发。event.detail = {width, height, duration}，duration单位秒。</p>
<p id="p480179440141613"><a name="p480179440141613"></a><a name="p480179440141613"></a><strong id="b1718044494141613"><a name="b1718044494141613"></a><a name="b1718044494141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1680541751141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindcontrolstoggle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p807118454141613"><a name="p807118454141613"></a><a name="p807118454141613"></a>切换 controls 显示隐藏时触发。event.detail = {show}。</p>
<p id="p1342965635141613"><a name="p1342965635141613"></a><a name="p1342965635141613"></a><strong id="b1928892853141613"><a name="b1928892853141613"></a><a name="b1928892853141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row72177780141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindseekcomplete</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1952453526141613"><a name="p1952453526141613"></a><a name="p1952453526141613"></a>seek 完成时触发。event.detail = {position}，position单位秒。</p>
<p id="p660090299141613"><a name="p660090299141613"></a><a name="p660090299141613"></a><strong id="b267800375141613"><a name="b267800375141613"></a><a name="b267800375141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1876893228141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindcastinguserselect</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1070281520141613"><a name="p1070281520141613"></a><a name="p1070281520141613"></a>用户选择投屏设备时触发 detail = { state: "success"/"fail" }。</p>
<p id="p671878022141613"><a name="p671878022141613"></a><a name="p671878022141613"></a><strong id="b1853900639141613"><a name="b1853900639141613"></a><a name="b1853900639141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row1521222185141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindcastingstatechange</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p2044909089141613"><a name="p2044909089141613"></a><a name="p2044909089141613"></a>投屏成功/失败时触发 detail = { type, state: "success"/"fail" }，type值固定为connect。</p>
<p id="p1622072689141613"><a name="p1622072689141613"></a><a name="p1622072689141613"></a><strong id="b1977100835141613"><a name="b1977100835141613"></a><a name="b1977100835141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
<tr id="row2066978620141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindcastinginterrupt</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">eventhandle</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p248551160141613"><a name="p248551160141613"></a><a name="p248551160141613"></a>投屏被中断时触发。</p>
<p id="p924410758141613"><a name="p924410758141613"></a><a name="p924410758141613"></a><strong id="b1971208125141613"><a name="b1971208125141613"></a><a name="b1971208125141613"></a>起始版本：</strong> 1.0.16</p>
</td>
</tr>
</tbody>
</table>

## 投屏限制<a name="投屏限制"></a>

-   视频投屏时，src只支持网络视频地址，不支持本地视频地址（internal://开头）。

-   部分投屏设备不支持设置静音，开启投屏后，视频播控界面不显示静音按钮。

-   部分投屏设备不支持全量的播放倍速（0.125、0.25、0.5、0.75、1、1.25、1.5、1.75、2），开启投屏后，调用VideoContext.playbackRate\(\)接口，传入不支持的播放倍速，调用无效。

## 示例<a name="示例"></a>

hxml文件：

```
<video
  src="{{ videoSrc }}"
  controls="{{ controls }}"
  autoplay="{{ autoplay }}"
  loop="{{ loop }}"
  muted="{{ muted }}"
  object-fit="{{ objectFit }}"
  poster="{{ posterSrc }}"
  bindplay="onPlay"
  bindpause="onPause"
  bindended="onEnded"
  binderror="onError"
/>
```

js文件：

```
Page({
  data: {
    videoSrc: 'https://www.example.com/example.mp4', // 此处仅为样例，请开发者更换为可用视频资源地址
    posterSrc: 'https://www.example.com/example.jpg', // 此处仅为样例，请开发者更换为可用图片资源地址
    controls: true,
    autoplay: true,
    loop: true,
    muted: true,
    objectFit: 'fill',
  },
  onPlay(e) {
    console.info('video start play', e);
  },
  onPause(e) {
    console.info('video pause', e);
  },
  onEnded(e) {
    console.info('video end', e);
  },
  onError(e) {
    console.error('video error', e.detail);
  }
});
```


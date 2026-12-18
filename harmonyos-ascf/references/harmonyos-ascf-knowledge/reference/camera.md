# camera<a name="ZH-CN_TOPIC_0000002515883040"></a>

-   [属性](#属性)
-   [示例](#示例)

系统相机，支持拍摄、录像功能。

**起始版本：**  1.0.4

**需要权限：**

1.  在module.json5中声明ohos.permission.CAMERA、ohos.permission.MICROPHONE。

2.  需要用户授权  **[scope.camera](授权.md#scope-列表)**  权限，录像场景还需授权  **[scope.record](授权.md#scope-列表)**  权限。

**关联文档：** [has.createCameraContext](相机.md#hascreatecameracontext)

## 属性<a name="属性"></a>

<a name="table1475216717141613"></a>
<table><thead align="left"><tr id="row2005042510141613"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row1146463939141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">resolution</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">medium</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1827310650141613"><a name="p1827310650141613"></a><a name="p1827310650141613"></a>分辨率，不支持动态修改。</p>
<p id="p1226493522141613"><a name="p1226493522141613"></a><a name="p1226493522141613"></a>low：低。</p>
<p id="p1544912377141613"><a name="p1544912377141613"></a><a name="p1544912377141613"></a>medium：中。</p>
<p id="p591194249141613"><a name="p591194249141613"></a><a name="p591194249141613"></a>high：高。</p>
</td>
</tr>
<tr id="row91637016141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">device-position</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">back</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1140111361141613"><a name="p1140111361141613"></a><a name="p1140111361141613"></a>摄像头朝向。</p>
<p id="p1194227655141613"><a name="p1194227655141613"></a><a name="p1194227655141613"></a>back：后置。</p>
<p id="p66717681141613"><a name="p66717681141613"></a><a name="p66717681141613"></a>front：前置。</p>
</td>
</tr>
<tr id="row1451582913141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">flash</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">auto</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p972049022141613"><a name="p972049022141613"></a><a name="p972049022141613"></a>闪光灯。</p>
<p id="p509121385141613"><a name="p509121385141613"></a><a name="p509121385141613"></a>auto：自动。</p>
<p id="p1720496636141613"><a name="p1720496636141613"></a><a name="p1720496636141613"></a>on：打开。</p>
<p id="p185828210141613"><a name="p185828210141613"></a><a name="p185828210141613"></a>off：关闭。</p>
<p id="p1885549880141613"><a name="p1885549880141613"></a><a name="p1885549880141613"></a>torch：常亮。</p>
</td>
</tr>
<tr id="row1652339329141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindstop</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">摄像头在非正常终止时触发，如退出后台等情况。</td>
</tr>
<tr id="row1034537092141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">binderror</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">用户不允许使用摄像头时触发。</td>
</tr>
<tr id="row1924729320141613"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">bindinitdone</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">event</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">相机初始化完成时触发，e.detail = {maxZoom}。</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件：

```
<view>
  <camera
    resolution="medium"
    flash="{{ enableflash }}"
    device-position="{{ position }}"
    bindstop="stop"
    binderror="error"
    bindinitdone="initdone"
    />
  <button bind:tap="takePhoto">takePhoto</button>
</view>
```

js文件：

```
Page({
  onReady: function() {
    this.ctx = has.createCameraContext();
  },
  data: {
    position: 'front',
    enableflash: 'auto'
  },
  error(e) {
    console.error('用户不允许使用摄像头:', e.detail);
  },
  stop(e) {
    console.info('摄像头在非正常终止:', e.detail);
  },
  initdone(e) {
    console.info('相机初始化完成:', e.detail);
  },
  takePhoto() {
    this.ctx.takePhoto({
      success: (res) => {
        console.info('takePhoto success', res);
      },
      fail: (err) => {
        console.error('takePhoto fail', err);
      },
      complete: (res) => {
        console.info('takePhoto complete', res);
      }
    });
  }
});
```


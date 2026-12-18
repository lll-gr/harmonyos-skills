# want参数解析<a name="ZH-CN_TOPIC_0000002515882998"></a>

-   [使用方式](#使用方式)
-   [构造want参数](#构造want参数)
-   [传递参数](#传递参数)
-   [解析参数](#解析参数)

Want参数是应用组件间通信的核心载体对象，作用为启动目标应用/元服务并传递信息。

**图 1**  Want用法示意图

![](figures/zh-cn_image_0000002518226158.png)

## 使用方式<a name="使用方式"></a>

对于需要在ASCF元服务中通过want打开指定页面，整体流程与[启动UIAbility的指定页面](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/uiability-intra-device-interaction#%E8%B0%83%E7%94%A8%E6%96%B9uiability%E6%8C%87%E5%AE%9A%E5%90%AF%E5%8A%A8%E9%A1%B5%E9%9D%A2)类似，但需要关注ASCF元服务将接收指定格式的want内容，所以在构建want参数时需要特殊处理。

## 构造want参数<a name="构造want参数"></a>

在面向ASCF元服务构造want参数时，需要需要在ArkTS工程中指定want.parameters中的内容为\{ ascfPara: \[key: string\]: Object \}结构

ascfPara数据结构

<a name="table217983709141612"></a>
<table><thead align="left"><tr id="row1935043736141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">参数</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">含义</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">备注</th>
</tr>
</thead>
<tbody><tr id="row1960235877141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">path</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">指定跳转的页面路径。</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 "><p id="p2024857907141612"><a name="p2024857907141612"></a><a name="p2024857907141612"></a>1.如path无法找到，将会跳转到元服务首页。</p>
<p id="p1774808452141612"><a name="p1774808452141612"></a><a name="p1774808452141612"></a>2.支持通过path拼接url参数传递数据</p>
</td>
</tr>
</tbody>
</table>

例如：

```
let wantInfo: Want = {
  bundleName: 'com.example.app',  // 目标应用包名
  abilityName: 'DetailAbility',   // 目标Ability名称
  parameters: {                   // 传递的参数
    ascfPara: {
      "path": "pages/index?data=testData", // 指定携带数据data: testData跳转到pages/index页面
    }
  }
};
```

## 传递参数<a name="传递参数"></a>

可通过API/App Linking/服务通知等方式拉起元服务，根据不同的拉起方式want参数的传递也有不同，详细请参考[拉起其他元服务](https://developer.huawei.com/consumer/cn/doc/atomic-guides/start-other-atomicservices)。

## 解析参数<a name="解析参数"></a>

可以在ASCF元服务的onLaunch、onLoad生命周期中获取传递的want参数信息。

```
App({
  onLaunch(options) {        // 监听ASCF框架加载。ASCF框架初始化完成时触发，获取want参数
    let path = options.path;  // 解析want参数
    let data = options.query;
    console.info('data = ', data);
    console.info('path = ', patah);
  }
});
```


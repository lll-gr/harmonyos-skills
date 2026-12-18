# 使用ASCF助手开发<a name="ZH-CN_TOPIC_0000002515723060"></a>

-   [安装使用](#安装使用)
-   [新建/导入项目](#新建导入项目)
    -   [新建项目](#新建项目)
    -   [导入ASCF项目](#导入ascf项目)

-   [转换小程序项目为ASCF项目](#转换小程序项目为ascf项目)
-   [开发指导](#开发指导)
-   [编译元服务](#编译元服务)
-   [功能按钮介绍](#功能按钮介绍)
    -   [选择设备](#选择设备)
    -   [切换编译环境](#切换编译环境)
    -   [热加载开关](#热加载开关)
    -   [打开日志](#打开日志)
    -   [按运行中的元服务包名过滤日志](#按运行中的元服务包名过滤日志)
    -   [按关键字过滤日志](#按关键字过滤日志)
    -   [按日志级别过滤日志](#按日志级别过滤日志)
    -   [按domain过滤日志](#按domain过滤日志)
    -   [缓存最大日志数量](#缓存最大日志数量)
    -   [debug调试](#debug调试)

-   [睫毛图生成工具](#睫毛图生成工具)
-   [开发者主页](#开发者主页)
-   [VSCode顶部搜索框命令](#vscode顶部搜索框命令)
    -   [插件内置命令](#插件内置命令)

-   [插件配置](#插件配置)

为了方便使用VSCode的开发者，ASCF团队开发并维护了VSCode插件——[ASCF开发助手](https://marketplace.visualstudio.com/items?itemName=atomicservice.ascf-plugin-vscode)，提供了一键式项目创建快速转换及调试功能，帮助开发者开发元服务。

>![](public_sys-resources/icon-note.gif) **说明：** 
>在使用VSCode插件前，需要先安装DevEco Studio并配置好环境变量。

![](figures/zh-cn_image_0000002518226114.png)

## 安装使用<a name="安装使用"></a>

在VSCode中，点击“扩展”在应用商店搜索“ASCF Assistant”并选择安装，在侧边栏出现元服务图标![](figures/zh-cn_image_0000002549865887.png)即安装成功。

![](figures/zh-cn_image_0000002518386016.png)

点击元服务图标![](figures/zh-cn_image_0000002549745889.png)即可使用ASCF助手开发。

>![](public_sys-resources/icon-note.gif) **说明：** 
>ASCF助手1.0.7版本新增开发者主页功能，点击元服务图标点击元服务图标![](figures/zh-cn_image_0000002518386038.png)可打开开发者主页，方便开发者开发元服务。详细请参考[开发者主页](#开发者主页)。

## 新建/导入项目<a name="新建导入项目"></a>

### 新建项目<a name="新建项目"></a>

1.  点击新建项目按钮，打开新建项目页。

    ![](figures/zh-cn_image_0000002518226116.png)

2.  按提示配置项目信息并创建项目。

    ![](figures/zh-cn_image_0000002549865889.png)

3.  填写项目配置相关信息，点击完成。

    ![](figures/zh-cn_image_0000002549745891.png)

    <a name="table1759329488141612"></a>
    <table><thead align="left"><tr id="row1413397754141612"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">项目信息</th>
    <th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">描述</th>
    </tr>
    </thead>
    <tbody><tr id="row2147251995141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">App ID</td>
    <td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">可通过在<a href="https://developer.huawei.com/consumer/cn/hdc-console#/" target="_blank" rel="noopener noreferrer">HarmonyOS开发者中心</a>上，可以通过“我的元服务”选择对应元服务，在“应用信息”可查询元服务的appid。</td>
    </tr>
    <tr id="row878004395141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">项目名</td>
    <td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">创建的该项目的项目名。</td>
    </tr>
    <tr id="row355466464141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">项目路径</td>
    <td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">创建的项目保存的路径，请确保选择的路径文件夹为空。</td>
    </tr>
    <tr id="row947933436141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">设备类型</td>
    <td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">可选择元服务可运行的设备类型，当前支持运行在手机/平板上。</td>
    </tr>
    </tbody>
    </table>

    >![](public_sys-resources/icon-note.gif) **说明：** 
    >App ID可以通过[HarmonyOS开发者中心](https://developer.huawei.com/consumer/cn/hdc-console#/)查询，并且当前HarmonyOS Developer Suite插件当前已支持直接元服务生成签名————将对应App ID的签名配置到新建项目根路径下的build-profile.json5文件signingConfigs字段中。
    >例如：
    >![](figures/zh-cn_image_0000002518386040.gif)

### 导入ASCF项目<a name="导入ascf项目"></a>

1.  点击打开ASCF项目按钮。

    ![](figures/zh-cn_image_0000002518226118.png)

2.  通过历史记录右键点击导入ASCF项目。

    ![](figures/zh-cn_image_0000002549865891.png)

## 转换小程序项目为ASCF项目<a name="转换小程序项目为ascf项目"></a>

1.  打开新建的ASCF项目，删除其中的ascf/ascf\_src目录。

2.  点击转换按钮，选择小程序项目\(微信小程序/支付宝小程序\)。

    ![](figures/zh-cn_image_0000002549745893.png)

    转换成功后，可通过右下角打开转换报告查看转换信息。

    ![](figures/zh-cn_image_0000002518386042.png)

    ![](figures/zh-cn_image_0000002518226120.png)

## 开发指导<a name="开发指导"></a>

在开发过程中，ASCF开发助手支持以下特性，能够帮助开发者更便捷、高效地开发元服务。

-   ASCF开发助手支持一键创建页面、组件。

    通过在目录文件下右键，选择一键创建页面，即可快速生成页面所需的文件。

    ![](figures/zh-cn_image_0000002518386026.gif)

-   智能联想，接口补全。

    ![](figures/zh-cn_image_0000002549865893.png)

-   代码高亮，组件属性自动补全。

    ![](figures/zh-cn_image_0000002518386026.gif)

-   一键生成元服务睫毛图。

    ![](figures/zh-cn_image_0000002549745895.png)

    详细请参考[睫毛图生成工具](#睫毛图生成工具)。

## 编译元服务<a name="编译元服务"></a>

可以点击VSCode下方运行按钮，编译元服务。如果已连接设备，会自动在已选择设备上运行元服务。

![](figures/zh-cn_image_0000002518386044.png)

启动构建后，会自动打开ASCF Assistant运行日志面板，可以点击旁边齿轮按钮进行日志级别查看。

![](figures/zh-cn_image_0000002518226122.png)

## 功能按钮介绍<a name="功能按钮介绍"></a>

除了编译运行按钮之外，ASCF助手还提供了常用的功能按钮。

![](figures/zh-cn_image_0000002549865895.png)

### 选择设备<a name="选择设备"></a>

开发者可以点击“选择设备”（[功能按钮介绍](#功能按钮介绍)图中的标注①），选择已连接在电脑的设备。如果连接设备发生变化，需要重新选择。

![](figures/zh-cn_image_0000002549745897.png)

### 切换编译环境<a name="切换编译环境"></a>

开发者可以点击“编译环境”（[功能按钮介绍](#功能按钮介绍)图中的标注②），切换编译环境。

支持调试/发布编译环境。

-   调试环境下使用调试编译，默认不分包，有sourceMap，支持调试。

-   发布环境下使用发布编译环境，将会对代码进行压缩混淆打包。

![](figures/zh-cn_image_0000002518386046.png)

### 热加载开关<a name="热加载开关"></a>

开发者可以点击“热加载”（[功能按钮介绍](#功能按钮介绍)图中的标注③），选择是否开启热加载编译运行。点击运行按钮，即可启动热加载编译运行。

![](figures/zh-cn_image_0000002518226124.png)

### 打开日志<a name="打开日志"></a>

开发者可以点击“打开日志”（[功能按钮介绍](#功能按钮介绍)图中的标注④），开发者可通过日志级别和搜索关键词来筛选日志信息，还可以使用日志导出、折行显示、清空窗口日志等功能。设备连接电脑后可以点击![](figures/zh-cn_image_0000002549865897.png)启动日志功能。

![](figures/zh-cn_image_0000002549745899.png)

设备连接电脑，启动了ASCF元服务后，可以启动HiLog日志功能，查看对应级别日志。

HiLog日志窗口各个按钮的作用为：

![](figures/zh-cn_image_0000002518386048.png)单击该按钮可开启日志进程。

![](figures/zh-cn_image_0000002518226126.png)单击该按钮可暂停日志输出。

![](figures/zh-cn_image_0000002549865899.png)单击该按钮可恢复日志输出。

![](figures/zh-cn_image_0000002549745901.png)单击该按钮可以保存日志缓存到指定文件。

![](figures/zh-cn_image_0000002518386050.png)单击该按钮可以日志自动换行显示，否则日志按行显示。

![](figures/zh-cn_image_0000002518226128.png)单击该按钮可退出日志进程。

### 按运行中的元服务包名过滤日志<a name="按运行中的元服务包名过滤日志"></a>

默认会根据项目的bundleName查询运行中的元服务的进程，查看该进程的日志。如果没有匹配到进程，自动选择“不限制”。如果需要查看启动日志需要先根据“不限制”启动日志，然后再运行元服务。

![](figures/zh-cn_image_0000002549865901.png)

### 按关键字过滤日志<a name="按关键字过滤日志"></a>

支持输入关键字过滤日志。

![](figures/zh-cn_image_0000002549745903.png)

### 按日志级别过滤日志<a name="按日志级别过滤日志"></a>

支持下拉筛选查看不同级别的日志。

![](figures/zh-cn_image_0000002518386052.png)

### 按domain过滤日志<a name="按domain过滤日志"></a>

支持按domain查看日志。默认为0x006F（表示开发者元服务打印的业务日志）。配置空打印所有日志。支持多个逗号分隔（如：0x006F,0x8BF2）。

![](figures/zh-cn_image_0000002518226130.png)

### 缓存最大日志数量<a name="缓存最大日志数量"></a>

默认内存缓存日志最大数量为5000。可以按需配置为更大值。

>![](public_sys-resources/icon-caution.gif) **注意：** 
>-   较多日志数量可能会影响性能，请勿配置太大的值。
>-   修改完之后需要重启日志进程才可生效。

![](figures/zh-cn_image_0000002549865903.png)

### debug调试<a name="debug调试"></a>

开发者可以点击![](figures/zh-cn_image_0000002549745905.png)，选择是否开启调试。点击调试按钮，即可启动debug调试。

![](figures/zh-cn_image_0000002518386054.png)

详细请参考[ASCF助手调试](运行调试元服务.md#ascf助手调试)。

## 睫毛图生成工具<a name="睫毛图生成工具"></a>

睫毛图生成工具分为两部分：IDE工具和SDK。

**IDE工具**

和DevEco Studio中[生成睫毛图](https://developer.huawei.com/consumer/cn/doc/atomic-guides/atomic-service-icon-generation)的方式类似，在ASCF助手中开发也可以直接生成睫毛图。

>![](public_sys-resources/icon-note.gif) **说明：** 
>ASCF助手1.0.5及以上版本支持使用睫毛图生成工具。

1.  在安装ASCF助手并打开ASCF项目之后，在项目中右键任意文件夹，点击“生成睫毛图”即可打开睫毛图生成工具，如下图所示。

    ![](figures/zh-cn_image_0000002518226132.png)

2.  打开睫毛图生成工具之后，按照提示，点击选择一张图片。图片具体格式参考：[元服务图标设计规范](https://developer.huawei.com/consumer/cn/doc/design-guides/ux-guidelines-overview-0000001900384976)。

    ![](figures/zh-cn_image_0000002549865905.png)

3.  选择外圈颜色，点击按钮即可生成睫毛图。

**SDK**

为了满足服务商使用场景，ASCF提供了SDK版本，帮助服务商集成睫毛图生成能力。

1.  在前端项目中安装SDK。

    ```
    npm install @atomicservice/as-icon-generator
    ```

2.  使用SDK。

    ```
    import { AsIconGenerator } from '@atomicservice/as-icon-generator';
    //注意：srcImg既可以是url也可以为image对象
    const img = new Image();
    img.src = 'src/assets/test.jpg';
    const asIconGenerator = new AsIconGenerator({ srcImg: img });
    // 获取颜色
    const colors = await asIconGenerator.getColors();
    // 注意：需要界面中展示出来所有可选的颜色，方便用户能够根据颜色来选择合适的颜色
    asIconGenerator.setColor(colors[0]);
    // 生成图片， HarmonyOS开发者中心: true 表示同时生成HarmonyOS开发者中心中使用的图标
    const result = await asIconGenerator.generate({ HarmonyOS开发者中心: true });
    // result.outputImage
    // result.agcImage
    ```

>![](public_sys-resources/icon-note.gif) **说明：** 
>如果选择的图片存在跨域的问题，由源图片的服务器配置支持跨域。

## 开发者主页<a name="开发者主页"></a>

开发者主页在ASCF项目中的默认效果如下图所示：

![](figures/zh-cn_image_0000002549745907.png)

当未打开ASCF项目时，点击元服务图标，如下图所示。点击图标可以新建、导入ASCF项目或者将小程序项目转换为ASCF项目。

![](figures/zh-cn_image_0000002518386056.png)

**元服务基础信息**

元服务基础信息模块有：元服务睫毛图、AppName、AppID、签名配置、运行时版本五个部分。

![](figures/zh-cn_image_0000002518226134.png)

1.  元服务睫毛图

    开发者主页左上角图标即为当前元服务项目的睫毛图，点击开发者主页左上角的图标，即可打开[睫毛图生成工具](#睫毛图生成工具)。点击睫毛图生成工具界面以外的地方或者点击工具界面下方的“关闭”按钮，可以关闭该工具。

    ![](figures/zh-cn_image_0000002549865907.png)

2.  元服务名称

    AppName即为当前元服务项目的名称，点击“编辑名称”按钮，在弹出的对话框中可以修改元服务名称，之后点击保存即可修改元服务名称。

    ![](figures/zh-cn_image_0000002549745909.png)

3.  AppID

    当前元服务项目的AppID。

4.  元服务签名配置

    显示当前元服务项目是否配置debug或者release签名。

    >![](public_sys-resources/icon-note.gif) **说明：** 
    >根据元服务项目根路径下的build-profile.json5的signingConfigs字段来显示签名是否配置，不支持开发者自定义的targets签名配置。

    点击“参考”，即可打开签名配置参考文档。点击“配置”，会打开build-profile.json5文件，开发者修改signingConfigs字段保存之后，开发者主页会自动刷新签名配置状态。

    ![](figures/zh-cn_image_0000002518386058.png)

5.  运行时版本

    显示当前项目运行时版本。

**快捷操作**

1.  权限配置

    点击“权限配置”，即可打开权限配置窗口。

    >![](public_sys-resources/icon-note.gif) **说明：** 
    >修改、申请权限弹窗中的申请原因和调用时机都不是必填项，具体使用参考：[声明权限-申请应用权限-应用权限管控-程序访问控制-安全-系统 - 华为HarmonyOS开发者](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/declare-permissions)

    ![](figures/zh-cn_image_0000002518226136.png)

    勾选下方“未获取权限”列表中的权限，然后点击“申请权限”按钮，在弹出的界面中输入申请原因和调用时机，点击“保存”按钮后即可添加权限申请配置。

    ![](figures/zh-cn_image_0000002549865909.png)

    勾选上方“已获取权限”列表中的权限，然后点击“修改权限”按钮，在弹出的界面中修改申请原因和调用时机，点击“保存”按钮后即可修改权限申请配置。

    ![](figures/zh-cn_image_0000002549745911.png)

    在勾选权限之后，点击“删除权限”，可以删除不要的权限配置信息

    ![](figures/zh-cn_image_0000002518386060.png)

2.  分析包大小

    >![](public_sys-resources/icon-note.gif) **说明：** 
    >使用分析包大小功能之前，请确保项目是可以正常编译的。

    点击“分析包大小”按钮，即可开始对当前项目的包进行多种维度的分析。

    ![](figures/zh-cn_image_0000002518226138.png)

    点击“关闭服务”，即可关闭包大小分析。

    ![](figures/zh-cn_image_0000002549865911.png)

**基础配置**

1.  元服务域名管理

    点击“编辑域名”按钮，会在浏览器跳打开华为开发者官网[配置服务器域名](https://developer.huawei.com/consumer/cn/doc/atomic-guides/agc-help-harmonyos-server-domain)指南页面，方便查看配置指南文档。

2.  开发能力

    点击“前往配置”按钮，会在浏览器跳打开华为开发者官网[为HarmonyOS应用开启华为开放能力](https://developer.huawei.com/consumer/cn/doc/app/agc-help-create-app-0000002247955506#section1817619495251)指南页面，方便查看配置指南文档。

**资源中心**

点击“开发者文档”、“接口文档”、“服务商文档”、“鸿蒙小助手”、“元服务社区”这几个按钮，将在浏览器打开华为开发者官网相应的指导文档，方便查看相应的指导文档。

## VSCode顶部搜索框命令<a name="vscode顶部搜索框命令"></a>

如图所示，可以执行ASCF相关的命令。

![](figures/zh-cn_image_0000002549745913.png)

### 插件内置命令<a name="插件内置命令"></a>

<a name="table2081473859141612"></a>
<table><thead align="left"><tr id="row635651278141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">ID</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">标题</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1733208848141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.addProject</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Create ASCF Project</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">创建ASCF项目</td>
</tr>
<tr id="row269971573141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfBuild</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Build ASCF</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">构建ASCF</td>
</tr>
<tr id="row1785220737141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfBuild.clean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Clean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">清除</td>
</tr>
<tr id="row1408532666141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfBuild.install</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Install dependencies</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">安装依赖</td>
</tr>
<tr id="row1971611375141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfBuild.stop</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Stop build ASCF</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">停止构建</td>
</tr>
<tr id="row1113723046141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfBuild.sync</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Sync</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">同步</td>
</tr>
<tr id="row519755183141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfBuildAndDebug</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Build and debug ASCF</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">构建并调试ASCF</td>
</tr>
<tr id="row1983126507141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfBuildAndDebug.stop</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Stop build ASCF</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">停止构建</td>
</tr>
<tr id="row1553821113141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfBuildApp</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Build ASCF App</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">构建ASCF App</td>
</tr>
<tr id="row137181724141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfDebugger.start</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Start Debugger</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">启动调试</td>
</tr>
<tr id="row161398336141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.ascfDebugger.stop</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Stop Debugger</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">关闭调试</td>
</tr>
<tr id="row1634336956141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.chooseDevice</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Choose device</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">选择设备</td>
</tr>
<tr id="row552791534141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.createAscfComponent</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">New ASCF Component</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">创建ASCF组件</td>
</tr>
<tr id="row899718568141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.createAscfPage</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">New ASCF Page</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">创建ASCF页面</td>
</tr>
<tr id="row1616417633141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.createServiceWidget</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">New ASCF Service Widget</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">创建ASCF服务卡片</td>
</tr>
<tr id="row848404223141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.deleteRecentProject</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Remove recent ASCF project</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">移除最近的ASCF项目</td>
</tr>
<tr id="row1096359930141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.hilog</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Hilog</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">Hilog</td>
</tr>
<tr id="row340811961141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.hilog.stop</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Stop Hilog</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">停止Hilog</td>
</tr>
<tr id="row1079756015141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.importProject</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Import miniprogram</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">转换小程序资源</td>
</tr>
<tr id="row368084122141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.initTypings</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Init typings</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">初始化typings</td>
</tr>
<tr id="row776463142141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.openProject</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Open ASCF project</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">导入ASCF项目</td>
</tr>
<tr id="row1112590994141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.openSelectProject</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Open ASCF project</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">导入ASCF项目</td>
</tr>
<tr id="row2056394073141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.showConvertReport</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Show convert report</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">显示转换报告</td>
</tr>
<tr id="row592854611141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.startAbility</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Start ability</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">启动</td>
</tr>
</tbody>
</table>

## 插件配置<a name="插件配置"></a>

ASCF助手插件支持设置运行配置，可通过VSCode左下角齿轮按钮![](figures/zh-cn_image_0000002518386062.png)打开“管理”菜单 -\> 选择“设置” -\> 在搜索设置中输入ascf-plugin，可设置ASCF助手插件的行为。

<a name="table858569413141612"></a>
<table><thead align="left"><tr id="row665228520141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">ID</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">描述</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">默认值</th>
</tr>
</thead>
<tbody><tr id="row92218870141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.devecoSdkHome</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">DEVECO SDK位置</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">“”</td>
</tr>
<tr id="row2097018444141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.forceNewWindow</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">以新窗口打开新建项目</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">false</td>
</tr>
<tr id="row1605351283141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascf-plugin.hilogDomains</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Hilog关键字</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">"0x006F"</td>
</tr>
</tbody>
</table>

如何配置插件请参考：

![](figures/zh-cn_image_0000002518226140.gif)


# 获取ASCF插件<a name="ZH-CN_TOPIC_0000002547442875"></a>

-   [在DevEco Studio中使用](#在deveco-studio中使用)
    -   [获取方式](#获取方式)
    -   [自动升级ASCF Plugin](#自动升级ascf-plugin)
    -   [升级已有项目的ASCF运行时版本](#升级已有项目的ascf运行时版本)
    -   [升级已有项目的ASCF Toolkit版本](#升级已有项目的ascf-toolkit版本)

-   [在VS Code中使用](#在vs-code中使用)
    -   [获取方式](#获取方式-1)

## 在DevEco Studio中使用<a name="在deveco-studio中使用"></a>

### 获取方式<a name="获取方式"></a>

1.  单击[链接下载](https://developer.huawei.com/consumer/cn/download/)，下载ASCF Plugin。

2.  在DevEco Studio中，手动安装插件。

    在DevEco Studio顶部菜单栏中选择“**File**  \>  **Setting**”。在打开的设置框中，选择“**Plugins**”。在“**Plugins**”页签中，点击“顶部的齿轮![](figures/zh-cn_image_0000002549745867.png)  \>  **Install Plugin from Disk...**  ”，将插件手动安装到DevEco Studio中。

    >![](public_sys-resources/icon-caution.gif) **注意：** 
    >请直接安装下载的zip文件，不要解压后安装。MacOS用户如果使用Safari浏览器下载，请关闭自动解压缩功能。

ASCF框架版本发布的新增特性及变更说明请查阅[版本变更说明](zh-cn_topic_0000002547442995.md)。

### 自动升级ASCF Plugin<a name="自动升级ascf-plugin"></a>

ASCF Plugin新版本发布后，支持自动检查版本并提示升级，请确保能够正常访问互联网。

### 升级已有项目的ASCF运行时版本<a name="升级已有项目的ascf运行时版本"></a>

修改entry/oh-package.json5中的"@atomicservice/ascfapi": "^1.0.0"为最新的已发布ohpm中的@atomicservice/ascfapi版本。

### 升级已有项目的ASCF Toolkit版本<a name="升级已有项目的ascf-toolkit版本"></a>

**场景1**：当前为1.0.1版本，升级到1.0.2版本：

请手动修改hvigor/hvigor-config.json5的dependencies设置为"@atomicservice/ascf-toolkit-hvigor-plugin": "\~1.0.2"。

**场景2**：在beta版本阶段，当前为1.0.1版本，升级到1.0.1-beta.1版本：

请手动修改hvigor/hvigor-config.json5的dependencies设置为"@atomicservice/ascf-toolkit-hvigor-plugin": "\~1.0.1-beta.1"。

## 在VS Code中使用<a name="在vs-code中使用"></a>

### 获取方式<a name="获取方式-1"></a>

在VSCode中，点击“扩展”，在应用商店搜索“ASCF Assistant”并选择安装。

![](figures/zh-cn_image_0000002518386016.png)

在侧边栏出现元服务图标![](figures/zh-cn_image_0000002518226094.png)即安装成功。

![](figures/zh-cn_image_0000002549865867.png)


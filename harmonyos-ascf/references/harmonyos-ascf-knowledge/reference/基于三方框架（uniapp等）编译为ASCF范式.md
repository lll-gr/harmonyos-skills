# 基于三方框架（uniapp等）编译为ASCF范式<a name="ZH-CN_TOPIC_0000002515723058"></a>

-   [uniapp编译为元服务](#uniapp编译为元服务)
-   [其他三方框架适配元服务](#其他三方框架适配元服务)

当前已有部分三方框架支持通过ASCF框架，将工程编译为元服务。

## uniapp编译为元服务<a name="uniapp编译为元服务"></a>

请参考uniapp官方提供[HarmonyOS元服务](https://uniapp.dcloud.net.cn/tutorial/mp-harmony/intro.html)指南。

**适配元服务的建议如下：**

1.  了解项目代码，熟悉当前项目的页面布局和功能特性，通过代码审查理解接口调用及页面处理流程，并梳理组件和接口清单。

2.  使用MP-HARMONY条件编译方式，适配编译为元服务。

3.  仔细阅读[开发指南](开发指南.md)，以适配平台相关功能和规范要求，然后编译为（ASCF范式）后，将编译产物dist/build/mp-harmony拷贝到ascf/ascf\_src目录后，参考Hello ASCF工程调试运行。

## 其他三方框架适配元服务<a name="其他三方框架适配元服务"></a>

ASCF框架采用类似小程序的范式，基于[ASCF框架](文件结构.md)即可将三方框架适配支持元服务。如果有需要使用三方框架开发元服务的诉求，可以将诉求反馈给我们，华为运营人员将在1-3个工作日内为你答复。

反馈邮箱地址：atomicservice@huawei.com

邮件标题：\[ASCF三方框架适配元服务诉求\]-\[元服务名称\]-\[APP ID\]-\[Developer ID\]，APP ID等查询方法见下方基础信息。

邮件内容：说明需要使用的相关的信息。

<a name="table992925190141612"></a>
<table><thead align="left"><tr id="row502356066141612"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">基础信息</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">描述</th>
</tr>
</thead>
<tbody><tr id="row154071008141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">元服务名称</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">应用市场上架的元服务名称。</td>
</tr>
<tr id="row1249770474141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">APP ID</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">登录<a href="https://developer.huawei.com/consumer/cn/service/josp/agc/index.html#/" target="_blank" rel="noopener noreferrer">华为开发者联盟</a>，在“我的项目 &gt; 项目设置 &gt; 常规 &gt; 应用-APP ID”中获取。</td>
</tr>
<tr id="row1145284445141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">Developer ID</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">开发者用于调试的华为账号；登录<a href="https://developer.huawei.com/consumer/cn/service/josp/agc/index.html#/" target="_blank" rel="noopener noreferrer">华为开发者联盟</a>，在“我的项目 &gt; 项目设置 &gt; 常规 &gt; 开发者 &gt; Developer ID"中获取。</td>
</tr>
</tbody>
</table>


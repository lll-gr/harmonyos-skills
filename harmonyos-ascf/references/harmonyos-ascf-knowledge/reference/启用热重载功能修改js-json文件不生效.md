# 启用热重载功能修改js/json文件不生效<a name="ZH-CN_TOPIC_0000002547442993"></a>

**问题现象**

修改js/json文件出现热重载功能不生效，日志报错：

BundleResourceLoader --\> request -\> fetch bundle resource from ascfDevServer failed, name: undefined, message: It is not allowed to access this domain

**可能原因**

设备没有开启“开发中元服务豁免管控”选项。

**解决措施**

在[开发者选项](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/ide-developer-mode#section530763213432)中，开启“开发中元服务豁免管控”。

通过HiLog快速查看error日志方法：

1.  点击DevEco Studio底部的Log。

    ![](figures/zh-cn_image_0000002549745947.png)

2.  在搜索栏搜索“fetch bundle resource from ascfDevServer failed, name”。

    ![](figures/zh-cn_image_0000002518386096.png)


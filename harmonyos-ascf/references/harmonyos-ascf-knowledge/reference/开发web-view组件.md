# 开发web-view组件<a name="ZH-CN_TOPIC_0000002547362903"></a>

-   [开发准备](#开发准备)
-   [JS SDK](#js-sdk)

web-view用于在元服务中嵌入网页内容，它作为一个容器，能够将网页内容直接集成到元服务的界面中，使得用户可以在不离开元服务的情况下浏览网页，为用户提供无缝的浏览体验。

## 开发准备<a name="开发准备"></a>

1.  开始开发前，请确保已完成[业务域名配置](https://developer.huawei.com/consumer/cn/doc/atomic-guides/agc-help-harmonyos-business-domain)。

2.  需要获取安装JS SDK，具体方法请参照[JS SDK](#js-sdk)。

3.  对应接口能力可参考[web-view](web-view.md)。

## JS SDK<a name="js-sdk"></a>

**获取安装**

可以通过NPM方式，将JS SDK集成到工程。

**安装方法**

在目标路径下打开cmd命令窗口，并执行以下npm命令，获得对应的js文件。

```
npm install @atomicservice/ascf-web-sdk
```

**使用方法**

**es6**

```
import has from '@atomicservice/ascf-web-sdk';

has.ascfweb.getEnv((res) => {
   console.info('success: ', res);
});
```

**umd**

```
<script src="../dist/ascf-web-sdk.umd.js"></script>
<script>
  has.ascfweb.getEnv((res) => {
    console.info('success: ', res);
  });
</script>
```

在命令行中看到打印成功的结果，则说明已成功安装sdk，可以开发使用web-view组件。

>![](public_sys-resources/icon-note.gif) **说明：** 
>复制npm安装包里面的ascf-web-sdk.umd.js文件，放到项目的静态资源目录后，需要将上述示例中script的src引用的目录改为对应的路径。

**UserAgent**

使用web-view访问服务器，会在系统的UserAgent追加ASCF/Appid，用于判断是否运行在元服务ASCF框架。

示例：

\*\*\*\*\*\*表示原始UserAgent内容。

```
****** ASCF/1234567890123456
```

通过UserAgent，可以判断H5页面是否在ASCF中打开。

**示例**

```
const isAscfWebview = window.navigator.userAgent.includes('ASCF');  // true
```

当isAscfWebview为true时，H5页面就已经在ASCF中成功打开了。


# 使用ASCF命令行工具<a name="ZH-CN_TOPIC_0000002547362887"></a>

-   [安装命令行工具](#安装命令行工具)
-   [转换小程序代码为ASCF框架](#转换小程序代码为ascf框架)
-   [编译ASCF源代码](#编译ascf源代码)
-   [开启热重载](#开启热重载)
-   [命令行指令选项索引](#命令行指令选项索引)
-   [使用npm包](#使用npm包)

ASCF为开发者提供了命令行工具，可用于控制ASCF工具的调试功能以及转换和编译行为。

## 安装命令行工具<a name="安装命令行工具"></a>

通过以下指令，可以安装命令行工具：

```
npm install @atomicservice/ascf-toolkit -g
```

并通过“-h”获取使用帮助：

```
ascf -h
```

## 转换小程序代码为ASCF框架<a name="转换小程序代码为ascf框架"></a>

通过以下指令，获取ASCF工具转换行为使用帮助：

```
ascf convert -h
```

通过“-i”填入小程序的文件目录，以及通过“-o”填入转换后的文件输出目录。转换后请参考[开发指南](开发指南.md#适配平台功能和要求)适配平台相关功能和规范要求。

```
ascf convert -i .\path\to\miniprogram -o .path\to\atomicservice-project
```

## 编译ASCF源代码<a name="编译ascf源代码"></a>

通过以下指令，获取ASCF工具编译行为使用帮助：

```
ascf compile -h
```

以下为编译的示例指令：

```
ascf compile .\path\to\atomicservice-project
```

## 开启热重载<a name="开启热重载"></a>

通过以下指令，启动热重载功能：

```
ascf compile .\path\to\atomicservice-project --serve
```

使用热重载功能前，请确保设备已开启“开发中元服务豁免管控”选项（可在[开发者选项](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/ide-developer-mode#section530763213432)中开启）。

## 命令行指令选项索引<a name="命令行指令选项索引"></a>

<a name="table1148818979141612"></a>
<table><thead align="left"><tr id="row1534227325141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">分类</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">选项</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">作用</th>
</tr>
</thead>
<tbody><tr id="row1259402786141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">通用</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">-h</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">获取命令行帮助指南。</td>
</tr>
<tr id="row985699899141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">通用</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">-c</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">清理转换输出目录。</td>
</tr>
<tr id="row31433692141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">通用</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">--logging=[level]</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p203083860141612"><a name="p203083860141612"></a><a name="p203083860141612"></a>控制日志打印最低级别，level从低到高为：调试、信息、警告、错误四个等级。</p>
<p id="p861644564141612"><a name="p861644564141612"></a><a name="p861644564141612"></a>相对应的取值为：debug、info、warn、error。</p>
<p id="p1968821348141612"><a name="p1968821348141612"></a><a name="p1968821348141612"></a><strong id="b416657261141612"><a name="b416657261141612"></a><a name="b416657261141612"></a>默认值</strong>：info。</p>
</td>
</tr>
<tr id="row993603378141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">转换</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">--notaddtodo</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">对于不支持的接口不在源码中添加TODO行提示，减少对源码的污染。</td>
</tr>
<tr id="row1974934981141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">编译</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">-m</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">开启debug编译。</td>
</tr>
<tr id="row1626832089141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">编译</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">-p</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">显示当前编译进度。</td>
</tr>
<tr id="row1805306286141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">编译</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">--swc</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">使用swc编译js代码，提升编译效率。</td>
</tr>
<tr id="row27898718141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">编译</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">--devtool=[type]</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1985174128141612"><a name="p1985174128141612"></a><a name="p1985174128141612"></a>自定义source map的生成行为。type取值为Source Map的生成方式。</p>
<p id="p296353004141612"><a name="p296353004141612"></a><a name="p296353004141612"></a><strong id="b1760314722141612"><a name="b1760314722141612"></a><a name="b1760314722141612"></a>默认值</strong>：eval-cheap-source-map。</p>
</td>
</tr>
<tr id="row362234037141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">编译</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">--templateHoist</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1386678947141612"><a name="p1386678947141612"></a><a name="p1386678947141612"></a>将模板提升到页面域，减少重复的编译代码，减少包体积。</p>
<p id="p375422492141612"><a name="p375422492141612"></a><a name="p375422492141612"></a>对于使用Taro框架转换的元服务，需要配置templateHoist配置。</p>
</td>
</tr>
<tr id="row627522166141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">编译</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">--skipApiValidator</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">跳过接口与组件的支持性校验，提升编译性能。</td>
</tr>
<tr id="row1177980377141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">编译</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">--serve</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1191550407141612"><a name="p1191550407141612"></a><a name="p1191550407141612"></a>开启热重载功能。</p>
<p id="p1706027817141612"><a name="p1706027817141612"></a><a name="p1706027817141612"></a><strong id="b446129865141612"><a name="b446129865141612"></a><a name="b446129865141612"></a>依赖关系</strong>：</p>
<p id="p1243917541141612"><a name="p1243917541141612"></a><a name="p1243917541141612"></a>ASCF运行时版本≥1.0.10</p>
<p id="p878708841141612"><a name="p878708841141612"></a><a name="p878708841141612"></a>ASCF Toolkit版本≥1.0.4</p>
<p id="p300953265141612"><a name="p300953265141612"></a><a name="p300953265141612"></a><strong id="b305542507141612"><a name="b305542507141612"></a><a name="b305542507141612"></a>说明：</strong></p>
<p id="p454867373141612"><a name="p454867373141612"></a><a name="p454867373141612"></a>建议在开启热重载功能时，同时使用swc编译，以提升热重载效率。</p>
</td>
</tr>
<tr id="row674724030141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">编译</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">--disableSubpackages</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p679098095141612"><a name="p679098095141612"></a><a name="p679098095141612"></a>在debug编译的情况下，将分包合并到主包以提升构建性能。</p>
<p id="p812635319141612"><a name="p812635319141612"></a><a name="p812635319141612"></a><strong id="b233280124141612"><a name="b233280124141612"></a><a name="b233280124141612"></a>依赖关系：</strong></p>
<p id="p1670880747141612"><a name="p1670880747141612"></a><a name="p1670880747141612"></a>ASCF Toolkit版本≥1.0.4</p>
<p id="p483796222141612"><a name="p483796222141612"></a><a name="p483796222141612"></a> <strong id="b802020398141612"><a name="b802020398141612"></a><a name="b802020398141612"></a>说明：</strong></p>
<p id="p915173874141612"><a name="p915173874141612"></a><a name="p915173874141612"></a>可以指定该参数为false关闭此功能，此时在debug编译时，不会将分包合并到主包。</p>
</td>
</tr>
</tbody>
</table>

## 使用npm包<a name="使用npm包"></a>

1.  安装npm包。

    在package.json所在的ascf\_src目录中执行命令安装npm包：

    ```
    npm install
    ```

2.  构建 npm。

    通过以下命令构建：

    ```
    ascf buildNpm <projectRoot>
    ```

    如果使用DevEco Studio开发ASCF工程， 可以直接使用下面命令构建：

    ```
    hvigorw buildNpm
    ```


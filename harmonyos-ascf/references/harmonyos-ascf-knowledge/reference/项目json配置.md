# 项目json配置<a name="ZH-CN_TOPIC_0000002547362909"></a>

-   [packOptions](#packoptions)
-   [experimental](#experimental)

通过项目配置文件可以配置编译行为，方便开发者使用编译工具。

>![](public_sys-resources/icon-caution.gif) **注意：** 
>当开发者使用hvigor插件参数或者命令行参数控制编译行为与项目配置文件相冲突时，将会按照参数优先级覆写。
>参数优先级为：用户自定义\(hvigor插件参数或者命令行参数\) \> 配置文件\(ascf.config.json\) \> ascf系统默认。

**依赖关系**：ASCF Toolkit版本≥1.0.4

可以在项目根目录下新建ascf.config.json文件对项目进行配置。

<a name="table1233845439141612"></a>
<table><thead align="left"><tr id="row1498267168141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row2020538753141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">packOptions</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">打包配置选项。</td>
</tr>
<tr id="row1626351548141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">swc</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p990715927141612"><a name="p990715927141612"></a><a name="p990715927141612"></a>默认使用babel编译，开启后使用swc编译，提升编译构建性能。</p>
<p id="p973664527141612"><a name="p973664527141612"></a><a name="p973664527141612"></a><strong id="b771705228141612"><a name="b771705228141612"></a><a name="b771705228141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
<tr id="row390280747141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">templateHoist</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1943145900141612"><a name="p1943145900141612"></a><a name="p1943145900141612"></a>类Taro框架（采用了base.hxml模板技术）情况下设置为true，可减少重复的编译代码，减少包体积。</p>
<p id="p419693794141612"><a name="p419693794141612"></a><a name="p419693794141612"></a><strong id="b1810611160141612"><a name="b1810611160141612"></a><a name="b1810611160141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
<tr id="row498906407141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">disableSubpackages</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p2104583946141612"><a name="p2104583946141612"></a><a name="p2104583946141612"></a>在debug编译的情况下，将分包合并到主包以提升构建性能。</p>
<p id="p1774554104141612"><a name="p1774554104141612"></a><a name="p1774554104141612"></a><strong id="b294223845141612"><a name="b294223845141612"></a><a name="b294223845141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
<tr id="row519481029141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">skipApiValidator</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p211620001141612"><a name="p211620001141612"></a><a name="p211620001141612"></a>跳过接口与组件的支持性校验，提升编译性能。</p>
<p id="p2104916312141612"><a name="p2104916312141612"></a><a name="p2104916312141612"></a><strong id="b145783951141612"><a name="b145783951141612"></a><a name="b145783951141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
<tr id="row1632055192141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">logging</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p940714439141612"><a name="p940714439141612"></a><a name="p940714439141612"></a>控制日志打印最低级别，level从低到高为：</p>
<p id="p2116351971141612"><a name="p2116351971141612"></a><a name="p2116351971141612"></a>- debug：调试</p>
<p id="p1860863148141612"><a name="p1860863148141612"></a><a name="p1860863148141612"></a>- info：信息</p>
<p id="p1999770538141612"><a name="p1999770538141612"></a><a name="p1999770538141612"></a>- warn：警告</p>
<p id="p1961702727141612"><a name="p1961702727141612"></a><a name="p1961702727141612"></a>- error：错误</p>
<p id="p1047203149141612"><a name="p1047203149141612"></a><a name="p1047203149141612"></a><strong id="b818109371141612"><a name="b818109371141612"></a><a name="b818109371141612"></a>默认值</strong>：info。</p>
<p id="p223344237141612"><a name="p223344237141612"></a><a name="p223344237141612"></a><strong id="b670788348141612"><a name="b670788348141612"></a><a name="b670788348141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
<tr id="row533216902141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">devtool</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p2067906437141612"><a name="p2067906437141612"></a><a name="p2067906437141612"></a>自定义Source Map的生成行为。type取值为Source Map的生成方式。</p>
<p id="p885130539141612"><a name="p885130539141612"></a><a name="p885130539141612"></a><strong id="b481487160141612"><a name="b481487160141612"></a><a name="b481487160141612"></a>默认值</strong>：eval-cheap-source-map</p>
<p id="p1863199390141612"><a name="p1863199390141612"></a><a name="p1863199390141612"></a><strong id="b1694430574141612"><a name="b1694430574141612"></a><a name="b1694430574141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
<tr id="row424199513141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">cache</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">boolean | Object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1382651823141612"><a name="p1382651823141612"></a><a name="p1382651823141612"></a>支持false关闭，默认开启。参考webpack的cache配置。</p>
<p id="p1711580638141612"><a name="p1711580638141612"></a><a name="p1711580638141612"></a><strong id="b390660899141612"><a name="b390660899141612"></a><a name="b390660899141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
<tr id="row524583176141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ascfDebugger</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1971859722141612"><a name="p1971859722141612"></a><a name="p1971859722141612"></a>配置为brk，会开启首行断点。</p>
<p id="p1928670338141612"><a name="p1928670338141612"></a><a name="p1928670338141612"></a><strong id="b22080593141612"><a name="b22080593141612"></a><a name="b22080593141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
<tr id="row830567301141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">externalSwcHelpers</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1429506426141612"><a name="p1429506426141612"></a><a name="p1429506426141612"></a>@swc/helpers的external模式纠错构建路径。仅swc功能异常情况下配置false关闭。</p>
<p id="p1429698677141612"><a name="p1429698677141612"></a><a name="p1429698677141612"></a><strong id="b16462637141612"><a name="b16462637141612"></a><a name="b16462637141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
<tr id="row629583161141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 "><a href="#experimental">experimental</a></td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">Object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p39420322141612"><a name="p39420322141612"></a><a name="p39420322141612"></a>实验性功能配置。</p>
<p id="p1086303630141612"><a name="p1086303630141612"></a><a name="p1086303630141612"></a><strong id="b257411219141612"><a name="b257411219141612"></a><a name="b257411219141612"></a>依赖关系</strong>：ASCF Toolkit版本≥1.0.9</p>
</td>
</tr>
</tbody>
</table>

## packOptions<a name="packoptions"></a>

可以使用packOptions.ignore字段，对指定的文件或者文件夹跳过编译打包，这些文件或文件夹将不会出现在编译产物中。

<a name="table1250644573141612"></a>
<table><thead align="left"><tr id="row1952250565141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row190533689141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">路径或排除规则。</td>
</tr>
<tr id="row585836584141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 "><p id="p1129307860141612"><a name="p1129307860141612"></a><a name="p1129307860141612"></a>排除的类型，可选值有：</p>
<p id="p499790733141612"><a name="p499790733141612"></a><a name="p499790733141612"></a>- folder：文件夹</p>
<p id="p829388035141612"><a name="p829388035141612"></a><a name="p829388035141612"></a>- file：文件</p>
<p id="p280339159141612"><a name="p280339159141612"></a><a name="p280339159141612"></a>- suffix：后缀</p>
<p id="p220067796141612"><a name="p220067796141612"></a><a name="p220067796141612"></a>- prefix：前缀</p>
<p id="p287917484141612"><a name="p287917484141612"></a><a name="p287917484141612"></a>- regexp：正则表达式</p>
<p id="p907478621141612"><a name="p907478621141612"></a><a name="p907478621141612"></a>- glob：Glob规则</p>
</td>
</tr>
</tbody>
</table>

**示例：**

```
{
  "packOptions": {
    "ignore": [
      {
        "type": "file",
        "value": "test/test.js"
      },
      {
        "type": "folder",
        "value": "test"
      },
      {
        "type": "suffix",
        "value": ".png"
      },
      {
        "type": "prefix",
        "value": "sub-"
      },
      {
        "type": "glob",
        "value": "test/*.js"
      },
      {
        "type": "regexp",
        "value": "^sub.*\\.js$"
      }
    ]
  }
}
```

>![](public_sys-resources/icon-note.gif) **说明：** 
>为了确保运行正常，packOptions.ignore字段对app.json中配置的页面以及使用到的组件不生效。

## experimental<a name="experimental"></a>

实验性特性。可以通过配置实验性特性，允许开发者开启和尝试实验性功能。

>![](public_sys-resources/icon-caution.gif) **注意：** 
>ASCF Toolkit可能会对实验性功能做一些调整，并在更新日志中对这些变动进行详细的说明。因此，如果你使用了实验性特性，请留意 ASCF Toolkit 版本的更新日志。

<a name="table605368747141612"></a>
<table><thead align="left"><tr id="row421829773141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1409642999141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">cacheBaseHxml</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">对于templateHoist为true情况下会默认开启base.hxml构建缓存。异常情况下可以配置false关闭缓存。</td>
</tr>
</tbody>
</table>


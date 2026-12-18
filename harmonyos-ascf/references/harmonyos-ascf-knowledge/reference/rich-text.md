# rich-text<a name="ZH-CN_TOPIC_0000002547442923"></a>

-   [约束与限制](#约束与限制)
-   [属性](#属性)
    -   [nodes](#nodes)
    -   [受信任的HTML节点及属性](#受信任的html节点及属性)

-   [示例](#示例)

富文本容器。文本内容直接写在标签内容区。

**起始版本：**  1.0.0

## 约束与限制<a name="约束与限制"></a>

-   文本内容只支持静态内容。
-   由于实时编译，文本内容尽量不要频繁改变，否则可能导致性能问题。

## 属性<a name="属性"></a>

<a name="table329067479141612"></a>
<table><thead align="left"><tr id="row2006559370141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">名称</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">类型</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">默认值</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
<th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
</tr>
</thead>
<tbody><tr id="row498836676141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">nodes</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">array/string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">[]</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">节点列表/HTML String。</td>
</tr>
<tr id="row1653304022141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">space</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">-</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 "><p id="p1181786173141612"><a name="p1181786173141612"></a><a name="p1181786173141612"></a>显示连续空格，取值为ensp、emsp、nbsp：</p>
<p id="p433323021141612"><a name="p433323021141612"></a><a name="p433323021141612"></a>ensp：中文字符空格一半大小。</p>
<p id="p374209804141612"><a name="p374209804141612"></a><a name="p374209804141612"></a>emsp：中文字符空格大小。</p>
<p id="p1361288842141612"><a name="p1361288842141612"></a><a name="p1361288842141612"></a>nbsp：根据字体设置的空格大小。</p>
</td>
</tr>
<tr id="row64832727141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">user-select</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">boolean</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">false</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
<td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">文本是否可选。</td>
</tr>
</tbody>
</table>

### nodes<a name="nodes"></a>

现支持两种节点，通过type来区分，分别是元素节点和文本节点，默认是元素节点，在富文本区域里显示的HTML节点。

-   **元素节点：type = node**

    <a name="table1497622856141612"></a>
    <table><thead align="left"><tr id="row896519806141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">属性</th>
    <th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">说明</th>
    <th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">类型</th>
    <th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
    <th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
    </tr>
    </thead>
    <tbody><tr id="row298990651141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">name</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">标签名</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">string</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">支持部分受信任的 HTML 节点。</td>
    </tr>
    <tr id="row1680416197141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">attrs</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">属性</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">object</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">支持部分受信任的属性，遵循 Pascal 命名法。</td>
    </tr>
    <tr id="row347806614141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">children</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">子节点列表</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">array</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">否</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">结构和 nodes 一致。</td>
    </tr>
    </tbody>
    </table>

-   **文本节点：type = text**

    <a name="table984893951141612"></a>
    <table><thead align="left"><tr id="row9173857141612"><th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.1">属性</th>
    <th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.2">说明</th>
    <th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.3">类型</th>
    <th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.4">必填</th>
    <th class="cellrowborder" valign="top" width="20%" id="mcps1.1.6.1.5">描述</th>
    </tr>
    </thead>
    <tbody><tr id="row2100222208141612"><td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.1 ">text</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.2 ">文本</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.3 ">string</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.4 ">是</td>
    <td class="cellrowborder" valign="top" width="20%" headers="mcps1.1.6.1.5 ">支持entities。</td>
    </tr>
    </tbody>
    </table>

### 受信任的HTML节点及属性<a name="受信任的html节点及属性"></a>

>![](public_sys-resources/icon-note.gif) **说明：** 
>-   全局支持class和style属性，**不支持id属性**。
>-   如果使用了不受信任的HTML节点，该节点及其所有子节点将会被移除。
>-   name属性大小写不敏感，建议使用小写。
>-   rich-text里面写js不支持事件执行。
>-   attrs属性不支持id支持 class。

<a name="table1043446936141612"></a>
<table><thead align="left"><tr id="row2074537144141612"><th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.1">节点</th>
<th class="cellrowborder" valign="top" width="50%" id="mcps1.1.3.1.2">属性</th>
</tr>
</thead>
<tbody><tr id="row1951018029141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">a</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1813676878141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">abbr</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1273959377141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">address</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row735703978141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">article</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row194564127141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">aside</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row807249338141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">b</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row990859676141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">bdi</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row410601835141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">bdo</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">dir</td>
</tr>
<tr id="row1081612328141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">big</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row2113214735141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">blockquote</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row433443665141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">br</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row617405191141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">caption</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1731743212141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">center</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row26493253141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">cite</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1821936828141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">code</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row982445335141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">col</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">span, width</td>
</tr>
<tr id="row2100298992141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">colgroup</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">span, width</td>
</tr>
<tr id="row307943826141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">dd</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1047288036141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">del</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row607077651141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">div</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row2071214514141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">dl</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row2144117307141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">dt</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1174287655141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">em</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1287127760141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">fieldset</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1492987659141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">font</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row618518302141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">footer</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row965052513141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">h1</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1769658035141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">h2</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1324480147141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">h3</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1690539082141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">h4</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1173342975141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">h5</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row97500493141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">h6</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1800774879141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">header</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row858829472141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">hr</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row804826120141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">i</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row157822306141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">img</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">alt, src, height, width</td>
</tr>
<tr id="row55497267141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">ins</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row680968223141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">label</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row475068179141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">legend</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row2094117630141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">li</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row423140445141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">mark</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row421146209141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">nav</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1162274788141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">ol</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">start, type</td>
</tr>
<tr id="row137815548141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">p</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row183003734141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">pre</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1161249853141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">q</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row692732156141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">rt</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1408386868141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">ruby</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row299283882141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">s</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row891957294141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">section</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row94258993141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">small</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1978734576141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">span</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row388759084141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">strong</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row840246125141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">sub</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1217921173141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">sup</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row53072972141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">table</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">width</td>
</tr>
<tr id="row1924978109141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">tbody</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1657555440141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">td</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">colspan, rowspan, height, width</td>
</tr>
<tr id="row471233655141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">tfoot</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row859707411141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">th</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">colspan, rowspan, height, width</td>
</tr>
<tr id="row2070285231141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">thead</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row67518812141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">tr</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row596432440141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">tt</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row1734835902141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">u</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
<tr id="row780853780141612"><td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.1 ">ul</td>
<td class="cellrowborder" valign="top" width="50%" headers="mcps1.1.3.1.2 ">-</td>
</tr>
</tbody>
</table>

## 示例<a name="示例"></a>

hxml文件

```
<view>
  <view>通过HTML String渲染</view>
  <view>
    <scroll-view scroll-y>{{htmlSnip}}</scroll-view>
    <button type="primary" bindtap="renderHtml">渲染HTML</button>
    <block has:if="{{renderedByHtml}}">
      <rich-text nodes="{{htmlSnip}}" user-select="{{true}}"></rich-text>
    </block>
  </view>
</view>
<view>
  <view>通过节点渲染</view>
  <view>
    <scroll-view scroll-y>{{nodeSnip}}</scroll-view>
    <button type="primary" bindtap="renderNode">渲染Node</button>
    <block has:if="{{renderedByNode}}">
      <rich-text nodes="{{nodes}}"></rich-text>
    </block>
  </view>
</view>
```

js文件：

```
Page({
  data: {
    htmlSnip: `<div class="div_class">
      <h1>Title</h1>
      <p class="p">
      Life is&nbsp;<i>like</i>&nbsp;a box of
      <b>&nbsp;chocolates我可以复制</b>.
      </p>
      </div>`,
    nodeSnip: `Page({
      data: {
        nodes: [{
          name: 'div',
          attrs: {
            class: 'div_class',
            style: 'line-height: 30px; color: orange;'
          },
          children: [{
            type: 'text',
            text: 'You never know what you're gonna get.'
          }]
        }]
      }
    })`,
    nodes: [{
      name: "div",
      attrs: {
        class: "div_class",
        style: "line-height: 60px; color:#FFA500;"
      },
      children: [
        {
          type: "text",
          text: "You never know what you're gonna get."
        }
      ]
    }],
    renderedByHtml: false,
    renderedByNode: false
  },
  renderHtml() {
    this.setData({
      renderedByHtml: true
    });
  },
  renderNode() {
    this.setData({
      renderedByNode: true
    });
  }
});
```


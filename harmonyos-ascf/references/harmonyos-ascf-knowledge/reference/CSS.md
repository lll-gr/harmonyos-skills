# CSS<a name="ZH-CN_TOPIC_0000002547442903"></a>

-   [rpx](#rpx)
-   [样式导入](#样式导入)
-   [内联样式](#内联样式)
-   [选择器](#选择器)
-   [全局样式与局部样式](#全局样式与局部样式)

ASCF框架样式和网页CSS样式大体相同，用于描述hxml的组件样式，决定hxml的组件显示效果。

为了更适合开发元服务，ASCF对CSS进行了扩充，扩充的特性有样式导入、全局样式与局部样式等。

## rpx<a name="rpx"></a>

ASCF框架样式支持rpx \(responsive pixel\)单位，rpx单位根据屏幕宽度进行自适应，规定屏幕宽度为750rpx。

## 样式导入<a name="样式导入"></a>

使用@import语句可以导入外联样式表。@import后需要加上外联样式表路径，用“;”表示结束。

**示例代码：**

```
/** /page/common/index.css **/
.import-color {
    color: red;
}
```

```
/** /page/index/index.css **/
@import "/page/common/index.css";
.classColor {
    color: blue;
}
```

## 内联样式<a name="内联样式"></a>

支持使用style、class属性来控制组件的样式。

**示例代码：**

-   style：用于接收动态样式，样式在运行时会进行解析。

    ```
    <view style="color:{{styleColor}};" />
    ```

-   class：用于指定样式规则。属性值是样式规则中类选择器名（样式类名）的集合，样式类名不需要带上“.”，样式类名之间用空格分隔。

    ```
    <view class="classColor" />
    ```

## 选择器<a name="选择器"></a>

目前支持的选择器有：

<a name="table1998988189141612"></a>
<table><thead align="left"><tr id="row88058042141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">选择器</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">样例</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row1047502381141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">类选择器</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">.classColor</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">选择拥有class="classColor"的组件</td>
</tr>
<tr id="row1217436519141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">ID选择器</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">#idColor</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">选择拥有id="idColor"的组件</td>
</tr>
<tr id="row1645032994141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">标签选择器</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">view</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">选择所有view组件</td>
</tr>
<tr id="row1771542040141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">after伪元素选择器</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">view::after</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">在view组件后插入内容</td>
</tr>
<tr id="row1237951150141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">before伪元素选择器</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">view::before</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">在view组件前插入内容</td>
</tr>
</tbody>
</table>

## 全局样式与局部样式<a name="全局样式与局部样式"></a>

-   定义在app.css中的样式为全局样式，所有页面和自定义组件内均可使用。

-   页面文件夹内的.css文件中定义的样式为局部样式，只作用于对应的页面，会覆盖app.css中相同的选择器样式。


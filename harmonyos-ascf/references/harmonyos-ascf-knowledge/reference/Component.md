# Component<a name="ZH-CN_TOPIC_0000002515883018"></a>

-   [Component](#component-1)
-   [组件实例属性](#组件实例属性)
-   [组件实例方法](#组件实例方法)
-   [properties](#properties)
-   [使用Component构造页面](#使用component构造页面)

开发者可以调用Component指定自定义组件的属性、数据、方法、生命周期函数等。

## Component<a name="component-1"></a>

Component\(Object object\)

**起始版本：**  1.0.0

**参数：**

参数为Object对象，包括以下字段。

<a name="table981961143141612"></a>
<table><thead align="left"><tr id="row1006352192141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1">定义段</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2">类型</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3">必填</th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4">描述</th>
</tr>
</thead>
<tbody><tr id="row887682000141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">properties</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object map</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件对外属性的定义。详细内容参见“<a href="#properties">properties说明</a>”。</td>
</tr>
<tr id="row497264789141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">data</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件的内部数据，和 properties 一同用于组件的模板渲染。</td>
</tr>
<tr id="row2076039364141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">observers</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件数据字段监听器，用于监听 properties 和 data 的变化。</td>
</tr>
<tr id="row137546154141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">methods</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件的自定义方法，可用于事件响应。</td>
</tr>
<tr id="row1828884768141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">behaviors</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string array</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件间代码复用机制。</td>
</tr>
<tr id="row2002193183141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">created</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件生命周期函数（在组件实例被创建时执行）。</td>
</tr>
<tr id="row1924139453141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">attached</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件生命周期函数（在组件实例进入页面节点树时执行）。</td>
</tr>
<tr id="row377290825141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">ready</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件生命周期函数（在组件布局完成后执行）。</td>
</tr>
<tr id="row2050234315141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">moved</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件生命周期函数（在组件实例被移动到节点树另一个位置时执行）。</td>
</tr>
<tr id="row1903501581141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">detached</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件生命周期函数（在组件实例从页面中移除时执行）。</td>
</tr>
<tr id="row828662097141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">relations</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件间关系定义。</td>
</tr>
<tr id="row1088788827141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">externalClasses</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">string array</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件接受的外部样式类。</td>
</tr>
<tr id="row290598391141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">options</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">一些选项（如<a href="组件样式及隔离策略.md#组件样式隔离">组件样式隔离</a>）。</td>
</tr>
<tr id="row209509916141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">lifetimes</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件生命周期声明对象。</td>
</tr>
<tr id="row1989225174141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">pageLifetimes</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">组件所在页面的生命周期声明对象。</td>
</tr>
<tr id="row1869487742141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">definitionFilter</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">定义段过滤器，用于自定义组件扩展。</td>
</tr>
</tbody>
</table>

## 组件实例属性<a name="组件实例属性"></a>

在组件自定义方法、生命周期函数、属性 observer 方法中都可以通过 this 访问当前组件实例。

<a name="table441590027141612"></a>
<table><thead align="left"><tr id="row1852558801141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">属性</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">类型</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row753446157141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">is</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">组件的文件路径。</td>
</tr>
<tr id="row1994150659141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">id</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">节点 id。</td>
</tr>
<tr id="row840004740141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">dataset</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">节点 dataset。</td>
</tr>
<tr id="row1714979418141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">data</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">组件数据，包括内部数据和属性值。</td>
</tr>
<tr id="row1610413127141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">properties</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">组件数据，包括内部数据和属性值（this.data === this.properties）</td>
</tr>
</tbody>
</table>

## 组件实例方法<a name="组件实例方法"></a>

<a name="table1959238973141612"></a>
<table><thead align="left"><tr id="row1449037055141612"><th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.1">方法</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.2">参数</th>
<th class="cellrowborder" valign="top" width="33.33333333333333%" id="mcps1.1.4.1.3">描述</th>
</tr>
</thead>
<tbody><tr id="row2133671576141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">setData</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">设置 data 并触发渲染层更新。</td>
</tr>
<tr id="row1013293233141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">hasBehavior</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">检查组件是否具有 behavior （检查时会递归检查被直接或间接引入的所有 behavior）。</td>
</tr>
<tr id="row1642164117141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">triggerEvent</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string, object</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">触发事件。</td>
</tr>
<tr id="row33849216141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">createSelectorQuery</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">-</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">创建一个SelectorQuery对象，选择器选取范围为这个组件实例内。</td>
</tr>
<tr id="row455215023141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">createIntersectionObserver</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">-</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">创建一个IntersectionObserver对象，选择器选取范围为这个组件实例内。</td>
</tr>
<tr id="row1608790758141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">selectComponent</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">选择组件实例节点，返回匹配到的第一个组件实例对象（返回结果受 has://component-export 影响）。</td>
</tr>
<tr id="row89972355141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">selectAllComponents</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">选择组件实例节点，返回匹配到的全部组件实例对象组成的数组。</td>
</tr>
<tr id="row58866145141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">selectOwnerComponent</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">-</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">选取当前组件节点所在的组件实例（即组件的引用者），返回它的组件实例对象（会被 has://component-export 影响）。</td>
</tr>
<tr id="row91000810141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">getRelationNodes</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">string</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">获取这个关系所对应的所有关联节点。</td>
</tr>
<tr id="row1307373409141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">groupSetData</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">立刻执行 callback。</td>
</tr>
<tr id="row1240760088141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">getTabBar</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">-</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">返回当前页面的 custom-tab-bar 的组件实例。</td>
</tr>
<tr id="row1533880276141612"><td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.1 ">getPageId</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.2 ">-</td>
<td class="cellrowborder" valign="top" width="33.33333333333333%" headers="mcps1.1.4.1.3 ">返回页面标识符（一个字符串），可以用于判断几个自定义组件实例是不是在同一个页面内。</td>
</tr>
</tbody>
</table>

示例代码如下：

```
Component({
  behaviors: [],
  properties: {
    propName: {
      // 属性名
      type: String,
      value: ''
    },
    propName2: String // 简化的定义方式
  },
  data: {}, // 组件内数据，可用于模板渲染
  lifetimes: {
    // 生命周期函数
    attached: function() { },
    detached: function() { },
    ready: function() { }
  },
  pageLifetimes: {
    // 所在页面的生命周期函数
    show: function() { },
    hide: function() { }
  },
  methods: {
    handleTap: function() {
      this.setData({
        // 更新属性和数据的方法与更新页面数据的方法一致
      });
    }
  }
});
```

## properties<a name="properties"></a>

>![](public_sys-resources/icon-note.gif) **说明：** 
>-   在 'properties' 定义段中，属性名采用驼峰写法（'propertyName'）；在 hxml 文件中，标签属性名应使用连字符写法（如component-tag-name property-name="attr value"），应用于数据绑定时采用驼峰写法（attr=""）。
>-   直接修改this.data的值无法触发页面更新，应使用setData修改。
>-   Component定义段properties和data里的字段名不能相同，否则在修改properties时，将会导致data的同名字段被覆盖。

<a name="table496922750141612"></a>
<table><thead align="left"><tr id="row1944260833141612"><th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.1"><strong id="b1895136213141612"><a name="b1895136213141612"></a><a name="b1895136213141612"></a>定义段</strong></th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.2"><strong id="b458925834141612"><a name="b458925834141612"></a><a name="b458925834141612"></a>类型</strong></th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.3"><strong id="b1346684373141612"><a name="b1346684373141612"></a><a name="b1346684373141612"></a>必填</strong></th>
<th class="cellrowborder" valign="top" width="25%" id="mcps1.1.5.1.4"><strong id="b1973823115141612"><a name="b1973823115141612"></a><a name="b1973823115141612"></a>描述</strong></th>
</tr>
</thead>
<tbody><tr id="row1280890779141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">type</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">是</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">属性的类型。可以为String、Number、Boolean、Object、Array，不设置代表类型不限。</td>
</tr>
<tr id="row634505658141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">optionalTypes</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">array</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">属性的类型（可以指定多个）。</td>
</tr>
<tr id="row763480433141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">value</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">-</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">属性的初始值。</td>
</tr>
<tr id="row872310668141612"><td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.1 ">observer</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.2 ">function</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.3 ">否</td>
<td class="cellrowborder" valign="top" width="25%" headers="mcps1.1.5.1.4 ">属性值变化时的回调函数。可以监听属性值的改变，第一个参数是新的值，第二个参数是旧的值。</td>
</tr>
</tbody>
</table>

**示例：**

```
Component({
  properties: {
    min: {
      type: Number,
      value: 0,
      observer: function(newValue, oldValue) {
        // 属性值变化时执行
      }
    },
  },
});
```

## 使用Component构造页面<a name="使用component构造页面"></a>

ASCF框架的页面也可以视为自定义组件。因而，页面也可以使用 Component 构造器构造，拥有与普通组件一样的定义段与实例方法。

此时，组件的属性可以用于接收页面的参数，如访问页面 /pages/detail/detail?paramA=abc&paramB=999 ，如果声明有属性 paramA 或 paramB ，则它们会被赋值为 abc 或 999 。

页面的生命周期方法（即 on 开头的方法），应写在 methods 定义段中。

示例代码如下：

```
Component({
  properties: {
    paramA: String,
    paramB: Number,
  },
  methods: {
    onLoad: function() {
      this.data.paramA; // 页面参数 paramA 的值
      this.data.paramB; // 页面参数 paramB 的值
    }
  }
});
```


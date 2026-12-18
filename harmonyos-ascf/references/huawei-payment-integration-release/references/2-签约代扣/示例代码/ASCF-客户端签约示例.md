# ASCF 客户端签约示例

```js
has.requestContract({
  contractStr: '...服务端返回的 contractStr...',
  success: (res) => {
    console.log(`requestContract success, res = ${JSON.stringify(res)}`);
  },
  fail: (err) => {
    console.log(`requestContract fail, err = ${JSON.stringify(err)}`);
  },
  complete: (res) => {
    console.log(`requestContract complete, res = ${JSON.stringify(res)}`);
  }
});
```

## 页面按钮（hxml）

与支付相同：ASCF **hxml** 中拉起签约的按钮须使用 **`bindtap`**（如 `bindtap="onSignContract"`），**不要**使用 `onclick`。详见 [ASCF-客户端支付示例](../../1-基础支付/示例代码/ASCF-客户端支付示例.md) 中「页面按钮（hxml）」说明。

若需先经用户服务端 URL 获取预签约结果 / `contractStr`，端侧 HTTP 请求同样应使用 **`has.request`**（勿用 `has.fetch` / `rcp`），拿到 `contractStr` 后再调用上文 `has.requestContract(...)`。详见支付示例中「通过用户服务端 URL 获取预下单 / `orderStr`」一节，链路一致。

## 提示

- ASCF 元服务侧须使用 `has.requestContract(...)`，勿与其他端侧 Payment Kit 调用方式混写。

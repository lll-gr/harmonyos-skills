# Push Kit 服务端 JWT 与服务通知发送

适用于 Taro → ASCF 元服务的**服务端**服务通知链路。本文不包含真实密钥、JWT、openID、项目 ID 或 appId。端侧不得生成 JWT 或持有服务账号私钥。

官方依据：[基于服务账号生成鉴权令牌](https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/push-jwt-token)、[推送基于账号的订阅消息](https://developer.huawei.com/consumer/cn/doc/atomic-guides/push-as-send-sub-noti)。接口、依赖版本与模板字段以当前官方文档和 HarmonyOS开发者中心 控制台为准。

## 两种联调方式

| 方式 | JWT 与 openID 的来源 | 发送位置 | 用途 |
| --- | --- | --- | --- |
| Java Demo 手动联调 | 本机用服务账号 JSON 临时生成 JWT；从端侧登录结果取得 openID | Postman 或命令行 | 验证平台、模板、账号授权与请求参数 |
| 自有服务端 | 服务端读取受保护的服务账号 JSON 并缓存短期 JWT；端侧将登录结果中的 openID 上报给业务接口 | 自有服务端调用华为 Push API | 正式业务发送、审计、重试与权限控制 |

两种方式调用的是同一个华为接口。差别不在请求体，而在密钥保管和调用发起方：Java Demo 只能用于本地调试；生产环境必须由服务端保存私钥并发起请求。

## 固定 JWT 规则

服务账号 JSON 中只在服务器读取以下字段：

- `key_id` → Header 的 `kid`
- `sub_account` → Payload 的 `iss`
- `private_key` → RSA-PSS 签名私钥
- `project_id` → 与发送 URL 中的 `<PROJECT_ID>` 一致

```json
{
  "header": { "kid": "<key_id>", "typ": "JWT", "alg": "PS256" },
  "payload": {
    "aud": "https://oauth-login.cloud.huawei.com/oauth2/v3/token",
    "iss": "<sub_account>",
    "iat": "<UTC_SECONDS>",
    "exp": "<UTC_SECONDS_PLUS_3600>"
  }
}
```

使用 Base64URL 编码和 RSA-PSS/SHA-256（`PS256`）签名；不要把 `RS256` 当作等价算法。服务器需校时。令牌可在未过期时复用，但应在过期前刷新；私钥和 JWT 不写入日志、前端产物、仓库或错误响应。

## 语言示例（服务端）

以下均假设凭据 JSON 已通过密钥管理服务或受限文件路径读入 `sa`，且 `sa.private_key` 是 PEM 字符串。使用前替换依赖版本并在你的服务框架中封装异常处理、令牌缓存和访问控制。

### Java（Nimbus JOSE + JWT）

```java
// com.nimbusds:nimbus-jose-jwt
long now = Instant.now().getEpochSecond();
JWSHeader header = new JWSHeader.Builder(JWSAlgorithm.PS256)
    .keyID(sa.keyId).type(JOSEObjectType.JWT).build();
JWTClaimsSet claims = new JWTClaimsSet.Builder()
    .audience("https://oauth-login.cloud.huawei.com/oauth2/v3/token")
    .issuer(sa.subAccount).issueTime(new Date(now * 1000))
    .expirationTime(new Date((now + 3600) * 1000)).build();
SignedJWT jwt = new SignedJWT(header, claims);
jwt.sign(new RSASSASigner(loadPkcs8RsaPrivateKey(sa.privateKeyPem)));
String authorization = "Bearer " + jwt.serialize();
```

### Node.js（jsonwebtoken）

```js
// npm i jsonwebtoken
import fs from 'node:fs'
import jwt from 'jsonwebtoken'

const sa = JSON.parse(fs.readFileSync(process.env.HUAWEI_SA_JSON_PATH, 'utf8'))
const now = Math.floor(Date.now() / 1000)
const token = jwt.sign(
  { aud: 'https://oauth-login.cloud.huawei.com/oauth2/v3/token',
    iss: sa.sub_account, iat: now, exp: now + 3600 },
  sa.private_key,
  { algorithm: 'PS256', header: { kid: sa.key_id, typ: 'JWT' } }
)
const authorization = `Bearer ${token}`
```

### Go（golang-jwt/jwt/v5）

```go
// go get github.com/golang-jwt/jwt/v5
now := time.Now().UTC()
claims := jwt.MapClaims{
  "aud": "https://oauth-login.cloud.huawei.com/oauth2/v3/token",
  "iss": sa.SubAccount, "iat": now.Unix(), "exp": now.Add(time.Hour).Unix(),
}
t := jwt.NewWithClaims(jwt.SigningMethodPS256, claims)
t.Header["kid"], t.Header["typ"] = sa.KeyID, "JWT"
privateKey, err := jwt.ParseRSAPrivateKeyFromPEM([]byte(sa.PrivateKey))
if err != nil { return err }
token, err := t.SignedString(privateKey)
authorization := "Bearer " + token
```

### Python（PyJWT）

```python
# pip install PyJWT[crypto]
import json, os, time, jwt
with open(os.environ["HUAWEI_SA_JSON_PATH"], encoding="utf-8") as f:
    sa = json.load(f)
now = int(time.time())
token = jwt.encode(
    {"aud": "https://oauth-login.cloud.huawei.com/oauth2/v3/token",
     "iss": sa["sub_account"], "iat": now, "exp": now + 3600},
    sa["private_key"], algorithm="PS256",
    headers={"kid": sa["key_id"], "typ": "JWT"},
)
authorization = f"Bearer {token}"
```

### PHP（firebase/php-jwt）

```php
// composer require firebase/php-jwt
use Firebase\JWT\JWT;
$sa = json_decode(file_get_contents(getenv('HUAWEI_SA_JSON_PATH')), true, 512, JSON_THROW_ON_ERROR);
$now = time();
$token = JWT::encode([
  'aud' => 'https://oauth-login.cloud.huawei.com/oauth2/v3/token',
  'iss' => $sa['sub_account'], 'iat' => $now, 'exp' => $now + 3600,
], $sa['private_key'], 'PS256', $sa['key_id'], ['typ' => 'JWT']);
$authorization = 'Bearer ' . $token;
```

## 自有服务端的请求边界

端侧只在登录成功后把 `openID` 连同你已有的用户会话/业务身份传给自有服务端。服务端必须先认证调用者、核验该 openID 的业务归属和订阅状态，再构造并向华为接口发送请求。

```http
POST https://push-api.cloud.huawei.com/v1/<PROJECT_ID>/service_notification/send
Content-Type: application/json
Authorization: Bearer <SERVICE_ACCOUNT_JWT>
```

```json
{
  "msgId": "<UNIQUE_MESSAGE_ID>",
  "appId": "<ATOMIC_SERVICE_APP_ID>",
  "toOpenId": "<SUBSCRIBED_OPEN_ID>",
  "templateId": "<APPROVED_TEMPLATE_ID>",
  "templateParams": { "thing_0": "G001" }
}
```

`toOpenId` 来自端侧登录结果，不能用 `code`、`unionID` 或 Push Token 替代。`templateParams` 必须完全符合已审核模板。响应 `code: "80000000"` 表示平台接收成功；记录 `requestId`，并在真机分别验收实际展示结果。

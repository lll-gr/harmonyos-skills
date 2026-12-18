# 位置 API 选择、功耗与常见问题

## 常用接口

| 接口 | 用途 | 适合场景 |
|---|---|---|
| `geoLocationManager.getLastLocation()` | 获取最近一次缓存位置 | 对位置新鲜度不敏感，希望降低功耗。 |
| `geoLocationManager.getCurrentLocation(requestInfo)` | 获取当前位置，Promise 或 callback 返回 | 打卡、当前位置展示、附近服务推荐。 |
| `geoLocationManager.on('locationChange', requestInfo, callback)` | 订阅持续定位 | 导航、运动轨迹、出行类场景。 |
| `geoLocationManager.off('locationChange', callback)` | 停止持续定位 | 持续定位结束时必须调用，避免耗电。 |

## 单次定位优先级

`CurrentLocationRequest` 常见字段：

```typescript
const requestInfo: geoLocationManager.CurrentLocationRequest = {
  priority: geoLocationManager.LocationRequestPriority.FIRST_FIX,
  timeoutMs: 10000
};
```

### FIRST_FIX

- 同时利用 GNSS、基站、WLAN、蓝牙等能力。
- 返回结果通常更可靠。
- 功耗更高。
- 适合首次定位、打卡、当前位置展示等场景。

### LOW_POWER

- 更偏向网络定位能力。
- 精度波动更大。
- 功耗更低。
- 适合对精度要求不高的场景。

## timeoutMs 建议

文档材料建议单次定位设置约 10 秒定位时延。示例：

```typescript
timeoutMs: 10000
```

如果写成 `1000`，可能因为设备环境、室内信号、系统功耗策略等原因更容易超时。若用户 demo 已使用 `1000`，可以保留，但建议说明生产场景可调整为 `10000`。

## getLastLocation 与 getCurrentLocation

如果希望降低功耗，可以先尝试缓存位置：

```typescript
try {
  const location = geoLocationManager.getLastLocation();
  console.info('lastLocation=' + JSON.stringify(location));
} catch (error) {
  console.error('getLastLocation failed.');
}
```

如果缓存位置不存在或时间戳不满足业务新鲜度要求，再调用 `getCurrentLocation()`。

## 持续定位模板

仅当用户明确需要导航、轨迹、连续位置变化时使用：

```typescript
const requestInfo: geoLocationManager.LocationRequest = {
  priority: geoLocationManager.LocationRequestPriority.FIRST_FIX,
  timeInterval: 1
};

const locationChange = (location: geoLocationManager.Location): void => {
  console.info('locationChange: ' + JSON.stringify(location));
};

geoLocationManager.on('locationChange', requestInfo, locationChange);
```

结束时必须调用：

```typescript
geoLocationManager.off('locationChange', locationChange);
```

## 当前城市：逆地理编码

如果用户需要“当前城市”而不是经纬度，并且项目已接入 MapKit，可在获取 `currentLocation` 后调用逆地理编码。参考逻辑：

```typescript
import { site } from '@kit.MapKit';

const reverseGeoCodeReq: site.ReverseGeocodeParams = {
  location: currentLocation,
  language: 'zh_CN'
};

const reverseGeocodeResult = await site.reverseGeocode(reverseGeoCodeReq);
const cityName = reverseGeocodeResult.addressComponent.city?.cityName;
```

不要为了普通经纬度定位默认引入 MapKit。

## 常见排查清单

1. 设备系统位置开关是否开启。
2. 应用是否弹出了权限申请框。
3. 用户是否拒绝授权。
4. `module.json5` 是否声明对应权限。
5. `reason` 和 `usedScene` 是否有效。
6. `usedScene.abilities` 是否匹配真实 Ability。
7. 模拟器是否配置定位，真机是否可获得位置。
8. 是否在权限通过前调用了定位 API。
9. `timeoutMs` 是否过短。
10. 是否把持续定位忘记关闭导致高功耗。

## 官方资料提示

位置权限、API 名称、审核要求和后台定位规则可能随 SDK 版本变化。回答用户时可补充：具体权限说明、后台定位和长时任务规则以 HarmonyOS 官方最新文档为准。

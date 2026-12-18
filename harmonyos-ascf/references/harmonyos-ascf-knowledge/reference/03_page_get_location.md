# 页面侧获取当前位置代码参考

## import 模板

如果项目使用 `@kit.*` 风格：

```typescript
import { common, Permissions } from '@kit.AbilityKit';
import { BusinessError } from '@kit.BasicServicesKit';
import { geoLocationManager } from '@kit.LocationKit';
import { PermissionUtil } from '../utils/PermissionUtil';
```

`PermissionUtil` 的相对路径要根据文件实际位置调整。例如页面在 `pages/Index.ets`，工具类在 `utils/PermissionUtil.ets`，常见写法是：

```typescript
import { PermissionUtil } from '../utils/PermissionUtil';
```

如果项目使用旧风格，可参考：

```typescript
import geoLocationManager from '@ohos.geoLocationManager';
import { common } from '@kit.AbilityKit';
import { BusinessError } from '@kit.BasicServicesKit';
```

不要在同一个文件中随意混用两套定位 import。

## 获取当前位置方法

适用于页面组件中新增方法：

```typescript
async getMyLocation(): Promise<void> {
  const context = this.getUIContext().getHostContext() as common.UIAbilityContext;
  const permissions: Array<Permissions> = [
    'ohos.permission.LOCATION',
    'ohos.permission.APPROXIMATELY_LOCATION'
  ];

  const userGrant: boolean = await PermissionUtil.checkPermissions(context, permissions);
  if (!userGrant) {
    console.error('get userGrant failed. location permission denied.');
    return;
  }

  const requestInfo: geoLocationManager.CurrentLocationRequest = {
    priority: geoLocationManager.LocationRequestPriority.FIRST_FIX,
    timeoutMs: 10000
  };

  try {
    const currentLocation = await geoLocationManager.getCurrentLocation(requestInfo);
    console.info(
      `currentLocation success. latitude: ${currentLocation.latitude}, longitude: ${currentLocation.longitude}`
    );
  } catch (error) {
    const err = error as BusinessError;
    console.error(`getCurrentLocation failed. code=${err.code}, message=${err.message}`);
  }
}
```

## 首页入口触发

如果用户要求页面打开时触发定位，可加入：

```typescript
async aboutToAppear(): Promise<void> {
  await this.getMyLocation();
}
```

如果已有 `aboutToAppear()`：

```typescript
async aboutToAppear(): Promise<void> {
  // 保留原有初始化逻辑
  await this.loadData();

  // 新增定位逻辑
  await this.getMyLocation();
}
```

## 只需要模糊定位时

如果用户只需要城市级位置、天气城市或附近大致区域，可只申请：

```typescript
const permissions: Array<Permissions> = [
  'ohos.permission.APPROXIMATELY_LOCATION'
];
```

同时 `module.json5` 中也只声明 `APPROXIMATELY_LOCATION`。

## 获取位置后更新 UI

可以声明状态变量：

```typescript
@Local latitudeText: string = '';
@Local longitudeText: string = '';
```

定位成功后赋值：

```typescript
this.latitudeText = `${currentLocation.latitude}`;
this.longitudeText = `${currentLocation.longitude}`;
```

页面中显示：

```typescript
Text(`纬度：${this.latitudeText}`)
Text(`经度：${this.longitudeText}`)
```

## 验证日志

成功后应看到类似日志：

```text
currentLocation success. latitude: xx.xxxxxx, longitude: xx.xxxxxx
```

如果没有弹窗或定位失败，检查：

1. `module.json5` 是否声明权限。
2. 系统位置开关是否打开。
3. 真机或模拟器是否支持定位。
4. `usedScene.abilities` 是否写对。
5. 用户是否拒绝了权限。

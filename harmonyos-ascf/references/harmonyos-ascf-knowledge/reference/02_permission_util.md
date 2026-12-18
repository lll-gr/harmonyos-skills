# PermissionUtil.ets 权限工具类参考

## 推荐路径

根据项目结构选择其一：

```text
entry/src/main/ets/utils/PermissionUtil.ets
entry/src/main/ets/common/PermissionUtil.ets
entry/src/main/ets/util/PermissionUtil.ets
```

优先遵循项目已有目录命名。

## @kit 风格模板

适用于使用 `@kit.AbilityKit`、`@kit.BasicServicesKit` 的 ArkTS 项目。

```typescript
import { abilityAccessCtrl, bundleManager, common, PermissionRequestResult, Permissions } from '@kit.AbilityKit';
import { BusinessError } from '@kit.BasicServicesKit';

export class PermissionUtil {
  /**
   * 检查并申请权限。
   * 所有权限均已授予时返回 true；否则发起用户授权申请。
   */
  static async checkPermissions(context: common.UIAbilityContext, permissions: Array<Permissions>): Promise<boolean> {
    let allGranted: boolean = true;

    for (let permission of permissions) {
      const grantStatus: abilityAccessCtrl.GrantStatus = await PermissionUtil.checkAccessToken(permission);
      if (grantStatus !== abilityAccessCtrl.GrantStatus.PERMISSION_GRANTED) {
        allGranted = false;
        break;
      }
    }

    if (allGranted) {
      return true;
    }

    const atManager = abilityAccessCtrl.createAtManager();
    try {
      const result: PermissionRequestResult = await atManager.requestPermissionsFromUser(context, permissions);
      if (result.authResults.every((v: number) => v === 0)) {
        return true;
      }

      // 用户拒绝后，引导到设置页二次授权。若业务不希望强引导，可删除这一段。
      const settingResult = await atManager.requestPermissionOnSetting(context, permissions);
      return settingResult.every((v: abilityAccessCtrl.GrantStatus) =>
        v === abilityAccessCtrl.GrantStatus.PERMISSION_GRANTED
      );
    } catch (error) {
      const err = error as BusinessError;
      console.error(`request location permissions failed. code=${err.code}, message=${err.message}`);
      return false;
    }
  }

  /**
   * 检查单个权限授权状态。
   */
  static async checkAccessToken(permission: Permissions): Promise<abilityAccessCtrl.GrantStatus> {
    const atManager: abilityAccessCtrl.AtManager = abilityAccessCtrl.createAtManager();
    let grantStatus: abilityAccessCtrl.GrantStatus = abilityAccessCtrl.GrantStatus.PERMISSION_DENIED;

    let tokenId: number = 0;
    try {
      const bundleInfo: bundleManager.BundleInfo =
        await bundleManager.getBundleInfoForSelf(bundleManager.BundleFlag.GET_BUNDLE_INFO_WITH_APPLICATION);
      tokenId = bundleInfo.appInfo.accessTokenId;
    } catch (error) {
      const err = error as BusinessError;
      console.error(`Failed to get bundle info for self. code=${err.code}, message=${err.message}`);
      return grantStatus;
    }

    try {
      grantStatus = await atManager.checkAccessToken(tokenId, permission);
    } catch (error) {
      const err = error as BusinessError;
      console.error(`Failed to check access token. code=${err.code}, message=${err.message}`);
    }

    return grantStatus;
  }
}
```

## 使用注意

- `requestPermissionsFromUser()` 需要传入 `UIAbilityContext`。
- 页面中可通过 `this.getUIContext().getHostContext() as common.UIAbilityContext` 获取。
- 权限数组的类型建议使用 `Array<Permissions>`。
- 如果用户拒绝授权，定位函数应停止执行，不要继续调用 `getCurrentLocation()`。

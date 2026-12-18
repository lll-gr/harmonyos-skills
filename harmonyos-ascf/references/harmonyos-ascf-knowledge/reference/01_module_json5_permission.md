# 位置权限与 module.json5 配置参考

## 权限类型

HarmonyOS 位置服务涉及的常见权限：

| 权限 | 用途 | 说明 |
|---|---|---|
| `ohos.permission.APPROXIMATELY_LOCATION` | 模糊位置 | 精确度约 5 公里，适合城市、区域、附近服务推荐等低精度场景。 |
| `ohos.permission.LOCATION` | 精准位置 | 米级精度。若需要精准定位，应同时申请 `APPROXIMATELY_LOCATION` 和 `LOCATION`。 |
| `ohos.permission.LOCATION_IN_BACKGROUND` | 后台位置 | 应用切后台后仍需定位时使用。不要默认申请，需要用户在设置界面手动授予或结合 LOCATION 类型长时任务。 |

## 申请方式选择

- 只需要城市级或粗略位置：申请 `ohos.permission.APPROXIMATELY_LOCATION`。
- 需要当前经纬度、打卡、导航、附近精确服务：同时申请 `ohos.permission.APPROXIMATELY_LOCATION` 和 `ohos.permission.LOCATION`。
- 需要后台持续定位：另行处理后台定位权限或长时任务，不要默认添加。

## module.json5 精准定位模板

将下面配置加入目标模块的 `module.requestPermissions` 中。注意替换：

- `EntryAbility`：替换为项目实际 Ability 名称。
- `reason`：替换为真实业务理由，不要保留占位文本。

```json
{
  "module": {
    "requestPermissions": [
      {
        "name": "ohos.permission.APPROXIMATELY_LOCATION",
        "reason": "$string:location_permission_reason",
        "usedScene": {
          "abilities": [
            "EntryAbility"
          ],
          "when": "inuse"
        }
      },
      {
        "name": "ohos.permission.LOCATION",
        "reason": "$string:location_permission_reason",
        "usedScene": {
          "abilities": [
            "EntryAbility"
          ],
          "when": "inuse"
        }
      }
    ]
  }
}
```

如果项目不方便新增字符串资源，也可以临时写中文字符串，但更推荐使用资源引用：

```json
"reason": "用于获取当前位置，以便展示附近服务或完成定位功能"
```

## 字符串资源示例

可在 `entry/src/main/resources/base/element/string.json` 中加入：

```json
{
  "string": [
    {
      "name": "location_permission_reason",
      "value": "用于获取当前位置，以便展示附近服务或完成定位功能"
    }
  ]
}
```

## 常见错误

### 1. 只申请 `LOCATION`，没有申请 `APPROXIMATELY_LOCATION`

文档材料显示，如需精准位置，应同时申请模糊位置和精准位置。

### 2. `usedScene.abilities` 写错

示例中可能出现 `FormAbility`，但普通应用首页通常是 `EntryAbility`。要以项目 `module.json5` 中实际 ability 名称为准。

### 3. `reason` 仍是占位文本

例如：

```json
"reason": "需要替换权限使用理由"
```

这种写法不应保留。应该改成明确业务说明。

### 4. 默认申请后台定位

后台定位更敏感，不应为了“获取当前位置”默认添加。

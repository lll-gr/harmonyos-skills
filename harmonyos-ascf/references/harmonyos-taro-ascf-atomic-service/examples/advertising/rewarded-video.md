# 激励广告完整示例

测试广告位：`testx9dtjwj8hp`。本示例在进入页面时加载并展示一轮激励视频；正式业务需使用申请的广告位并结合用户主动观看的入口。

## 前置与运行说明

先完成 [广告接入工作流](../../references/huawei-taro-advertising.md) 中的隐私权限、设备环境与广告类型核对。示例依赖目标工程已有的 React、Taro 及 ASCF 平台能力，业务代码只合并到 Taro 源工程。

从 Taro 工程根按项目约定的包管理器执行：

| 步骤 | npm | pnpm |
| --- | --- | --- |
| 生成 ASCF 源码 | `npm run build:ascf` | `pnpm run build:ascf` |
| 编译 ASCF | `npm run dev:ascf` | `pnpm run dev:ascf` |
| 构建安装真机 | `npm run run:ascf` | `pnpm run run:ascf` |

运行到真机前完成 appId、签名与设备连接核验，不能手改生成的 ASCF 业务产物。代码根据用户提供的示例收录，本次目录整理未重新进行真机测试。

## 1. Hook：src/hooks/useRewardedVideoAd.ts

~~~ts
import Taro, { useLoad, useUnload } from '@tarojs/taro'
import { useRef } from 'react'

type AdCallback = (res?: unknown) => void

type RewardedVideoAd = {
  load: () => Promise<unknown>
  show: () => Promise<unknown>
  destroy: () => void
  onLoad: (callback: AdCallback) => void
  offLoad: (callback?: AdCallback) => void
  onError: (callback: AdCallback) => void
  offError: (callback?: AdCallback) => void
  onClose: (callback: AdCallback) => void
  offClose: (callback?: AdCallback) => void
}

type AscfTaro = typeof Taro & {
  createRewardedVideoAd?: (options: {
    adUnitId: string
  }) => RewardedVideoAd
}

export function useRewardedVideoAd(adUnitId = 'testx9dtjwj8hp') {
  const cleanupRef = useRef<(() => void) | null>(null)

  useLoad(() => {
    if (process.env.TARO_ENV !== 'ascf' || cleanupRef.current) return

    const ascfTaro = Taro as AscfTaro
    if (typeof ascfTaro.createRewardedVideoAd !== 'function') {
      console.warn('当前运行时未提供 createRewardedVideoAd')
      return
    }

    let ad: RewardedVideoAd | undefined
    let disposed = false
    let showStarted = false

    const cleanup = () => {
      if (disposed) return
      disposed = true
      cleanupRef.current = null

      if (!ad) return
      const instance = ad

      // 某项清理失败时，仍继续执行其他清理操作。
      const actions = [
        () => instance.offLoad(onLoad),
        () => instance.offError(onError),
        () => instance.offClose(onClose),
        () => instance.destroy()
      ]
      actions.forEach(action => {
        try {
          action()
        } catch (err) {
          console.error('RewardedVideoAd cleanup fail', err)
        }
      })
      ad = undefined
    }

    const onError: AdCallback = err => {
      if (disposed) return
      console.error('RewardedVideoAd onError', err)
      cleanup()
    }

    const onClose: AdCallback = res => {
      if (disposed) return
      console.info('RewardedVideoAd onClose', res)
      cleanup()
    }

    const onLoad: AdCallback = () => {
      if (disposed || showStarted || !ad) return
      showStarted = true
      const instance = ad

      void (async () => {
        try {
          instance.offLoad(onLoad)
          await instance.show()
          if (!disposed) console.info('RewardedVideoAd show success')
        } catch (err) {
          if (!disposed) {
            console.error('RewardedVideoAd show fail', err)
            cleanup()
          }
        }
      })()
    }

    cleanupRef.current = cleanup

    try {
      ad = ascfTaro.createRewardedVideoAd({ adUnitId })
      ad.onClose(onClose)
      ad.onError(onError)
      ad.onLoad(onLoad)

      const instance = ad
      void (async () => {
        try {
          await instance.load()
        } catch (err) {
          if (!disposed) {
            console.error('RewardedVideoAd load fail', err)
            cleanup()
          }
        }
      })()
    } catch (err) {
      console.error('RewardedVideoAd create or load fail', err)
      cleanup()
    }
  })

  useUnload(() => {
    cleanupRef.current?.()
  })
}
~~~

## 2. 页面：src/pages/index/index.tsx

在页面组件顶层调用 Hook，按工程现有路由注册或合并到已有页面；导入路径与实际存放位置保持一致。

~~~tsx
import { View } from '@tarojs/components'
import { useRewardedVideoAd } from '../../hooks/useRewardedVideoAd'

export default function Index() {
  useRewardedVideoAd('testx9dtjwj8hp')

  return <View>首页</View>
}
~~~

## 验证要点

广告可加载、展示与关闭；错误、关闭和页面卸载时清理监听并销毁实例。实例不能跨页面复用，showStarted 防止重复展示，disposed 防止卸载后继续操作。再次进入页面创建新实例。

show 成功或 onClose 回调不代表满足奖励发放条件，本示例不实现奖励结算。

参考：[激励视频广告 API](https://developer.huawei.com/consumer/cn/doc/atomic-ascf/apis-rewarded-ad)。

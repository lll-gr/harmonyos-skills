# 插屏广告完整示例

测试广告位统一使用 `v1rknehtfa`。本示例在进入页面时加载并展示一轮插屏；正式业务使用申请的广告位，结合开启、暂停或页面切换等业务间隙安排展示。

## 前置与运行说明

先完成 [广告接入工作流](../../references/huawei-taro-advertising.md) 中的隐私权限、设备环境与广告类型核对。示例依赖目标工程已有的 React、Taro 及 ASCF 平台能力，业务代码只合并到 Taro 源工程。

从 Taro 工程根按项目约定的包管理器执行：

| 步骤 | npm | pnpm |
| --- | --- | --- |
| 生成 ASCF 源码 | `npm run build:ascf` | `pnpm run build:ascf` |
| 编译 ASCF | `npm run dev:ascf` | `pnpm run dev:ascf` |
| 构建安装真机 | `npm run run:ascf` | `pnpm run run:ascf` |

运行到真机前完成 appId、签名与设备连接核验，不能手改生成的 ASCF 业务产物。代码根据用户提供的示例收录，本次目录整理未重新进行真机测试。

## 页面：src/pages/interstitial-ad/index.tsx

将以下代码合并到 Taro 源工程，并按现有路由配置注册页面。每个页面独立创建实例，保留示例中先 show 再 offLoad 的顺序。

~~~tsx
// ASCF 插屏广告独立页面示例。
// v1rknehtfa 已在当前工程实测成功；正式发布时替换为正式广告位 ID。
// 每个页面独立创建实例；关闭、失败和页面卸载时释放实例。
import { View } from '@tarojs/components'
import Taro, { useLoad, useUnload } from '@tarojs/taro'
import { useRef } from 'react'

type InterstitialAd = {
  load: () => Promise<unknown>
  show: () => Promise<unknown>
  onLoad: (callback: () => void) => void
  offLoad: (callback?: () => void) => void
  onError: (callback: (err: unknown) => void) => void
  offError: (callback?: (err: unknown) => void) => void
  onClose: (callback: () => void) => void
  offClose: (callback?: () => void) => void
  destroy: () => void
}
type AscfTaro = typeof Taro & {
  createInterstitialAd?: (options: { adUnitId: string }) => InterstitialAd
}

export default function InterstitialAdExample() {
  const adCleanupRef = useRef<(() => void) | null>(null)
  const startInterstitialAd = () => {
    if (process.env.TARO_ENV !== 'ascf' || adCleanupRef.current) return
    const ascfTaro = Taro as AscfTaro
    if (typeof ascfTaro.createInterstitialAd !== 'function') {
      console.warn('[interstitial-ad] 当前运行时未提供 createInterstitialAd')
      return
    }

    let interstitialAd: InterstitialAd
    try {
      interstitialAd = ascfTaro.createInterstitialAd({
        adUnitId: 'v1rknehtfa' // 当前本地调试广告位
      })
      console.info('InterstitialAd create success, adUnitId=v1rknehtfa')
    } catch (err) {
      console.error('InterstitialAd create fail', err)
      return
    }

    let disposed = false
    let showStarted = false
    const cleanup = () => {
      if (disposed) return
      disposed = true
      adCleanupRef.current = null
      console.info('InterstitialAd cleanup begin')
      // 单项清理失败时，仍继续执行后续清理。
      const actions = [
        () => interstitialAd.offLoad(onLoad),
        () => interstitialAd.offError(onError),
        () => interstitialAd.offClose(onClose),
        () => {
          interstitialAd.destroy()
          console.info('InterstitialAd destroy success')
        }
      ]
      actions.forEach(action => {
        try {
          action()
        } catch (err) {
          console.error('InterstitialAd cleanup fail', err)
        }
      })
    }

    const onLoad = () => {
      if (disposed || showStarted) return
      showStarted = true
      console.info('InterstitialAd onLoad callback triggered v1rknehtfa')
      try {
        // 保留已验证的顺序：先 show，再移除加载监听。
        interstitialAd.show().then(() => {
          if (!disposed) console.info('InterstitialAd show success')
        }).catch(err => {
          console.error('InterstitialAd show fail', err)
          cleanup()
        })
        interstitialAd.offLoad(onLoad)
      } catch (err) {
        console.error('InterstitialAd show fail', err)
        cleanup()
      }
    }

    const onError = (err: unknown) => {
      console.error('InterstitialAd onError', JSON.stringify(err))
      cleanup()
    }
    const onClose = () => {
      console.info('InterstitialAd onClose callback triggered')
      cleanup()
    }

    adCleanupRef.current = cleanup
    try {
      interstitialAd.onLoad(onLoad)
      interstitialAd.onError(onError)
      interstitialAd.onClose(onClose)
      console.info('InterstitialAd listeners registered, load begin')
      interstitialAd.load().then(() => {
        console.info('InterstitialAd load success', { disposed })
      }).catch(err => {
        console.error('InterstitialAd load fail', err)
        cleanup()
      })
    } catch (err) {
      console.error('InterstitialAd register or load fail', err)
      cleanup()
    }
  }

  useLoad(() => {
    startInterstitialAd()
  })

  useUnload(() => {
    adCleanupRef.current?.()
  })

  return <View>插屏广告测试页面</View>
}
~~~

## 验证要点

广告可加载、展示与关闭；错误、关闭和页面卸载时均清理实例。清理某个监听失败时仍继续其他清理步骤；重复回调不得重复展示。再次进入页面创建新实例，其他平台不执行 ASCF 分支。

参考：[插屏广告 API](https://developer.huawei.com/consumer/cn/doc/atomic-ascf/apis-interstitial-ad)。

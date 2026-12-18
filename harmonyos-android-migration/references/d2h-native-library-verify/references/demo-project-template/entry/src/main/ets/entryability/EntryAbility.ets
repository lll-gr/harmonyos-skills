import { UIAbility } from '@kit.AbilityKit';
import { window } from '@kit.ArkUI';
export default class EntryAbility extends UIAbility {
  onWindowStageCreate(ws: window.WindowStage) { ws.loadContent('pages/NativeVerifyDemo'); }
}

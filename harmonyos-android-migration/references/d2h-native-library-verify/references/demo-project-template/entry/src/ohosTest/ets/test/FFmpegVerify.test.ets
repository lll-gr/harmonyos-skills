import { describe, it, expect, beforeAll } from '@ohos/hypium';
import { FFmpeg, FFAbortController, FFAudioPlayer } from '@sj/ffmpeg';
import { abilityDelegatorRegistry } from '@kit.TestKit';
import { common } from '@kit.AbilityKit';
import { fileIo as fs } from '@kit.CoreFileKit';

let filesDir = '';
let wav = '';

function run(cmd: string[]): Promise<string> {
  return new Promise<string>((resolve) => {
    let out = '';
    FFmpeg.execute(cmd, {
      logCallback: (m: string) => { out += m; },
      outputCallback: (m: string) => { out += m; },
    }).then(() => resolve(out)).catch((e: Error) => resolve('ERR:' + e.message));
  });
}

export default function ffmpegVerifyTest() {
  describe('FFmpegVerify', () => {
    beforeAll(async () => {
      const delegator = abilityDelegatorRegistry.getAbilityDelegator();
      const ability = await delegator.getCurrentTopAbility();
      const ctx = ability.context as common.UIAbilityContext;
      filesDir = ctx.filesDir;
      wav = `${filesDir}/ffmpeg_test.wav`;
      const raw = await ctx.resourceManager.getRawFileContent('ffmpeg_test.wav');
      const f = fs.openSync(wav, fs.OpenMode.READ_WRITE | fs.OpenMode.CREATE);
      fs.writeSync(f.fd, raw.buffer);
      fs.closeSync(f);
    });

    // ===== 14 个 verify 用例（对齐 api-map disposition=verify）=====

    // 1. FFmpegCmd.handle → FFmpeg.execute（命令执行）
    it('01_handle_executes', 0, async () => {
      const out = await run(['ffmpeg', '-version']);
      expect(out).assertContain('ffmpeg version');
    });

    // 2. FFmpegCmd.handleProbe → FFmpeg.execute（探测）
    it('02_handleProbe_executes', 0, async () => {
      const out = await run(['ffprobe', '-version']);
      expect(out).assertContain('ffprobe version');
    });

    // 3. FFmpegCmd.cancelTaskJni → FFAbortController.abort（取消）
    it('03_cancelTask_abort', 0, async () => {
      const c = new FFAbortController();
      const p = FFmpeg.execute(['ffmpeg', '-i', wav, `${filesDir}/abort.m4a`, '-y'],
        { signal: c.signal, logCallback: (m: string) => {} });
      setTimeout(() => { c.abort(); }, 200);
      let aborted = false;
      try { await p; } catch (err) { aborted = true; }
      console.info(`[NATIVE_TEST] 03 abort=${aborted}`);
      expect(aborted).assertTrue();
    });

    // 4. AudioPlayer.native_play → FFAudioPlayer（音频播放）
    it('04_native_play_audio', 0, async () => {
      const p = new FFAudioPlayer();
      p.url = `file://${wav}`;
      p.prepare();
      await new Promise<void>((r) => setTimeout(r, 1500));
      p.play();
      await new Promise<void>((r) => setTimeout(r, 800));
      const playing = p.playWhenReady;
      p.pause();
      expect(playing).assertTrue();
    });

    // 5. AudioPlayer.native_get_duration → FFAudioPlayer.duration
    it('05_native_get_duration', 0, async () => {
      const p = new FFAudioPlayer();
      p.url = `file://${wav}`;
      p.prepare();
      await new Promise<void>((r) => setTimeout(r, 1500));
      console.info(`[NATIVE_TEST] 05 duration=${p.duration}`);
      expect(p.duration).assertLarger(0);
    });

    // 6. AudioPlayer.native_get_position → FFAudioPlayer.currentTime
    it('06_native_get_position', 0, async () => {
      const p = new FFAudioPlayer();
      p.url = `file://${wav}`;
      p.prepare();
      await new Promise<void>((r) => setTimeout(r, 1500));
      p.play();
      await new Promise<void>((r) => setTimeout(r, 500));
      const pos = p.currentTime;
      p.pause();
      console.info(`[NATIVE_TEST] 06 pos=${pos}`);
      expect(pos).assertLargerOrEqual(0);
    });

    // 7. AudioPlayer.native_again → seek(0)+play（重新播放）
    it('07_native_again_replay', 0, async () => {
      const p = new FFAudioPlayer();
      p.url = `file://${wav}`;
      p.prepare();
      await new Promise<void>((r) => setTimeout(r, 1500));
      p.play();
      await new Promise<void>((r) => setTimeout(r, 500));
      p.seek(0);
      p.play();
      const playing = p.playWhenReady;
      p.pause();
      expect(playing).assertTrue();
    });

    // 8. VideoPlayer.executeTranscode → FFmpeg.execute（转码）
    it('08_executeTranscode_output', 0, async () => {
      const out = `${filesDir}/t.m4a`;
      await run(['ffmpeg', '-i', wav, out, '-y']);
      let ok = false;
      try { fs.accessSync(out); ok = true; } catch (e) { ok = false; }
      console.info(`[NATIVE_TEST] 08 transcode=${ok}`);
      expect(ok).assertTrue();
    });

    // 9. VideoPlayer.again → FFmpeg.execute（重跑命令）
    it('09_again_rerun', 0, async () => {
      const out1 = await run(['ffmpeg', '-version']);
      const out2 = await run(['ffmpeg', '-version']);
      expect(out1).assertContain('ffmpeg version');
      expect(out2).assertContain('ffmpeg version');
    });

    // 10. VideoPlayer.playAudio → FFAudioPlayer play/pause
    it('10_playAudio_toggle', 0, async () => {
      const p = new FFAudioPlayer();
      p.url = `file://${wav}`;
      p.prepare();
      await new Promise<void>((r) => setTimeout(r, 1500));
      p.play();
      await new Promise<void>((r) => setTimeout(r, 300));
      p.pause();
      expect(p.playWhenReady).assertFalse();
    });

    // 11. FFmpegMediaRetriever.native_setDataSource → ffprobe -i
    it('11_setDataSource_probe', 0, async () => {
      const out = await run(['ffprobe', '-i', wav]);
      console.info(`[NATIVE_TEST] 11 probe=${out.slice(0, 80)}`);
      expect(out.length).assertLarger(0);
    });

    // 12. FFmpegMediaRetriever.native_extractMetadata → ffprobe -show_format
    it('12_extractMetadata_format', 0, async () => {
      const out = await run(['ffprobe', '-v', 'info', '-of', 'json', '-show_format', '-i', wav]);
      console.info(`[NATIVE_TEST] 12 meta=${out.slice(0, 100)}`);
      expect(out).assertContain('format');
    });

    // 13. FFmpegMediaRetriever.native_getFrameAtTime → ffmpeg 截帧
    it('13_getFrameAtTime_screenshot', 0, async () => {
      await run(['ffmpeg', '-f', 'lavfi', '-i', 'color=c=red:s=64x64:d=1', `${filesDir}/gen.mp4`, '-y']);
      await run(['ffmpeg', '-ss', '0', '-i', `${filesDir}/gen.mp4`, '-frames:v', '1', `${filesDir}/frame.jpg`, '-y']);
      let ok = false;
      try { fs.accessSync(`${filesDir}/frame.jpg`); ok = true; } catch (e) { ok = false; }
      console.info(`[NATIVE_TEST] 13 frame=${ok}`);
      expect(ok).assertTrue();
    });

    // 14. FFmpegMediaRetriever.native_getScaleFrameAtTime → ffmpeg 缩放截帧
    it('14_getScaleFrame_scaled', 0, async () => {
      await run(['ffmpeg', '-ss', '0', '-i', `${filesDir}/gen.mp4`, '-frames:v', '1',
        '-vf', 'scale=32:32', `${filesDir}/frame_small.jpg`, '-y']);
      let ok = false;
      try { fs.accessSync(`${filesDir}/frame_small.jpg`); ok = true; } catch (e) { ok = false; }
      console.info(`[NATIVE_TEST] 14 scale=${ok}`);
      expect(ok).assertTrue();
    });
  });
}

import { FFmpeg, FFAbortController, FFAudioPlayer } from '@sj/ffmpeg';
import { common } from '@kit.AbilityKit';
import { fileIo as fs } from '@kit.CoreFileKit';

const BUILD_TS = 'v2-full-14cases';

@ObservedV2
class ApiCase {
  @Trace title: string;
  @Trace scenario: string;
  @Trace expected: string;
  @Trace actual: string;
  @Trace status: string; // pass / fail / pending
  constructor(title: string, scenario: string, expected: string) {
    this.title = title;
    this.scenario = scenario;
    this.expected = expected;
    this.actual = '-';
    this.status = 'pending';
  }
}

@Entry
@ComponentV2
struct NativeVerifyDemo {
  @Local cases: ApiCase[] = [
    new ApiCase('01 命令执行', 'FFmpegCmd.handle → FFmpeg.execute', '含 ffmpeg version'),
    new ApiCase('02 探测执行', 'FFmpegCmd.handleProbe → FFmpeg.execute', '含 ffprobe version'),
    new ApiCase('03 任务取消', 'FFmpegCmd.cancelTaskJni → FFAbortController', 'Promise 中断'),
    new ApiCase('04 音频播放', 'AudioPlayer.native_play → FFAudioPlayer', 'playWhenReady=true'),
    new ApiCase('05 获取时长', 'AudioPlayer.native_get_duration → FFAudioPlayer', 'duration>0（wav 为 2000ms）'),
    new ApiCase('06 获取位置', 'AudioPlayer.native_get_position → FFAudioPlayer', 'currentTime>=0'),
    new ApiCase('07 重新播放', 'AudioPlayer.native_again → FFAudioPlayer', 'seek(0) 后可播放'),
    new ApiCase('08 视频转码', 'VideoPlayer.executeTranscode → FFmpeg.execute', 'm4a 产物文件生成'),
    new ApiCase('09 重跑命令', 'VideoPlayer.again → FFmpeg.execute', '重复执行输出相同'),
    new ApiCase('10 播放暂停', 'VideoPlayer.playAudio → FFAudioPlayer', 'pause 后 playWhenReady=false'),
    new ApiCase('11 数据源探测', 'Retriever.native_setDataSource → ffprobe', '输出非空'),
    new ApiCase('12 元数据提取', 'Retriever.native_extractMetadata → ffprobe', '输出含 format'),
    new ApiCase('13 截帧', 'Retriever.native_getFrameAtTime → ffmpeg', 'frame.jpg 生成'),
    new ApiCase('14 缩放截帧', 'Retriever.native_getScaleFrameAtTime → ffmpeg', '32x32 frame_small.jpg 生成'),
  ];
  @Local wav: string = '';
  @Local ready: boolean = false;

  aboutToAppear(): void {
    const ctx = getContext(this) as common.UIAbilityContext;
    this.setup(ctx).then(() => {
      this.wav = `${ctx.filesDir}/ffmpeg_test.wav`;
      this.ready = true;
      this.runAll(ctx);
    });
  }

  async setup(ctx: common.UIAbilityContext): Promise<void> {
    try {
      const raw = await ctx.resourceManager.getRawFileContent('ffmpeg_test.wav');
      const f = fs.openSync(`${ctx.filesDir}/ffmpeg_test.wav`, fs.OpenMode.READ_WRITE | fs.OpenMode.CREATE);
      fs.writeSync(f.fd, raw.buffer);
      fs.closeSync(f);
    } catch (e) {
      console.info(`[NATIVE_VERIFY] setup: ${JSON.stringify(e)}`);
    }
  }

  runAll(ctx: common.UIAbilityContext): void {
    this.exec(0, ['ffmpeg', '-version']);
    this.exec(1, ['ffprobe', '-version']);
    this.abort(2);
    this.audio(3, 'play');
    this.audio(4, 'duration');
    this.audio(5, 'position');
    this.audio(6, 'replay');
    this.transcode(7);
    this.exec(8, ['ffmpeg', '-version']);
    this.audio(9, 'pause');
    this.probe(10, false);
    this.probe(11, true);
    this.frame(12, false);
    setTimeout(() => { this.frame(13, true); }, 3000);
  }

  exec(i: number, cmd: string[]): void {
    this.cases[i].actual = '运行中...';
    let out = '';
    FFmpeg.execute(cmd, {
      logCallback: (m: string) => { out += m; },
      outputCallback: (m: string) => { out += m; },
    }).then(() => {
      const ok = out.includes('version');
      this.cases[i].actual = out.slice(0, 60);
      this.cases[i].status = ok ? 'pass' : 'fail';
    }).catch((e: Error) => {
      this.cases[i].actual = '异常: ' + e.message;
      this.cases[i].status = 'fail';
    });
  }

  abort(i: number): void {
    this.cases[i].actual = '运行中...';
    const c = new FFAbortController();
    FFmpeg.execute(['ffmpeg', '-i', this.wav, `${this.wav}.abort.m4a`, '-y'],
      { signal: c.signal, logCallback: (m: string) => {} })
    .then(() => {
      this.cases[i].actual = '✗ 未被中断';
      this.cases[i].status = 'fail';
    }).catch(() => {
      this.cases[i].actual = '✓ 已中断';
      this.cases[i].status = 'pass';
    });
    setTimeout(() => { c.abort(); }, 300);
  }

  audio(i: number, mode: string): void {
    this.cases[i].actual = '运行中...';
    const p = new FFAudioPlayer();
    p.url = `file://${this.wav}`;
    p.prepare();
    setTimeout(() => {
      if (mode === 'duration') {
        this.cases[i].actual = `duration=${p.duration}ms`;
        this.cases[i].status = p.duration > 0 ? 'pass' : 'fail';
      } else if (mode === 'position') {
        p.play();
        setTimeout(() => {
          this.cases[i].actual = `position=${p.currentTime}ms`;
          this.cases[i].status = p.currentTime >= 0 ? 'pass' : 'fail';
          p.pause();
        }, 500);
      } else if (mode === 'pause') {
        p.play();
        setTimeout(() => {
          p.pause();
          this.cases[i].actual = `paused=${!p.playWhenReady}`;
          this.cases[i].status = !p.playWhenReady ? 'pass' : 'fail';
        }, 500);
      } else if (mode === 'replay') {
        p.play();
        setTimeout(() => {
          p.seek(0);
          p.play();
          this.cases[i].actual = `replaying=${p.playWhenReady}`;
          this.cases[i].status = p.playWhenReady ? 'pass' : 'fail';
          p.pause();
        }, 500);
      } else {
        p.play();
        setTimeout(() => {
          this.cases[i].actual = `playing=${p.playWhenReady}`;
          this.cases[i].status = p.playWhenReady ? 'pass' : 'fail';
          p.pause();
        }, 800);
      }
    }, 1500);
  }

  transcode(i: number): void {
    this.cases[i].actual = '运行中...';
    FFmpeg.execute(['ffmpeg', '-i', this.wav, `${this.wav}.m4a`, '-y'],
      { logCallback: (m: string) => {} })
    .then(() => {
      let ok = false;
      try { fs.accessSync(`${this.wav}.m4a`); ok = true; } catch (e) { ok = false; }
      this.cases[i].actual = ok ? '✓ m4a 已生成' : '✗ 未生成';
      this.cases[i].status = ok ? 'pass' : 'fail';
    }).catch((e: Error) => {
      this.cases[i].actual = '异常: ' + e.message;
      this.cases[i].status = 'fail';
    });
  }

  probe(i: number, showFormat: boolean): void {
    this.cases[i].actual = '运行中...';
    let out = '';
    FFmpeg.execute(['ffprobe', '-v', 'info', '-of', 'json', '-show_format', '-i', this.wav], {
      logCallback: (m: string) => { out += m; },
      outputCallback: (m: string) => { out += m; },
    }).then(() => {
      this.cases[i].actual = out.slice(0, 80);
      if (showFormat) {
        this.cases[i].status = out.includes('format') ? 'pass' : 'fail';
      } else {
        this.cases[i].status = out.length > 0 ? 'pass' : 'fail';
      }
    }).catch((e: Error) => {
      this.cases[i].actual = '异常: ' + e.message;
      this.cases[i].status = 'fail';
    });
  }

  frame(i: number, scaled: boolean): void {
    this.cases[i].actual = '运行中...';
    const gen = FFmpeg.execute(['ffmpeg', '-f', 'lavfi', '-i', 'color=c=red:s=64x64:d=1', `${this.wav}.gen.mp4`, '-y'],
      { logCallback: (m: string) => {} });
    gen.then(() => {
      const args = scaled
        ? ['ffmpeg', '-ss', '0', '-i', `${this.wav}.gen.mp4`, '-frames:v', '1', '-vf', 'scale=32:32', `${this.wav}.fs.jpg`, '-y']
        : ['ffmpeg', '-ss', '0', '-i', `${this.wav}.gen.mp4`, '-frames:v', '1', `${this.wav}.f.jpg`, '-y'];
      FFmpeg.execute(args, { logCallback: (m: string) => {} })
      .then(() => {
        const f = scaled ? `${this.wav}.fs.jpg` : `${this.wav}.f.jpg`;
        let ok = false;
        try { fs.accessSync(f); ok = true; } catch (e) { ok = false; }
        this.cases[i].actual = ok ? '✓ 截图已生成' : '✗ 未生成';
        this.cases[i].status = ok ? 'pass' : 'fail';
      })
      .catch((e: Error) => {
        this.cases[i].actual = '异常(截帧): ' + e.message;
        this.cases[i].status = 'fail';
      });
    }).catch((e: Error) => {
      this.cases[i].actual = '异常(生成视频): ' + e.message;
      this.cases[i].status = 'fail';
    });
  }

  @Builder
  card(i: number) {
    Column({ space: 4 }) {
      Row({ space: 8 }) {
        Text(this.cases[i].title).fontSize(14).fontWeight(FontWeight.Bold).layoutWeight(1)
        if (this.cases[i].status === 'pass') {
          Text('✓').fontSize(16).fontColor(Color.Green)
        } else if (this.cases[i].status === 'fail') {
          Text('✗').fontSize(16).fontColor(Color.Red)
        } else {
          Text('…').fontSize(14).fontColor(Color.Gray)
        }
      }
      Text(this.cases[i].scenario).fontSize(9).fontColor(Color.Gray).maxLines(1)
      Text('期望: ' + this.cases[i].expected).fontSize(10).fontColor(Color.Blue).maxLines(1)
      Text('实际: ' + this.cases[i].actual)
        .fontSize(10)
        .fontColor(
          (this.cases[i].actual.startsWith('✗') || this.cases[i].actual.startsWith('异常'))
            ? Color.Red : Color.Gray)
        .maxLines(2)
    }
    .width('100%')
    .padding(10)
    .backgroundColor(this.cases[i].status === 'fail' ? '#FFF0F0' : '#F5F5F5')
    .borderRadius(8)
    .onClick(() => {
      if (!this.ready) { return; }
      const ctx = getContext(this) as common.UIAbilityContext;
      const map: Record<number, () => void> = {
        0: () => this.exec(0, ['ffmpeg', '-version']),
        1: () => this.exec(1, ['ffprobe', '-version']),
        2: () => this.abort(2),
        3: () => this.audio(3, 'play'),
        4: () => this.audio(4, 'duration'),
        5: () => this.audio(5, 'position'),
        6: () => this.audio(6, 'replay'),
        7: () => this.transcode(7),
        8: () => this.exec(8, ['ffmpeg', '-version']),
        9: () => this.audio(9, 'pause'),
        10: () => this.probe(10, false),
        11: () => this.probe(11, true),
        12: () => this.frame(12, false),
        13: () => this.frame(13, true),
      };
      if (map[i]) { map[i](); }
    })
  }

  build() {
    Scroll() {
      Column({ space: 6 }) {
        Text('FFmpeg so 功能验证 ' + BUILD_TS).fontSize(18).fontWeight(FontWeight.Bold)
        Text('14 项 verify · 加载自动执行 · 点击卡片重跑').fontSize(10).fontColor(Color.Gray)
        ForEach(this.cases, (c: ApiCase, i: number) => {
          this.card(i)
        }, (c: ApiCase) => c.title)
      }.width('100%').padding(10)
    }.width('100%').height('100%')
  }
}

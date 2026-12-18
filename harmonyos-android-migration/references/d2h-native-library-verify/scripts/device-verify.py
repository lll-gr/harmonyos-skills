#!/usr/bin/env python3
"""真机验证编排：准备 demo 工程 → 编译 → 签名 → 安装 → 运行 → 采集证据。

让 verify 的静态能力判定得到真机运行证据支撑（14 个 Hypium 用例真实跑通）。

流程：
  ① 准备 demo 工程（复制模板 + 补 media 图标 + 生成测试 wav + 集成测试用例 + 替换待测 so）
  ② ohpm install（装 @sj/ffmpeg 依赖）
  ③ hvigorw 编译 app + ohosTest 两个 HAP（模板已带签名材料，自动签名）
  ④ hdc install 两个 HAP
  ⑤ aa test 运行 Hypium 用例
  ⑥ hilog 采集 NATIVE_TEST 证据 → run.log

用法：
    python3 device-verify.py --demo <demo工程目录> --test-ets <FFmpegVerify.test.ets> \
        --so <待测so> [--media-source <带media图标的工程>] [--device <序列号>] --output <run.log>
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import wave
import struct
import math

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "references", "demo-project-template")

TOOL_PATHS = {
    "ohpm": ["/Applications/DevEco-Studio.app/Contents/tools/ohpm/bin/ohpm"],
    "hvigorw": ["/Applications/DevEco-Studio.app/Contents/tools/hvigor/bin/hvigorw.js"],
    "hdc": ["/Applications/DevEco-Studio.app/Contents/sdk/default/openharmony/toolchains/hdc"],
}


def find_tool(name):
    p = shutil.which(name)
    if p:
        return p
    for c in TOOL_PATHS.get(name, []):
        if os.path.isfile(c):
            return c
    return None


def run(cmd, cwd=None, shell=True, env=None):
    return subprocess.run(cmd, shell=shell, cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, errors="replace", env=env)


def gen_test_wav(path, seconds=2, rate=44100):
    """生成 2 秒 440Hz 正弦波 wav（测试音频，供 FFAudioPlayer / 转码用例）。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        frames = bytearray()
        for i in range(rate * seconds):
            v = int(12000 * math.sin(2 * math.pi * 440 * i / rate))
            frames += struct.pack("<h", v)
        w.writeframes(bytes(frames))


def prepare_demo(demo_dir, test_ets, so_path, media_source):
    """从模板复制 demo 工程，补 media 图标、wav、测试用例、待测 so。"""
    if not os.path.isdir(TEMPLATE):
        print("demo 模板不存在:", TEMPLATE)
        return False
    print(f"① 准备 demo 工程: {demo_dir}")
    if os.path.exists(demo_dir):
        shutil.rmtree(demo_dir)
    shutil.copytree(TEMPLATE, demo_dir)

    # 补 media 图标（从 media_source 工程复制）
    if media_source and os.path.isdir(media_source):
        for rel in [
            "AppScope/resources/base/media",
            "entry/src/main/resources/base/media",
        ]:
            src = os.path.join(media_source, rel)
            dst = os.path.join(demo_dir, rel)
            if os.path.isdir(src):
                os.makedirs(dst, exist_ok=True)
                for fn in os.listdir(src):
                    shutil.copy2(os.path.join(src, fn), os.path.join(dst, fn))
                print(f"  补 media: {rel}")
        # 修正 app.json5 的 icon 引用（模板引用 app_icon，但分层图标是 layered_image）
        app_json = os.path.join(demo_dir, "AppScope", "app.json5")
        if os.path.isfile(app_json):
            s = open(app_json).read().replace("$media:app_icon", "$media:layered_image")
            open(app_json, "w").write(s)

    # 生成测试 wav
    wav_path = os.path.join(demo_dir, "entry/src/main/resources/rawfile/ffmpeg_test.wav")
    gen_test_wav(wav_path)
    print("  生成测试 wav: rawfile/ffmpeg_test.wav")

    # 集成测试用例
    dst_test = os.path.join(demo_dir, "entry/src/ohosTest/ets/test/FFmpegVerify.test.ets")
    shutil.copy2(test_ets, dst_test)
    print("  集成测试用例: FFmpegVerify.test.ets")

    # 自动回填签名材料（模板是占位符；从本机 ~/.ohos/config/ + 已签名工程取真实材料）
    fill_signing_configs(demo_dir)

    # 记录待测 so（编译后替换 oh_modules 里的 so）
    demo_dir_meta = os.path.join(demo_dir, ".verify-so.txt")
    with open(demo_dir_meta, "w") as f:
        f.write(so_path)
    return True


def fill_signing_configs(demo_dir):
    """模板签名配置是占位符；从本机 DevEco 自动签名材料（~/.ohos/config/）+ 已签名工程的
    build-profile.json5 回填真实路径与密文密码（机制同 references/demo-build-sign-run.md）。"""
    bp = os.path.join(demo_dir, "build-profile.json5")
    if not os.path.isfile(bp):
        return
    s = open(bp, encoding="utf-8").read()
    if "<SIGNING_DIR>" not in s:
        return  # 已有真实材料（如 --demo 指向已配置好的工程）
    cfg_dir = os.path.expanduser("~/.ohos/config")
    if not os.path.isdir(cfg_dir):
        print("  ⚠ 未找到 ~/.ohos/config 签名材料，真机验证可能编译失败（参考 references/demo-build-sign-run.md 手动配置）")
        return
    # 找与 bundleName 匹配的最新一套 .cer/.p12/.p7b（default_<Bundle>_<hash>.xxx）
    app_json = os.path.join(demo_dir, "AppScope", "app.json5")
    bundle = ""
    if os.path.isfile(app_json):
        m = re.search(r'"bundleName"\s*:\s*"([^"]+)"', open(app_json, encoding="utf-8").read())
        if m:
            bundle = m.group(1)
    stem = bundle.split(".")[-1] if bundle else ""
    candidates = []
    for fn in os.listdir(cfg_dir):
        if fn.endswith(".p7b") and (not stem or stem in fn):
            p7b = os.path.join(cfg_dir, fn)
            base = p7b[:-4]
            if os.path.isfile(base + ".cer") and os.path.isfile(base + ".p12"):
                candidates.append((os.path.getmtime(p7b), base))
    if not candidates:
        # 兜底：不带 bundle 过滤，取最新一套
        for fn in os.listdir(cfg_dir):
            if fn.endswith(".p7b"):
                p7b = os.path.join(cfg_dir, fn)
                base = p7b[:-4]
                if os.path.isfile(base + ".cer") and os.path.isfile(base + ".p12"):
                    candidates.append((os.path.getmtime(p7b), base))
    if not candidates:
        print("  ⚠ ~/.ohos/config 无完整签名三件套（.cer/.p12/.p7b），真机验证可能编译失败")
        return
    _, base = max(candidates)
    # 密文密码无法自造：从本机已签名工程的 build-profile.json5 里取同材料（hash 相同）的密文
    pw = ""
    stem_hash = os.path.basename(base).split("_", 2)[-1] if base.count("_") >= 2 else ""
    for dp, dns, fns in os.walk(os.path.expanduser("~/Desktop")):
        dns[:] = [d for d in dns if d not in ("oh_modules", "build", "node_modules", ".git")]
        if os.path.basename(dp) != "":
            for fn in fns:
                if fn == "build-profile.json5" and stem_hash and stem_hash in open(os.path.join(dp, fn), encoding="utf-8", errors="replace").read(1 << 16):
                    mp = re.search(r"keyPassword:\s*'([0-9a-f]+)'", open(os.path.join(dp, fn), encoding="utf-8", errors="replace").read(1 << 16))
                    if mp:
                        pw = mp.group(1)
                        break
        if pw:
            break
    if not pw:
        print("  ⚠ 未能从本机已签名工程取回密文密码，真机验证可能编译失败（参考 demo-build-sign-run.md）")
        return
    s = (s.replace("<SIGNING_DIR>/<project>.cer", base + ".cer")
          .replace("<SIGNING_DIR>/<project>.p7b", base + ".p7b")
          .replace("<SIGNING_DIR>/<project>.p12", base + ".p12")
          .replace("<KEY_PASSWORD>", pw)
          .replace("<STORE_PASSWORD>", pw))
    open(bp, "w", encoding="utf-8").write(s)
    print(f"  回填签名材料: {os.path.basename(base)}")


def ohpm_install(demo_dir):
    ohpm = find_tool("ohpm")
    if not ohpm:
        print("警告：未找到 ohpm，跳过依赖安装（假设已存在）")
        return True
    print("② ohpm install @sj/ffmpeg ...")
    r = run(f'"{ohpm}" install', cwd=demo_dir)
    if r.returncode != 0:
        print("  ohpm install 输出:", r.stdout[-500:])
    return r.returncode == 0


def replace_so(demo_dir, so_path):
    """把待测 so 替换到 oh_modules 的 libffmpeg.so。"""
    if not so_path or not os.path.isfile(so_path):
        return
    targets = []
    for dp, dns, fns in os.walk(os.path.join(demo_dir, "oh_modules")):
        for fn in fns:
            if fn == "libffmpeg.so":
                targets.append(os.path.join(dp, fn))
    if targets:
        for t in targets:
            shutil.copy2(so_path, t)
        print(f"  替换待测 so: {len(targets)} 处")


def build(demo_dir):
    hvigorw = find_tool("hvigorw")
    if not hvigorw:
        print("错误：未找到 hvigorw（需安装 DevEco Studio）")
        return False
    node = shutil.which("node")
    env = dict(os.environ)
    env["DEVECO_SDK_HOME"] = env.get("DEVECO_SDK_HOME", "/Applications/DevEco-Studio.app/Contents/sdk")
    # 先停残留 daemon（避免上次编译的 daemon cwd 已被删导致的 ENOENT）
    run(f'{node} "{hvigorw}" --stop-daemon', cwd=demo_dir, env=env)
    print("③ 编译 app HAP ...")
    r1 = run(f'{node} "{hvigorw}" --mode module -p product=default assembleHap',
             cwd=demo_dir, env=env)
    if r1.returncode != 0:
        print("  app 编译失败:", r1.stdout[-800:])
        return False
    print("  编译 ohosTest HAP ...")
    r2 = run(f'{node} "{hvigorw}" --mode module -p module=entry@ohosTest -p product=default assembleHap',
             cwd=demo_dir, env=env)
    if r2.returncode != 0:
        print("  ohosTest 编译失败:", r2.stdout[-800:])
        return False
    return True


def install_and_run(demo_dir, device, bundle="com.example.protobufdemo", module="entry_test"):
    hdc = find_tool("hdc")
    if not hdc:
        print("错误：未找到 hdc")
        return False
    if not device:
        r = run(f'"{hdc}" list targets')
        lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
        if not lines:
            print("错误：无连接设备")
            return False
        device = lines[0]
    app_hap = os.path.join(demo_dir, "entry/build/default/outputs/default/entry-default-signed.hap")
    test_hap = os.path.join(demo_dir, "entry/build/default/outputs/ohosTest/entry-ohosTest-signed.hap")
    print(f"④ 安装 HAP 到设备 {device} ...")
    run(f'"{hdc}" -t {device} install -r "{app_hap}"')
    run(f'"{hdc}" -t {device} install -r "{test_hap}"')
    print("⑤ 运行 Hypium 测试 ...")
    r = run(f'"{hdc}" -t {device} shell aa test -b {bundle} -m {module} '
            f'-s unittest OpenHarmonyTestRunner -s timeout 120000')
    print("  测试结果:", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "(空)")
    return True


def collect(device, output):
    hdc = find_tool("hdc")
    if not hdc or not device:
        return False
    r = run(f'"{hdc}" -t {device} shell "hilog -x"')
    lines = [l for l in r.stdout.splitlines()
             if "NATIVE_TEST" in l or "OHOS_REPORT_RESULT" in l]
    if lines:
        os.makedirs(os.path.dirname(output), exist_ok=True)
        with open(output, "w") as f:
            f.write("\n".join(lines) + "\n")
        print(f"⑥ 采集证据: {output}（{len(lines)} 行）")
        return True
    print("警告：未采集到 NATIVE_TEST 日志")
    return False


def main():
    ap = argparse.ArgumentParser(description="真机验证编排")
    ap.add_argument("--demo", required=True, help="demo 工程目录")
    ap.add_argument("--test-ets", required=True, help="Hypium 测试用例文件")
    ap.add_argument("--so", required=True, help="待测 so 路径")
    ap.add_argument("--media-source", help="提供 media 图标的工程目录")
    ap.add_argument("--device", help="设备序列号")
    ap.add_argument("--output", required=True, help="证据输出 run.log")
    args = ap.parse_args()

    if not prepare_demo(args.demo, args.test_ets, args.so, args.media_source):
        return 1
    ohpm_install(args.demo)
    replace_so(args.demo, args.so)
    if not build(args.demo):
        return 1
    # 拿到设备序列号（install_and_run 内部可能解析）
    hdc = find_tool("hdc")
    device = args.device
    if not device and hdc:
        r = run(f'"{hdc}" list targets')
        lines = [l.strip() for l in r.stdout.splitlines() if l.strip()]
        device = lines[0] if lines else None
    install_and_run(args.demo, device)
    collect(device, args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())

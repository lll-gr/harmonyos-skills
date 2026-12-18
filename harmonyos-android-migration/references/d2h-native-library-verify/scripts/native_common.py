#!/usr/bin/env python3
"""d2h-native-library 两个 skill 共享的工具/能力检测模块。

供 d2h-native-library-analyse 和 d2h-native-library-verify 复用：
  - 工具发现（llvm-nm / llvm-readelf / c++filt，自动探测 DevEco SDK / Android NDK 路径）
  - 场景分类（classify_feature，Java 类名 → 功能场景）
  - 能力检测（CAPABILITY_RULES：从 so/a 导出符号检测真实能力）
  - 符号 demangle（C++ mangled 名 → 可读的 FFAV::FFAudioPlayer::Play(...)）
"""
import html as _html
import os
import re
import shutil
import subprocess

# ==================== 工具发现 ====================
TOOL_INSTALL_HINTS = {
    "llvm-nm": "① DevEco Studio（推荐）https://developer.huawei.com/consumer/cn/deveco-studio/  "
               "② macOS: brew install llvm  ③ Linux: sudo apt install binutils",
    "llvm-readelf": "① DevEco Studio（推荐）https://developer.huawei.com/consumer/cn/deveco-studio/  "
                    "② macOS: brew install llvm  ③ Linux: sudo apt install binutils",
    "c++filt": "① DevEco Studio（自带 llvm-cxxfilt）  ② macOS: 系统自带 /usr/bin/c++filt  ③ Linux: sudo apt install binutils",
}


def run(cmd):
    try:
        return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, errors="replace").stdout
    except OSError:
        return ""


def sdk_bin_dirs():
    """返回可能包含 llvm-nm/llvm-readelf/c++filt 的 SDK bin 目录列表。"""
    dirs = []
    home = os.path.expanduser("~")

    def add(d):
        if d and os.path.isdir(d):
            dirs.append(d)

    # Android NDK
    for env in ("ANDROID_NDK_HOME", "ANDROID_NDK_ROOT"):
        v = os.environ.get(env)
        if v:
            add(os.path.join(v, "toolchains/llvm/prebuilt"))
    sdk = os.environ.get("ANDROID_HOME")
    if sdk:
        ndk = os.path.join(sdk, "ndk")
        if os.path.isdir(ndk):
            for v in os.listdir(ndk):
                add(os.path.join(ndk, v, "toolchains/llvm/prebuilt"))
    # DevEco / OpenHarmony SDK
    for env in ("OHOS_SDK_HOME", "DEVECO_SDK_HOME"):
        v = os.environ.get(env)
        if v:
            for sub in ("default/openharmony/native/llvm/bin",
                        "openharmony/native/llvm/bin", "native/llvm/bin"):
                add(os.path.join(v, sub))
    add("/Applications/DevEco-Studio.app/Contents/sdk/default/openharmony/native/llvm/bin")
    add("/Applications/DevEco-Studio.app/Contents/sdk/default/hms/native/BiSheng/bin")
    add(os.path.join(home, "Library/OpenHarmony/Sdk"))
    return dirs


def resolve_tool(names):
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    for d in sdk_bin_dirs():
        for n in names:
            c = os.path.join(d, n)
            if os.path.isfile(c):
                return c
    return None


def _is_elf_nm(nm_path):
    """判断 nm 能否解析 ELF：llvm-nm 可以；GNU nm 可以；macOS 旧版 /usr/bin/nm（Mach-O）不行。"""
    if not nm_path:
        return False
    if "llvm-nm" in os.path.basename(nm_path):
        return True
    try:
        out = subprocess.run([nm_path, "--version"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, errors="replace").stdout
        return "GNU" in out or "llvm-nm" in out
    except Exception:
        return False


def find_elf_nm():
    """找一个能解析 ELF 的 nm 工具（llvm-nm 优先，GNU nm 次之）。找不到返回 None。"""
    p = shutil.which("llvm-nm")
    if p:
        return p
    for d in sdk_bin_dirs():
        c = os.path.join(d, "llvm-nm")
        if os.path.isfile(c):
            return c
    p = shutil.which("nm")
    if p and _is_elf_nm(p):
        return p
    return None


def find_llvm_readelf():
    p = shutil.which("llvm-readelf")
    if p:
        return p
    for d in sdk_bin_dirs():
        c = os.path.join(d, "llvm-readelf")
        if os.path.isfile(c):
            return c
    p = shutil.which("readelf")
    if p:
        return p
    return None


def find_cxxfilt():
    """找一个 demangle 工具（c++filt 优先，llvm-cxxfilt 次之）。找不到返回 None。"""
    for n in ("c++filt", "llvm-cxxfilt"):
        p = shutil.which(n)
        if p:
            return p
    for d in sdk_bin_dirs():
        for n in ("c++filt", "llvm-cxxfilt"):
            c = os.path.join(d, n)
            if os.path.isfile(c):
                return c
    return None


def find_hdc():
    """找 hdc（鸿蒙设备命令行工具，DevEco SDK 自带）。找不到返回 None。"""
    p = shutil.which("hdc")
    if p:
        return p
    for d in sdk_bin_dirs():
        c = os.path.join(d, "hdc")
        if os.path.isfile(c):
            return c
    for c in ["/Applications/DevEco-Studio.app/Contents/sdk/default/openharmony/toolchains/hdc",
              "/Applications/DevEco-Studio.app/Contents/sdk/default/hms/toolchains/hdc"]:
        if os.path.isfile(c):
            return c
    return None


def list_devices(hdc=None):
    """返回已连接的设备序列号列表。无设备返回 []。"""
    hdc = hdc or find_hdc()
    if not hdc:
        return []
    out = run([hdc, "list", "targets"])
    return [l.strip() for l in out.splitlines() if l.strip()]


# ==================== 符号 demangle ====================
def demangle_symbol(sym, cxxfilt=None):
    """把 C++ mangled 符号 demangle 成可读名字。失败返回原符号。"""
    if not cxxfilt or not sym or not sym.startswith("_Z"):
        return sym
    try:
        out = subprocess.run([cxxfilt, sym], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             text=True, errors="replace").stdout
        d = out.strip()
        return d if d and d != sym else sym
    except Exception:
        return sym


# ==================== 场景分类 ====================
def classify_feature(class_name):
    """按 Java 类名精确匹配功能场景（与 analyse/verify 共用，避免 Player 子串误伤）。"""
    cls = (class_name or "").lower()
    if "nextplayer" in cls:
        return "视频播放(NextPlayer引擎)"
    if "videoplayer" in cls:
        return "视频滤镜预览(VideoPlayer)"
    if "audioplayer" in cls or "musicplayer" in cls:
        return "音频播放(AudioPlayer)"
    if "ffmpegcmd" in cls or "transcode" in cls:
        return "视频剪辑处理(FFmpegCmd)"
    if "mediaretriever" in cls or "metadata" in cls:
        return "媒体格式探测(MediaRetriever)"
    if "livepusher" in cls or "rtmp" in cls:
        return "直播推流(LivePusher)"
    if "visualizer" in cls or "fft" in cls or "spectrum" in cls:
        return "音频可视化(FrankVisualizer)"
    if "equalizer" in cls:
        return "均衡器(Equalizer)"
    return None


# ==================== so/a 符号提取 ====================
def get_lib_exports(so_path, nm_tool):
    """提取 .so/.a 的对外符号名集合。

    - .so：动态导出符号（llvm-nm -D --defined-only --extern-only）
    - .a ：全局定义符号（llvm-nm --defined-only；ar 归档无动态符号表，
           取类型为大写字母 T/D/B/R/C 的全局符号）
    """
    if not nm_tool:
        return set()
    if so_path.endswith(".a"):
        out = run([nm_tool, "--defined-only", so_path])
        exports = set()
        for line in out.splitlines():
            s = line.strip()
            if not s or s.endswith(":"):
                continue
            parts = s.split()
            if len(parts) >= 3 and parts[1] and parts[1][0].isupper():
                exports.add(parts[2])
        return exports
    out = run([nm_tool, "-D", "--defined-only", "--extern-only", so_path])
    exports = set()
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 3:
            exports.add(parts[2])
    return exports


# ==================== 能力检测（从 so/a 导出符号判断）====================
# 每项：(能力名, 符号名正则, 说明)。正则匹配导出符号名，命中任一即证明 so/a 真实具备该能力。
CAPABILITY_RULES = [
    # FFmpeg 核心库
    ("音视频编解码", r"^avcodec_", "avcodec 库（编解码核心）"),
    ("封装/解封装", r"^avformat_", "avformat 库（封装/解封装）"),
    ("滤镜", r"^avfilter_", "avfilter 库（滤镜）"),
    ("视频缩放", r"^swscale_", "swscale 库（像素缩放）"),
    ("音频重采样", r"^swresample_", "swresample 库（音频重采样）"),
    ("IO", r"^avio_", "avio 库（文件/网络 IO）"),
    # 编码器
    ("H.264 编码", r"^ff_libx264_encoder$|^x264_encoder_", "H.264 编码器（so 的 ff_libx264_encoder / .a 的 x264_encoder_*）"),
    ("AAC 编码", r"^ff_aac_encoder$|^faacEnc", "AAC 编码器（so 的 ff_aac_encoder / .a 的 faacEnc*）"),
    ("AV1 编解码", r"^ff_libaom_av1_", "libaom AV1 编解码器"),
    # 协议与封装
    ("RTMP 协议", r"^ff_rtmp_protocol$", "RTMP 推拉流协议"),
    ("RTSP 协议", r"^ff_rtsp_protocol$", "RTSP 协议"),
    ("HTTP(S) 协议", r"^ff_https?_protocol$", "HTTP/HTTPS 协议"),
    ("FLV 封装", r"^ff_flv_muxer$", "FLV 封装器"),
    ("MP4 封装", r"^ff_mp4_muxer$", "MP4 封装器"),
    ("MPEG-TS 封装", r"^ff_mpegts_muxer$", "MPEG-TS 封装器"),
    ("HLS 封装", r"^ff_hls_muxer$", "HLS 封装器"),
    # NAPI 层（@sj/ffmpeg 的 ArkTS 接口）
    ("音频播放 NAPI", r"FFAudioPlayer", "FFAudioPlayer NAPI 类（播放/时长/位置/seek）"),
    ("音频写入 NAPI", r"FFAudioWriter", "FFAudioWriter NAPI 类（PCM 编码写入）"),
    ("任务取消 NAPI", r"FFAbortSignal", "FFAbortController/FFAbortSignal NAPI 类"),
    ("命令执行 NAPI", r"FFmpeg", "FFmpeg NAPI（执行 ffmpeg/ffprobe 命令）"),
    # 常见非 FFmpeg 原生库（换一个 so 也能识别）
    ("AES 加密", r"^AES_", "OpenSSL AES 加解密"),
    ("RSA 非对称", r"^RSA_", "OpenSSL RSA"),
    ("X509 证书", r"^X509_", "OpenSSL X509 证书"),
    ("TLS/SSL", r"^SSL_|^TLS_", "OpenSSL TLS/SSL"),
    ("EVP 加密接口", r"^EVP_", "OpenSSL EVP 高层接口"),
    ("SHA 摘要", r"^SHA(1|224|256|384|512)_", "OpenSSL SHA 系列"),
    ("OpenSSL BN", r"^BN_", "OpenSSL BN 大数运算"),
    ("OpenSSL CRYPTO", r"^CRYPTO_", "OpenSSL CRYPTO"),
    ("OpenSSL 3.x(ossl)", r"^ossl_", "OpenSSL 3.x 内部符号"),
    ("AMR 编解码", r"^AMREncode|^AMRDecode", "AMR 音频编解码"),
    ("MP3 编码(LAME)", r"^lame_", "LAME MP3 编码器"),
    ("AV1 编码(libaom)", r"^aom_", "libaom AV1 编码器"),
    ("zlib 压缩", r"^(deflate|inflate|compress|uncompress)$", "zlib 压缩"),
    ("HTTP 客户端", r"^curl_", "libcurl HTTP 客户端"),
]


def detect_capabilities(exports):
    """从 so/a 导出符号检测能力。返回 {能力名: 命中符号样例}（确定性：sorted 遍历）。"""
    detected = {}
    sorted_exports = sorted(exports)
    for name, pattern, desc in CAPABILITY_RULES:
        rx = re.compile(pattern)
        for s in sorted_exports:
            if rx.search(s):
                detected[name] = s
                break
    return detected


def cluster_unknown_symbols(exports, top=25):
    """对未匹配任何能力规则的符号，按前缀聚类，返回 [(前缀, 数量)]。

    用于自动发现 so 里未纳入规则的库（如 aom_/ossl_/lame_/BN_ 等），
    让未知 so 也有能力线索，不依赖硬编码规则。
    """
    matched = set()
    for name, pattern, desc in CAPABILITY_RULES:
        rx = re.compile(pattern)
        for s in exports:
            if rx.search(s):
                matched.add(s)
    unmatched = exports - matched
    from collections import Counter
    prefixes = Counter()
    for s in unmatched:
        m = re.match(r"^([A-Za-z_]+)_", s)
        if m:
            prefixes[m.group(1)] += 1
    return prefixes.most_common(top)


# 符号前缀 → 语义（让聚类结果可读；有序匹配，长前缀优先）
PREFIX_MEANING = [
    ("ff_vf", "FFmpeg 视频滤镜"),
    ("ff_af", "FFmpeg 音频滤镜"),
    ("ff_put", "FFmpeg 像素填充"),
    ("ff_pcm", "FFmpeg PCM 格式"),
    ("ff_avg", "FFmpeg 像素平均"),
    ("ff_tx_tab", "FFmpeg 变换表"),
    ("ff", "FFmpeg 内部符号"),
    ("cfl", "libaom 帧内预测"),
    ("aom", "libaom AV1 编码器"),
    ("av", "FFmpeg avutil"),
    ("ossl", "OpenSSL 3.x"),
    ("OPENSSL", "OpenSSL 3.x"),
    ("BN", "OpenSSL BN 大数"),
    ("CRYPTO", "OpenSSL CRYPTO"),
    ("BIO", "OpenSSL BIO"),
    ("PEM", "OpenSSL PEM"),
    ("lame", "LAME MP3"),
    ("__emutls", "线程本地存储"),
]


def prefix_meaning(prefix):
    for key, meaning in PREFIX_MEANING:
        if prefix.startswith(key):
            return meaning
    return ""


# ==================== HTML 工具 ====================
def esc(v):
    return _html.escape(str(v if v is not None else "-"))

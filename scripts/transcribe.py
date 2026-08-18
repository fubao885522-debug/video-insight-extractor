#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""下载视频音频并用 Whisper 转写为文字稿。

用法:
    python transcribe.py "<视频链接>" [--model small] [--out transcript.txt]
              [--cookies cookies.txt | --cookies-from-browser edge]
              [--user-agent "Mozilla/5.0 ..."] [--format "bestaudio/best"]

依赖（任选其一）:
    pip install yt-dlp faster-whisper imageio-ffmpeg        # 推荐
    pip install yt-dlp openai-whisper                       # 需 ffmpeg 在 PATH

说明:
    - 优先使用 faster-whisper（CPU 上更快），未安装时回退 openai-whisper
    - ffmpeg 不在 PATH 时自动使用 imageio-ffmpeg 自带的二进制
    - huggingface.co 不可达时自动切换 hf-mirror.com 镜像
"""
import argparse
import glob
import os
import shutil
import sys
import urllib.request


def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "bin", "ffmpeg.exe")
    return local if os.path.exists(local) else None


def main():
    ap = argparse.ArgumentParser(description="下载视频音频并转写为文字稿")
    ap.add_argument("url", help="视频链接")
    ap.add_argument("--model", default="small",
                    help="whisper 模型: tiny/base/small/medium")
    ap.add_argument("--out", default="transcript.txt", help="输出文字稿路径")
    ap.add_argument("--cookies", default=None, help="Netscape 格式 cookies.txt 路径")
    ap.add_argument("--cookies-from-browser", default=None,
                    help="从浏览器读取 cookie: chrome/firefox/edge/...")
    ap.add_argument("--user-agent", default=None, help="自定义 User-Agent")
    ap.add_argument("--format", default="bestaudio/best", help="yt-dlp 格式选择")
    args = ap.parse_args()

    ff = find_ffmpeg()
    if ff and shutil.which("ffmpeg") is None:
        os.environ["PATH"] = os.path.dirname(ff) + os.pathsep + os.environ["PATH"]

    try:
        import yt_dlp
    except ImportError:
        sys.exit("缺少 yt-dlp，请先运行：pip install yt-dlp")

    opts = {
        "format": args.format,
        "outtmpl": "audio_tmp.%(ext)s",
        "quiet": True,
        "no_warnings": True,
    }
    if args.cookies:
        opts["cookiefile"] = args.cookies
    if args.cookies_from_browser:
        opts["cookiesfrombrowser"] = (args.cookies_from_browser, None)
    if args.user_agent:
        opts["user_agent"] = args.user_agent

    print("正在下载音频…")
    try:
        yt_dlp.YoutubeDL(opts).download([args.url])
    except Exception as e:  # noqa: BLE001
        sys.exit(f"下载失败：{e}")

    audio_files = [f for f in glob.glob("audio_tmp.*")]
    if not audio_files:
        sys.exit("下载未产生音频文件")
    audio = audio_files[0]
    print("音频文件:", audio)

    print(f"正在用 Whisper({args.model}) 转写…")
    engine = "unknown"
    try:
        from faster_whisper import WhisperModel
        if os.environ.get("HF_ENDPOINT") is None:
            try:
                urllib.request.urlopen("https://huggingface.co", timeout=8)
            except Exception:
                os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
                print("huggingface.co 不可达，使用镜像 hf-mirror.com")
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
        model = WhisperModel(args.model, device="cpu", compute_type="int8")
        segments, _info = model.transcribe(audio, language="zh",
                                           vad_filter=True)
        lines = [f"[{s.start:7.1f}-{s.end:7.1f}] {s.text.strip()}"
                 for s in segments]
        text = "\n".join(lines)
        engine = "faster-whisper"
    except ImportError:
        try:
            import whisper
        except ImportError:
            sys.exit("缺少转写引擎：pip install faster-whisper 或 openai-whisper")
        model = whisper.load_model(args.model)
        result = model.transcribe(audio, language="zh")
        text = result.get("text", "")
        engine = "openai-whisper"

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)

    for f in audio_files:
        try:
            os.remove(f)
        except OSError:
            pass

    print(f"已用 {engine} 写入文字稿：{args.out}（约 {len(text)} 字）")


if __name__ == "__main__":
    main()

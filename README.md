# video-insight-extractor

视频解析与结构化提炼技能包（Agent Skill）：输入视频链接或视频文件，提取可读内容（字幕 / 转写稿 / 页面元信息），整理为包含**核心观点、关键案例、可执行方法**的结构化 Markdown 文档。

## 功能特性

- **多平台**：B 站 / YouTube / 腾讯视频 / 抖音 / 本地视频文件
- **字幕优先**：yt-dlp 直接抓取字幕（最快最准）
- **无字幕自动转写**：下载音频 → Whisper 转写（faster-whisper 优先，回退 openai-whisper）
- **登录平台支持**：`--cookies` / `--cookies-from-browser` 传递登录态
- **固定输出模板**：核心观点 / 关键案例 / 可执行方法 / 适用场景与避坑
- **Agent Skill 友好**：包含 SKILL.md，可被 WorkBuddy、Codex 等智能体直接加载执行

## 快速开始

环境要求：Python 3.10+，Windows / Linux / macOS。

```bash
pip install yt-dlp faster-whisper imageio-ffmpeg

# 基本用法
python scripts/transcribe.py "<视频链接>"

# 需要登录的平台
python scripts/transcribe.py "<视频链接>" --cookies cookies.txt
python scripts/transcribe.py "<视频链接>" --cookies-from-browser edge
```

输出：`transcript.txt`（带时间戳转写稿）。

## 输出模板

```markdown
# {视频标题} · 内容提炼
## 一、核心观点    （3–7 条）
## 二、关键案例    （2–5 个：背景 → 做法 → 结果）
## 三、可执行方法  （编号步骤）
## 四、适用场景与避坑
```

## 抖音平台说明

抖音平台接口签名机制特殊，yt-dlp 的官方提取器对其不可用；解析抖音视频请使用配套技能
[douyin-video-analyzer](https://github.com/fubao885522-debug/douyin-video-analyzer)
（通过浏览器渲染获取播放地址，免登录）。

## 目录结构

```
video-insight-extractor/
├── SKILL.md                 # 技能定义（工作流与输出模板）
├── README.md
└── scripts/
    └── transcribe.py        # 下载音频 + Whisper 转写（支持 cookie 参数）
```

## 注意事项

- 内容必须忠实于视频，**不臆造**观点或案例；信息缺失时如实标注
- 尊重版权与平台条款，仅对用户有权处理的视频进行解析
- 转写结果由语音识别生成，可能存在误差，重要信息请以原视频为准

## License

MIT

---
name: video-insight-extractor
description: 当用户提供视频链接或视频文件，需要解析视频内容、提取核心观点、关键案例与可执行方法，并整理成结构化文档（核心观点、关键案例、可执行方法、适用场景与避坑）时使用。This skill should be used when a user shares a video URL/link or video file and wants its content extracted into a structured document (core viewpoints, key cases, actionable methods).
agent_created: true
---

# Video Insight Extractor · 视频解析与结构化提炼

## 目的

从用户提供的视频链接（或本地视频文件）中提取可读内容（字幕 / 转录稿 / 页面元信息），
经分析产出一份固定结构的 Markdown 文档，包含**核心观点、关键案例、可执行方法**，
并存入知识库或本地 Markdown 文件。

## 何时使用

- 用户发送视频链接（B 站 / YouTube / 腾讯视频 / 抖音 / 本地视频等），要求「解析」「提炼」「总结」「做笔记」「整理成文档」。
- 用户希望把视频里的干货沉淀为结构化笔记，便于反复查阅。

## 工作流

### 步骤 1 · 获取视频可读内容

> **平台反爬 / Cookie 提示**：抖音（douyin.com）等强反爬平台，yt-dlp 直连会报
> `Fresh cookies needed`（需要登录态）。解决方式（任选其一）：
> 1. **推荐·导出 cookies.txt**：在已登录的浏览器装扩展（如 "Get cookies.txt LOCALLY" 或 "Cookie-Editor"），
>    打开目标平台任意页 → 导出 Netscape 格式 `cookies.txt` → `yt-dlp --cookies cookies.txt "<链接>"`。
> 2. **换非 Chrome 浏览器**：Firefox/Edge 登录后 `--cookies-from-browser firefox`
>    （Chrome 在 Windows 上新版加密会导致 DPAPI 解密失败，不推荐）。
> 3. **最省事**：直接在手机 App「保存至相册」下载视频，走步骤 2 的本地转写，完全绕过 cookie。
> 注意：cookie 有有效期，登录态过期需重新获取；即便有 cookie，某些情况仍需配合 `--user-agent`。
> **抖音平台重要提醒**：yt-dlp 官方抖音提取器当前不可用（平台接口签名机制变更），
> 解析抖音视频请使用配套技能 `douyin-video-analyzer`（浏览器渲染获取直链，免登录）。

按以下顺序尝试，取最先成功的一种，不要臆造内容：

1. **抓取字幕**（优先，最快且最准）：对支持的平台用 `yt-dlp` 直接取字幕：
   ```bash
   yt-dlp --write-subs --sub-langs "zh-Hans,zh,en" --skip-download "<视频链接>"
   ```
2. **下载音频 + 转写**：若无字幕，用 `scripts/transcribe.py` 下载音频并调用 Whisper 转写：
   ```bash
   python scripts/transcribe.py "<视频链接>"
   # 需要登录的平台可带 cookie：
   python scripts/transcribe.py "<视频链接>" --cookies cookies.txt
   # 或直接读取浏览器登录态（Edge 示例；Chrome 在 Windows 新版加密下可能失败）：
   python scripts/transcribe.py "<视频链接>" --cookies-from-browser edge
   ```
   转写引擎优先 faster-whisper（`pip install faster-whisper`），未安装时回退 openai-whisper；
   ffmpeg 不在 PATH 时自动使用 imageio-ffmpeg 内置二进制。
3. **页面元信息兜底**：若无法下载，至少抓取标题、简介、章节，作为辅助上下文。
4. **人工回退**：若以上全部失败，请用户直接粘贴字幕 / 文稿，或提供已下载的视频 / 音频文件。
   明确告知当前限制，**不得编造**视频中不存在的观点或案例。

### 步骤 2 · 结构化提取

拿到文字稿后，严格按以下固定结构产出文档（Markdown）。
长视频先分段再提炼，避免截断导致遗漏。

```markdown
# {视频标题} · 内容提炼
> 来源：{视频链接}  ｜  提炼时间：{YYYY-MM-DD}

## 一、核心观点
- （3–7 条，每条一句话核心 + 一句简要解释）

## 二、关键案例
- **案例名**：背景 → 做法 → 结果（三段式，列 2–5 个）

## 三、可执行方法
- **方法名**：
  1. 具体步骤（编号列表，落到可操作动作）
  2. ...

## 四、适用场景与避坑
- 何时用 / 常见误区或注意事项
```

### 步骤 3 · 存入知识库

按可用情况选择落地位置：

- **ima 知识库（ima-mcp）已连接**：按当前环境的 ima 配置入库（本仓库不包含个人知识库 ID，
  请在实际环境中配置目标知识库与文件夹 ID）。
- **资料库连接器已连接**：写入对应空间的「资料」目录。
- **均未连接**：将文档保存为本地 Markdown，路径 `video-notes/{safe_title}.md`
  （`safe_title` 为标题的英文/拼音安全文件名），并告知用户如何导入知识库。

## 注意事项

- 内容必须忠实于视频，**不臆造**观点或案例；信息缺失时如实标注「（视频未明确提及）」。
- 中文输出为主，除非用户指定其他语言。
- 转写依赖 `yt-dlp` 与 whisper（优先 `faster-whisper`，回退 `openai-whisper`）；若环境缺失，`scripts/transcribe.py` 会给出安装提示。
- 尊重版权与平台条款，仅对用户有权处理的视频进行解析。

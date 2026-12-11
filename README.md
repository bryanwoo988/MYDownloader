# MYDownloader

A free, personal downloader for iPhone and Android. Share a link (or copy it), and the video or photos are saved to your phone.
免费的个人下载器：在 App 里按"分享"或复制链接，视频和照片就会存进手机。

**Setup guide / 设置指南：** [简体中文](GUIDE-zh.md) · [English](GUIDE-en.md)

## How it works / 原理

No server and no monthly fee: the download runs on your own phone.
不用服务器，也不用月费，下载直接在你的手机上进行。

```
iPhone:   Share / clipboard → Shortcut → a-Shell (yt-dlp, gallery-dl, ffmpeg) → Photos
Android:  Share → Termux (yt-dlp, gallery-dl, ffmpeg) → Pictures / Movies
```

Platforms / 平台：YouTube, Instagram, TikTok, Facebook, X, Reddit, Pinterest, LinkedIn, 小红书, Threads

## Files / 文件

| Path | What it is |
|---|---|
| `engine/mydl.py` | Download engine shared by iPhone and Android / 下载引擎（iPhone 和 Android 共用） |
| `android/setup-termux.sh` | One-line Android setup / Android 一键安装 |
| `GUIDE-zh.md`, `GUIDE-en.md` | Setup guides / 设置指南 |

## Engine commands / 引擎指令

```
python3 mydl/mydl.py "<link>"     download / 下载
python3 mydl/mydl.py test         self-check / 自我检查
pip install -U yt-dlp yt-dlp-ejs gallery-dl   update tools / 更新工具
python3 mydl/mydl.py update       update this script / 更新脚本
python3 mydl/mydl.py lang zh|en   notification language / 通知语言
```

For personal use only. Respect creators' copyright and each platform's terms.
只限个人使用，请尊重创作者的版权和各平台的条款。

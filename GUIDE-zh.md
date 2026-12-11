# MYDownloader 设置指南（简体中文）

[English version](GUIDE-en.md)

贴上链接或按"分享"，视频和照片就会直接存进相册。

- **iPhone**：a-Shell + 捷径（第 1–5 部分）
- **Android**：Termux（第 7 部分）

---

## iPhone

### 第 0 步：先确认 iOS 版本

打开 **设置 → 通用 → 关于本机 → iOS 版本**。

- **iOS 27 或以上**：照正常步骤做
- **iOS 26 或以下**：照正常步骤做，但第 3 部分要看 **"iOS 26 或以下"** 的说明

### 第 1 部分：安装 a-Shell（约 5 分钟）

1. 从 App Store 安装 **a-Shell**（不是 a-Shell mini）：
   https://apps.apple.com/app/a-shell/id1473805438
2. 打开 a-Shell，会看到一个黑色（或白色）的画面，这是"命令行"。
3. **一行一行**复制下面的指令，贴进 a-Shell，按键盘的 **Return（换行）**，等它跑完（出现 `$` 符号）再贴下一行：

```
pip install yt-dlp yt-dlp-ejs gallery-dl
```
```
pkg install ffmpeg
```
```
mkdir -p mydl
```
```
curl -L https://raw.githubusercontent.com/bryanwoo988/MYDownloader/main/engine/mydl.py -o mydl/mydl.py
```
```
python3 mydl/mydl.py setup
```

4. 最后一行会显示一份检查清单，例如：

```
✅ Python 3.13
✅ yt-dlp 2026.12.06
✅ gallery-dl 1.32.22
✅ ffmpeg: OK
⚠️ JavaScript (YouTube): 没有 / not found
✅ 设置完成！
```

- **yt-dlp、gallery-dl** 一定要是 ✅
- **ffmpeg** 是 ⚠️ 的话，还是可以用，但 Reddit 视频可能没有声音，YouTube 画质会比较低
- **JavaScript** 是 ⚠️ 的话，YouTube 可能会失败，其他平台没影响

### 第 2 部分：确认文件夹

1. 打开 iPhone 的 **文件（Files）** app
2. 进入 **我的 iPhone → a-Shell → mydl**
3. 应该会看到 **out**、**files** 两个文件夹和 `mydl.py`

看到了就可以继续。

### 第 3 部分：建立"MYDownloader"捷径（约 10 分钟）

打开 **捷径（Shortcuts）** app → 右上角 **＋** → 把捷径名字改为 **MYDownloader**。

依次加入以下动作。搜索动作时，中文或英文名字都可以。

| # | 动作 | 设置 |
|---|---|---|
| 1 | 点捷径名字旁的 **ⓘ（详细信息）**，打开 **在共享表单中显示（Show in Share Sheet）** | 捷径最上面会出现"接收…输入"。把 **"如果没有输入"** 改成 **获取剪贴板（Get Clipboard）** |
| 2 | **从输入中获取 URL**（Get URLs from Input） | 输入选 **捷径输入**（Shortcut Input） |
| 3 | **从列表中获取项目**（Get Item from List） | 选 **第一项**（First Item） |
| 4 | **文本**（Text） | 内容看下面 ⬇️ |
| 5 | **Execute Long Command**（a-Shell 的动作） | Command 选第 4 步的 **文本**；展开后把 **Continue After Error** 打开 |
| 6 | **获取文件夹的内容**（Get Contents of Folder） | 点"文件夹"，选 **我的 iPhone → a-Shell → mydl → out** |
| 7 | **显示通知**（Show Notification） | 内容选第 5 步的结果 **Execute Long Command** |
| 8 | **如果**（If） | 条件：**文件夹的内容 有任何值**（Contents of Folder · has any value） |
| 9 | ↳ **存储到相簿**（Save to Photo Album） | 输入：**文件夹的内容**；相簿：**最近项目**（Recents） |
| 10 | ↳ **删除文件**（Delete Files） | 输入：**文件夹的内容**；展开后把 **删除前确认**（Confirm Before Deleting）**关掉** |
| 11 | **结束如果**（End If） | 加"如果"时会自动出现 |

**第 4 步"文本"的内容**（两行）：

```
cd
python3 mydl/mydl.py "【从列表中获取的项目】"
```

`【从列表中获取的项目】` 不要直接打字。请在引号中间点一下，再从键盘上方的变量列选 **"列表中的项目"**（Item from List），它会变成一个蓝色的小方块。

**第 9、10 步**要放在"如果"和"否则"之间。"否则"（Otherwise）里面留空就好。

#### iOS 26 或以下

iOS 26 或以下的 a-Shell 没有 **Execute Long Command**，请改成这样：

- 第 4 步的文本改成**三行**：
  ```
  cd
  python3 mydl/mydl.py "【从列表中获取的项目】"
  open shortcuts://
  ```
- 第 5 步改用 **Execute Command**，并把 **"Open the app to execute the commands?"** 设为 **yes**
- 第 7 步的通知内容直接打字 **"MYDownloader 完成"**（旧版不会传回结果）

用的时候 a-Shell 会跳出来跑几秒，跑完自动回到捷径。

### 第 4 部分：第一次试用

1. 打开 Instagram 或 TikTok，找一个**公开**的视频
2. 按 **分享 → 复制链接**
3. 回到 **捷径** app，按一下 **MYDownloader**
4. 第一次会问一些权限（例如"允许访问 a-Shell 文件夹""允许存储到相簿"），全部按 **允许 / 始终允许**
5. 看到通知"✅ 已下载 1 个文件"，打开相册就会看到了 🎉

### 第 5 部分：日常用法

**方法 1：分享（最方便）**
在 Instagram、TikTok、YouTube 等 App 里按 **分享** → 往下滑 → 点 **MYDownloader**

> 如果分享菜单里找不到，请在分享菜单最下面按 **编辑操作**，把 MYDownloader 加进"个人收藏"。

**方法 2：复制链接后执行捷径**
复制链接 → 打开捷径 app 点 MYDownloader，或者把它加到主画面（捷径 → ⓘ → 添加到主屏幕）

**方法 3：敲两下手机背面（推荐）**
设置 → 辅助功能 → 触控 → **轻点背面** → 轻点两下 → 选 **MYDownloader**
以后复制链接，敲两下手机背面就会开始下载。

### 第 6 部分：更新引擎（下载开始失败时）

各平台经常改版，下载突然坏掉的话，通常更新一下就好。

再建一个捷径，名字叫 **MYDL 更新**：

1. **文本**：
   ```
   cd
   pip install -U -q yt-dlp yt-dlp-ejs gallery-dl
   python3 mydl/mydl.py update
   ```
2. **Execute Long Command**：Command 选上面的 **文本**，把 **Continue After Error** 打开（iOS 26 或以下：用 Execute Command，文本最后再加一行 `open shortcuts://`）
3. **显示通知**：内容选 **Execute Long Command** 的结果

建议**每个月**按一次，或者下载失败时按一次。

---

## 7. Android（Termux）

1. 从 **F-Droid** 安装 Termux（**不要**从 Google Play 装，那个版本太旧）：
   https://f-droid.org/packages/com.termux/
2. 打开 Termux，贴上这一行，按 Enter：
   ```
   curl -L https://raw.githubusercontent.com/bryanwoo988/MYDownloader/main/android/setup-termux.sh | bash
   ```
3. 弹出存储权限时按 **允许**。等它跑完（大约 3–5 分钟）。
4. 使用方法：在任何 App 按 **分享** → 选 **Termux** → 自动下载
5. 文件位置：
   - 照片：`Pictures/MYDownloader`
   - 视频：`Movies/MYDownloader`
   - Google 相册会在"设备中的相册"里显示它们
6. 更新引擎：打开 Termux，输入 `pip install -U yt-dlp yt-dlp-ejs gallery-dl && python ~/mydl/mydl.py update`

---

## 8. Instagram / Facebook 需要登录时（cookies.txt）

如果出现"这个内容需要登录"，就要给它一个**登录凭证文件**（cookies.txt）。

> ⚠️ **请用小号**，不要用主帐号。平台可能会封锁"自动下载"的帐号。
> ⚠️ cookies.txt 等于你的登录密码，**不要分享给任何人**，也**不要上传到 GitHub**。

需要一台电脑（朋友的也可以，只需要做一次，通常可以用好几个月）：

1. 在电脑的 Chrome 或 Edge 安装扩展程序 **"Get cookies.txt LOCALLY"**
2. 用小号登录 instagram.com
3. 点扩展程序图标 → **Export**，得到一个 `.txt` 文件
4. 用 AirDrop、电邮或 iCloud 传到 iPhone
5. 在 **文件** app 里，把它改名为 **cookies.txt**，放进 **我的 iPhone → a-Shell → mydl**
   （Android：放进 Termux 的 `~/mydl/`）

需要多个网站（例如 Instagram + Facebook）时，各导出一次，然后在 a-Shell 里合并：

```
cat instagram.txt facebook.txt > mydl/cookies.txt
```

---

## 9. 各平台支持情况

| 平台 | 视频 | 照片 | 备注 |
|---|---|---|---|
| YouTube（Shorts / 视频） | ✅ | — | 失败时先"更新引擎" |
| Instagram（Reels / 帖子） | ✅ | ✅ 包括多图帖子 | 很多内容要 cookies.txt |
| TikTok | ✅ | ✅ 图文帖子 | |
| Facebook | ✅ | ⚠️ 只能下载第一张 | 部分内容要 cookies.txt |
| X (Twitter) | ✅ | ✅ | |
| Reddit | ✅ | ✅ 包括多图帖子 | 视频要有 ffmpeg 才有声音 |
| Pinterest | ✅ | ✅ | |
| LinkedIn | ✅ | ✅ | 只支持公开帖子 |
| 小红书 | ✅ | ⚠️ 可能只有封面 | 比较不稳定 |
| Threads | ⚠️ | ⚠️ 只能下载第一张 | 比较不稳定 |

一个帖子最多下载 30 个文件。

---

## 10. 常见问题

**通知说"下载失败"**
- 先按"MYDL 更新"，再试一次
- 打开 **文件 → 我的 iPhone → a-Shell → mydl → log.txt** 可以看到详细错误。截图给我，我帮你看

**通知说"需要登录"**
→ 看第 8 部分

**捷径执行到 a-Shell 那一步就停了，或者说找不到动作**
→ 先打开一次 a-Shell app，再回去执行捷径。还是不行的话，看第 3 部分的"iOS 26 或以下"做法

**下载成功，但相册里没有**
→ 设置 → 隐私与安全性 → 照片 → 捷径 → 选 **完全访问**

**音频或其他格式的文件在哪里？**
→ 相册放不进的文件会在 **a-Shell → mydl → files**

**通知想改成英文**
→ 在 a-Shell 输入 `python3 mydl/mydl.py lang en`（改回中文：`lang zh`）

**检查一下引擎是否正常**
→ 在 a-Shell 输入 `python3 mydl/mydl.py test`

---

只限个人使用：请尊重创作者的版权，不要重新上传或商业使用下载的内容。

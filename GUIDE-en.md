# MYDownloader Setup Guide (English)

[中文版](GUIDE-zh.md)

Paste a link or tap Share, and the video or photos go straight to your Photos.

- **iPhone**: a-Shell + Shortcuts (Parts 1–6)
- **Android**: Termux (Part 7)

---

## iPhone

### Step 0: Check your iOS version

Open **Settings → General → About → iOS Version**.

- **iOS 27 or later**: follow the normal steps
- **iOS 26 or earlier**: follow the normal steps, but read **"iOS 26 or earlier"** in Part 3

### Part 1: Install a-Shell (about 5 minutes)

1. Install **a-Shell** (not a-Shell mini) from the App Store:
   https://apps.apple.com/app/a-shell/id1473805438
2. Open a-Shell. You'll see a plain text screen: this is a command line.
3. Copy the commands below **one line at a time**, paste each into a-Shell, tap **Return**, and wait for it to finish (the `$` prompt comes back) before pasting the next one:

```
pip install yt-dlp yt-dlp-ejs gallery-dl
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

4. The last command prints a checklist like this:

```
✅ Python 3.13
✅ yt-dlp 2026.12.06
✅ gallery-dl 1.32.22
✅ ffmpeg: OK
⚠️ JavaScript (YouTube): 没有 / not found
✅ Setup complete!
```

- **yt-dlp** and **gallery-dl** must show ✅
- If **ffmpeg** shows ⚠️, it still works, but Reddit videos may have no sound and YouTube quality will be lower
- If **JavaScript** shows ⚠️, YouTube may fail. Other platforms aren't affected

### Part 2: Check the folder

1. Open the **Files** app
2. Go to **On My iPhone → a-Shell → mydl**
3. You should see the folders **out** and **files**, plus `mydl.py`

### Part 3: Build the "MYDownloader" shortcut (about 10 minutes)

Open **Shortcuts** → **＋** at the top right → rename the shortcut to **MYDownloader**.

Add these actions in order:

| # | Action | Settings |
|---|---|---|
| 1 | Tap **ⓘ (Details)** and turn on **Show in Share Sheet** | A "Receive … input" block appears at the top. Set **If there's no input** to **Get Clipboard** |
| 2 | **Get URLs from Input** | Input: **Shortcut Input** |
| 3 | **Get Item from List** | **First Item** |
| 4 | **Text** | See below ⬇️ |
| 5 | **Execute Long Command** (a-Shell) | Command: the **Text** from step 4. Expand it and turn on **Continue After Error** |
| 6 | **Get Contents of Folder** | Tap "Folder" and pick **On My iPhone → a-Shell → mydl → out** |
| 7 | **Show Notification** | Body: the result of **Execute Long Command** |
| 8 | **If** | Condition: **Contents of Folder · has any value** |
| 9 | ↳ **Save to Photo Album** | Input: **Contents of Folder**; album: **Recents** |
| 10 | **End If** | Added automatically with "If" |

**Text for step 4** (two lines):

```
cd
python3 mydl/mydl.py "[Item from List]"
```

Don't type `[Item from List]`. Tap between the quotes and pick the **Item from List** variable from the bar above the keyboard; it shows up as a small blue chip.

Step 9 goes between **If** and **Otherwise**. Leave **Otherwise** empty.

No "Delete Files" step is needed: the engine empties the out folder at the start of the next download. (iOS always asks before a shortcut deletes another app's files, so the engine does it instead.)

#### iOS 26 or earlier

a-Shell on iOS 26 or earlier has no **Execute Long Command**. Change these steps:

- Step 4 text becomes **three** lines:
  ```
  cd
  python3 mydl/mydl.py "[Item from List]"
  open shortcuts://
  ```
- Step 5: use **Execute Command** and set **"Open the app to execute the commands?"** to **yes**
- Step 7: type the notification text yourself, e.g. **"MYDownloader done"** (older versions don't return a result)

a-Shell will pop up for a few seconds, then jump back to Shortcuts.

### Part 4: First test

1. In Instagram or TikTok, find a **public** video
2. **Share → Copy Link**
3. Open **Shortcuts** and tap **MYDownloader**
4. The first time, iOS asks for permissions (a-Shell folder, Photos). Tap **Allow / Always Allow**
5. You'll see "✅ Downloaded 1 file(s)". Check Photos 🎉

### Part 5: Everyday use

**Option 1: Share (easiest)**
In Instagram, TikTok, YouTube or any other app: **Share** → scroll down → **MYDownloader**

> Not in the share menu? Tap **Edit Actions** at the bottom of the share menu and add MYDownloader to Favorites.

**Option 2: Copy the link, then run the shortcut**
From the Shortcuts app, or add it to your Home Screen (Shortcuts → ⓘ → Add to Home Screen).

**Option 3: Double-tap the back of your phone (recommended)**
Settings → Accessibility → Touch → **Back Tap** → Double Tap → **MYDownloader**
Copy a link, double-tap the back of the phone, and it downloads.

### Part 6: Update the engine (when downloads start failing)

Platforms change often. When downloads suddenly break, an update usually fixes it.

Make another shortcut called **MYDL Update**:

1. **Text**:
   ```
   cd
   pip install -U -q yt-dlp yt-dlp-ejs gallery-dl
   python3 mydl/mydl.py update
   ```
2. **Execute Long Command**: Command = the **Text** above, and turn on **Continue After Error** (iOS 26 or earlier: use Execute Command and add `open shortcuts://` as the last line)
3. **Show Notification**: the result of **Execute Long Command**

Run it **once a month**, or whenever a download fails.

---

## 7. Android (Termux)

1. Install Termux from **F-Droid** (**not** Google Play: that version is outdated):
   https://f-droid.org/packages/com.termux/
2. Open Termux, paste this line and press Enter:
   ```
   curl -L https://raw.githubusercontent.com/bryanwoo988/MYDownloader/main/android/setup-termux.sh | bash
   ```
3. Tap **Allow** when it asks for storage access. Wait until it finishes (3–5 minutes).
4. To download: tap **Share** in any app → **Termux**
5. Where files go:
   - Photos: `Pictures/MYDownloader`
   - Videos: `Movies/MYDownloader`
   - Google Photos shows them under "Photos on device"
6. To update: open Termux and run `pip install -U yt-dlp yt-dlp-ejs gallery-dl && python ~/mydl/mydl.py update`

---

## 8. When Instagram / Facebook need a login (cookies.txt)

If you see "This content needs a login", give MYDownloader a login file (cookies.txt).

> ⚠️ **Use a secondary account**, not your main one. Platforms may block accounts used for automated downloads.
> ⚠️ cookies.txt works like your password. **Never share it** and **never upload it to GitHub**.

You need a computer once (a friend's is fine). The file usually keeps working for months.

1. In Chrome or Edge on the computer, install the extension **"Get cookies.txt LOCALLY"**
2. Log in to instagram.com with the secondary account
3. Click the extension icon → **Export** to get a `.txt` file
4. Send it to your iPhone (AirDrop, email or iCloud)
5. In the **Files** app, rename it to **cookies.txt** and move it to **On My iPhone → a-Shell → mydl**
   (Android: put it in Termux's `~/mydl/`)

For several sites (for example Instagram + Facebook), export each one, then combine them in a-Shell:

```
cat instagram.txt facebook.txt > mydl/cookies.txt
```

---

## 9. Platform support

| Platform | Video | Photos | Notes |
|---|---|---|---|
| YouTube (Shorts / videos) | ✅ | — | If it fails, run "Update engine" first |
| Instagram (Reels / posts) | ✅ | ✅ incl. multi-photo posts | Often needs cookies.txt |
| TikTok | ✅ | ✅ photo posts | |
| Facebook | ✅ | ⚠️ first photo only | Some content needs cookies.txt |
| X (Twitter) | ✅ | ✅ | |
| Reddit | ✅ | ✅ incl. galleries | Video sound needs ffmpeg |
| Pinterest | ✅ | ✅ | |
| LinkedIn | ✅ | ✅ | Public posts only |
| Xiaohongshu (RED) | ✅ | ⚠️ may be cover only | Less reliable |
| Threads | ⚠️ | ⚠️ first photo only | Less reliable |

Up to 30 files per post.

---

## 10. Troubleshooting

**"Download failed"**
- Run "MYDL Update", then try again
- For the full error, open **Files → On My iPhone → a-Shell → mydl → log.txt**

**"This content needs a login"**
→ See Part 8

**The shortcut stops at the a-Shell step, or can't find the action**
→ Open the a-Shell app once, then run the shortcut again. If it still fails, use the "iOS 26 or earlier" steps in Part 3

**It says downloaded, but nothing is in Photos**
→ Settings → Privacy & Security → Photos → Shortcuts → **Full Access**

**Where are audio and other files?**
→ Files that Photos can't take go to **a-Shell → mydl → files**

**Change notifications to Chinese / English**
→ In a-Shell: `python3 mydl/mydl.py lang zh` or `python3 mydl/mydl.py lang en`

**Check that the engine is OK**
→ In a-Shell: `python3 mydl/mydl.py test`

---

Personal use only: respect creators' copyright, and don't re-upload or commercially use downloaded content.

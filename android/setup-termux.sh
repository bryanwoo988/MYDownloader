#!/data/data/com.termux/files/usr/bin/bash
# MYDownloader - Android (Termux) setup
#   curl -L https://raw.githubusercontent.com/bryanwoo988/MYDownloader/main/android/setup-termux.sh | bash
set -e
RAW="https://raw.githubusercontent.com/bryanwoo988/MYDownloader/main"

echo "== 1/4 存储权限 / Storage permission =="
if [ ! -d "$HOME/storage" ]; then
  termux-setup-storage || true
  echo "请在弹出的窗口按“允许”。/ Tap \"Allow\" in the pop-up."
  sleep 5
fi

echo "== 2/4 安装工具 / Installing tools (python, ffmpeg, nodejs) =="
pkg update -y
pkg install -y python ffmpeg nodejs-lts python-pillow curl

echo "== 3/4 安装下载引擎 / Installing download engine =="
pip install -U yt-dlp yt-dlp-ejs gallery-dl

echo "== 4/4 安装 MYDownloader =="
mkdir -p "$HOME/mydl" "$HOME/bin"
curl -fsSL "$RAW/engine/mydl.py" -o "$HOME/mydl/mydl.py"

# Termux runs ~/bin/termux-url-opener when you share a link to Termux.
cat > "$HOME/bin/termux-url-opener" <<'EOF'
#!/data/data/com.termux/files/usr/bin/bash
echo "⬇️  $1"
python "$HOME/mydl/mydl.py" "$1"
echo
read -n 1 -s -r -p "按任意键关闭 / Press any key to close"
EOF
chmod +x "$HOME/bin/termux-url-opener"

python "$HOME/mydl/mydl.py" setup
echo
echo "现在在 App 里按“分享”→ 选 Termux 就可以下载了。"
echo "Now tap Share in any app and choose Termux to download."

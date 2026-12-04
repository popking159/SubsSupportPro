#!/bin/sh

PLUGIN_NAME="SubsSupportPro"
PLUGIN_PATH="/usr/lib/enigma2/python/Plugins/Extensions/SubsSupportPro"
TAR_URL="https://github.com/popking159/SubsSupportPro/raw/refs/heads/main/main.tar.gz"

echo "========================================================="
echo " Installing $PLUGIN_NAME and required dependencies..."
echo "========================================================="

# 1. Install Dependencies (DreamOS / Merlin vs OpenSource Py2/Py3)
if [ -f /var/lib/dpkg/status ] && command -v apt-get >/dev/null 2>&1; then
    echo "[*] Detected DreamOS / Merlin (apt-get)"
    apt-get update
    for pkg in \
        python-codecs python-compression python-core python-difflib \
        python-json python-requests python-six python-twisted-web \
        python-xmlrpc python-beautifulsoup4 ffmpeg
    do
        apt-get install -y "$pkg" >/dev/null 2>&1 || true
    done
    # Fallback if feed only provides meta-package python-twisted
    if ! dpkg -s python-twisted-web >/dev/null 2>&1; then
        apt-get install -y python-twisted >/dev/null 2>&1 || true
    fi
elif command -v opkg >/dev/null 2>&1; then
    echo "[*] Detected OpenSource Enigma2 (opkg)"
    opkg update
    if python3 --version >/dev/null 2>&1; then
        PY_PREFIX="python3"
    else
        PY_PREFIX="python"
    fi
    for mod in codecs compression core difflib json requests six twisted-web xmlrpc beautifulsoup4; do
        opkg install "${PY_PREFIX}-${mod}" >/dev/null 2>&1 || true
    done
    for extra in unrar ffmpeg; do
        opkg install "$extra" >/dev/null 2>&1 || true
    done
else
    echo "[!] Unsupported package manager (no apt-get or opkg found)."
fi

# 2. Download main.tar.gz
cd /tmp || exit 1
rm -rf /tmp/main.tar.gz /tmp/main /tmp/usr /tmp/SubsSupportPro* >/dev/null 2>&1

echo "[*] Downloading $PLUGIN_NAME archive..."
wget --no-check-certificate -qO /tmp/main.tar.gz "$TAR_URL"

if [ ! -s /tmp/main.tar.gz ]; then
    echo "[!] Failed to download $TAR_URL"
    rm -f /tmp/main.tar.gz
    exit 1
fi

# 3. Remove previous installation and extract
rm -rf "$PLUGIN_PATH" >/dev/null 2>&1
tar -xzf /tmp/main.tar.gz -C /tmp

if [ -d /tmp/main/usr ]; then
    cp -rf /tmp/main/usr /
elif [ -d /tmp/usr ]; then
    cp -rf /tmp/usr /
elif [ -d /tmp/SubsSupportPro ]; then
    mkdir -p "$(dirname "$PLUGIN_PATH")"
    cp -rf /tmp/SubsSupportPro "$PLUGIN_PATH"
fi

# Clean any stale bytecode and temp files
find "$PLUGIN_PATH" -name "*.py[co]" -delete >/dev/null 2>&1
find "$PLUGIN_PATH" -name "__pycache__" -type d -exec rm -rf {} + >/dev/null 2>&1
rm -rf /tmp/main.tar.gz /tmp/main /tmp/usr /tmp/SubsSupportPro* >/dev/null 2>&1
sync

# 4. Verify & Restart Enigma2
if [ ! -d "$PLUGIN_PATH" ]; then
    echo "[!] Installation failed: $PLUGIN_PATH not found."
    exit 1
fi

echo "========================================================="
echo " $PLUGIN_NAME installed successfully!"
echo " Restarting Enigma2 UI..."
echo "========================================================="
sleep 2
if command -v systemctl >/dev/null 2>&1; then
    systemctl restart enigma2
else
    killall -9 enigma2 >/dev/null 2>&1
fi
exit 0

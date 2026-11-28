#!/bin/sh
set -eu
cd "$(dirname "$0")"
APP="${1:-dist/tclrootN.app}"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp app.py tclroot.py "$APP/Contents/Resources/"
cat > "$APP/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>tclrootN</string>
<key>CFBundleDisplayName</key><string>tclrootN</string>
<key>CFBundleIdentifier</key><string>se.tclrootn.mac</string>
<key>CFBundleVersion</key><string>0.2.0</string>
<key>CFBundleShortVersionString</key><string>0.2.0</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleExecutable</key><string>tclrootN</string>
<key>LSMinimumSystemVersion</key><string>11.0</string>
</dict></plist>
PLIST
cat > "$APP/Contents/MacOS/tclrootN" <<'SH'
#!/bin/sh
set -eu
RESOURCES="$(cd "$(dirname "$0")/../Resources" && pwd)"
PYTHON="/Library/Frameworks/Python.framework/Versions/Current/bin/python3"
if [ ! -x "$PYTHON" ]; then
  osascript -e 'display alert "Installera Python från python.org" message "tclrootN behöver Python 3 med Tkinter. Installera macOS-versionen från python.org och öppna appen igen."' 2>/dev/null || true
  exit 1
fi
cd "$RESOURCES"
exec "$PYTHON" app.py
SH
chmod +x "$APP/Contents/MacOS/tclrootN"
echo "Built $APP"

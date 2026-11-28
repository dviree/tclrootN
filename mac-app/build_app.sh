#!/usr/bin/env bash
# Bygger ett enkelt macOS .app-paket runt app.py.
# Kräver inget extra – använder systemets python3. Kör på macOS.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$HERE/dist/TCL Root Helper.app"
MACOS="$APP/Contents/MacOS"
RES="$APP/Contents/Resources"

rm -rf "$APP"
mkdir -p "$MACOS" "$RES"

# Kopiera källkoden in i bundeln.
cp -R "$HERE/tclroot" "$RES/tclroot"
cp "$HERE/app.py" "$RES/app.py"

# Startskript.
cat > "$MACOS/tclroot" <<'LAUNCH'
#!/bin/bash
DIR="$(cd "$(dirname "$0")/../Resources" && pwd)"
exec /usr/bin/env python3 "$DIR/app.py"
LAUNCH
chmod +x "$MACOS/tclroot"

# Info.plist.
cat > "$APP/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
 "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key><string>TCL Root Helper</string>
  <key>CFBundleDisplayName</key><string>TCL Root Helper</string>
  <key>CFBundleIdentifier</key><string>dev.tclrootn.helper</string>
  <key>CFBundleVersion</key><string>0.1.0</string>
  <key>CFBundleShortVersionString</key><string>0.1.0</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleExecutable</key><string>tclroot</string>
  <key>LSMinimumSystemVersion</key><string>11.0</string>
  <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
PLIST

echo "Byggt: $APP"
echo "Starta med: open '$APP'"

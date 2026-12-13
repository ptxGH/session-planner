#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
app="$PWD/dist/Session Planner.app"
resources="$app/Contents/Resources"
mkdir -p "$resources" "$app/Contents/MacOS"
python3 -m PyInstaller --clean --noconfirm --paths vendor --add-data 'index.html:.' \
    --name SessionPlanner --distpath dist/backend --workpath dist/work --specpath . planner.py
rsync -a --delete dist/backend/SessionPlanner/ "$resources/engine/"
cp vendor/*-LICENSE README.md "$resources/"
python3 - <<'PY'
import os, shutil, plistlib
from pathlib import Path
contents = Path('dist/Session Planner.app/Contents')
shutil.copy(Path(os.__file__).parent / 'LICENSE.txt', contents / 'Resources/Python-LICENSE.txt')
info = dict(CFBundleExecutable='Planner', CFBundleName='Session Planner',
            CFBundleIdentifier='io.github.ptxgh.session-planner', CFBundlePackageType='APPL',
            CFBundleShortVersionString='1.2.0', CFBundleVersion='2', CFBundleIconFile='Planner',
            NSHighResolutionCapable=True, NSAppTransportSecurity={'NSAllowsLocalNetworking':True})
(contents / 'Info.plist').write_bytes(plistlib.dumps(info))
PY
swiftc -O macos/main.swift -o "$app/Contents/MacOS/Planner"
swift macos/icon.swift
iconutil -c icns dist/Planner.iconset -o "$resources/Planner.icns"
codesign --force --deep --sign - "$app"
codesign --verify --deep --strict "$app"
arch=$(uname -m)
ditto -c -k --keepParent "$app" "dist/SessionPlanner-macOS-${arch/x86_64/x64}.zip"

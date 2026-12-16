$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$src = Join-Path $root 'build-mtkclient-source'
$dest = Join-Path $root 'bundled_tools/mtkclient'
$tag = 'v2.1.4.1'
function Assert-Exit { if ($LASTEXITCODE -ne 0) { throw "External command failed: $LASTEXITCODE" } }
if (Test-Path $src) { Remove-Item -Recurse -Force $src }
New-Item -ItemType Directory -Force $dest | Out-Null
git clone --depth 1 --branch $tag https://github.com/bkerler/mtkclient.git $src
Assert-Exit
python -m pip install pyinstaller pyusb pycryptodome pycryptodomex colorama pyside6 pyserial fusepy keystone-engine capstone unicorn
Assert-Exit
Push-Location $src
try {
    python -m PyInstaller --noconfirm --clean --onefile --console --noupx --python-option u --name mtkclient --distpath "$dest" --paths . --collect-data mtkclient --add-data "mtkclient/Windows;." --add-data "mtkclient/payloads;mtkclient/payloads" --add-data "mtkclient/Loader;mtkclient/Loader" --add-data "mtkclient/Library/Filesystem/bin;mtkclient/Library/Filesystem/bin" --hidden-import usb.backend.libusb1 --hidden-import usb.backend.libusb0 mtk.py
    Assert-Exit
    Copy-Item (Join-Path $root 'mtk_gui_launcher.py') .
    python -m PyInstaller --noconfirm --clean --onefile --console --noupx --python-option u --name mtk_gui --distpath "$dest" --paths . --collect-data mtkclient --add-data "mtkclient/Windows;." --add-data "mtkclient/payloads;mtkclient/payloads" --add-data "mtkclient/Loader;mtkclient/Loader" --add-data "mtkclient/Library/Filesystem/bin;mtkclient/Library/Filesystem/bin" --hidden-import usb.backend.libusb1 --hidden-import usb.backend.libusb0 mtk_gui_launcher.py
    Assert-Exit
    Copy-Item LICENSE (Join-Path $dest 'LICENSE.txt')
    git rev-parse HEAD | Set-Content (Join-Path $dest 'COMMIT.txt')
    Assert-Exit
    New-Item -ItemType Directory -Force (Join-Path $root 'dist') | Out-Null
    $archive = Join-Path $root 'dist/MTKClient-source.zip'
    git archive --format=zip "--output=$archive" HEAD
    Assert-Exit
} finally { Pop-Location }
& (Join-Path $dest 'mtkclient.exe') --help
Assert-Exit

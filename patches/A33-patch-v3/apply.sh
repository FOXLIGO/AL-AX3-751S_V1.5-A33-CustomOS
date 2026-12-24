#!/usr/bin/env bash
set -e
PATCH_DIR="$(cd "$(dirname "$0")" && pwd)"
SNAP_DIR="$(cd "$PATCH_DIR/../../snapshots/v3" && pwd)"

adb root
adb wait-for-device
adb remount

mkdir -p "$SNAP_DIR"
for app in DownloadProviderUi CertInstaller KeyChain; do
    if [ ! -d "$SNAP_DIR/$app" ]; then
        adb pull "/system/app/$app" "$SNAP_DIR/$app"
    fi
done

adb shell "rm -rf /system/app/DownloadProviderUi /system/app/CertInstaller /system/app/KeyChain && sync"
echo "[A33-patch-v3] Removed DownloadProviderUi, CertInstaller, KeyChain. Reboot tablet."

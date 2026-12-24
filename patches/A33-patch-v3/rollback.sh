#!/usr/bin/env bash
set -e
PATCH_DIR="$(cd "$(dirname "$0")" && pwd)"
SNAP_DIR="$(cd "$PATCH_DIR/../../snapshots/v3" && pwd)"

adb root
adb wait-for-device
adb remount

for app in DownloadProviderUi CertInstaller KeyChain; do
    adb push "$SNAP_DIR/$app" "/system/app/$app"
    adb shell "chown -R root:root /system/app/$app && chmod 755 /system/app/$app && chmod 644 /system/app/$app/*.apk"
done
adb shell "sync"
echo "[A33-patch-v3] Restored DownloadProviderUi, CertInstaller, KeyChain. Reboot tablet."

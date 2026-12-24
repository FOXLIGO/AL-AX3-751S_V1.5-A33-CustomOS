#!/usr/bin/env bash
set -e
PATCH_DIR="$(cd "$(dirname "$0")" && pwd)"
SNAP_DIR="$(cd "$PATCH_DIR/../../snapshots/v4" && pwd)"

adb root
adb wait-for-device
adb remount

for f in android.hardware.camera.xml android.hardware.camera.front.xml android.hardware.location.xml com.android.location.provider.xml android.hardware.wifi.direct.xml android.hardware.wifi.xml android.software.sip.voip.xml; do
    adb push "$SNAP_DIR/$f" "/system/etc/permissions/$f"
    adb shell "chown root:root /system/etc/permissions/$f && chmod 644 /system/etc/permissions/$f"
done
adb shell "sync"
echo "[A33-patch-v4] Restored 7 permission XMLs. Reboot tablet."

#!/usr/bin/env bash
set -e
PATCH_DIR="$(cd "$(dirname "$0")" && pwd)"
SNAP_DIR="$(cd "$PATCH_DIR/../../snapshots/v4" && pwd)"

adb root
adb wait-for-device
adb remount

mkdir -p "$SNAP_DIR"
XMLS=(
  android.hardware.camera.xml
  android.hardware.camera.front.xml
  android.hardware.location.xml
  com.android.location.provider.xml
  android.hardware.wifi.direct.xml
  android.hardware.wifi.xml
  android.software.sip.voip.xml
)

for f in "${XMLS[@]}"; do
    if [ ! -f "$SNAP_DIR/$f" ]; then
        adb pull "/system/etc/permissions/$f" "$SNAP_DIR/$f"
    fi
done

adb shell "svc wifi disable; rm -f /system/etc/permissions/android.hardware.camera.xml /system/etc/permissions/android.hardware.camera.front.xml /system/etc/permissions/android.hardware.location.xml /system/etc/permissions/com.android.location.provider.xml /system/etc/permissions/android.hardware.wifi.direct.xml /system/etc/permissions/android.hardware.wifi.xml /system/etc/permissions/android.software.sip.voip.xml && sync"
echo "[A33-patch-v4] Removed 7 unused hardware permission XMLs and disabled Wi-Fi. Reboot tablet."

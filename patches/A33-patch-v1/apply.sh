#!/usr/bin/env bash
set -e
PATCH_DIR="$(cd "$(dirname "$0")" && pwd)"
SNAP_DIR="$(cd "$PATCH_DIR/../../snapshots/v1" && pwd)"

echo "[A33-patch-v1] Checking ADB root..."
adb root
adb wait-for-device
adb remount

if [ ! -f "$SNAP_DIR/build.prop" ]; then
    mkdir -p "$SNAP_DIR"
    adb pull /system/build.prop "$SNAP_DIR/build.prop"
    echo "[A33-patch-v1] Backed up original build.prop to $SNAP_DIR/build.prop"
fi

echo "[A33-patch-v1] Pushing patched build.prop..."
adb push "$PATCH_DIR/build.prop" /system/build.prop
adb shell "chown root:root /system/build.prop && chmod 644 /system/build.prop && sync"

echo "[A33-patch-v1] Testing live ZRAM resize to 256 MB..."
adb push "$PATCH_DIR/zram_test.sh" /data/local/tmp/zram_test.sh
adb shell "chmod 755 /data/local/tmp/zram_test.sh && /system/bin/sh /data/local/tmp/zram_test.sh"

echo "[A33-patch-v1] Done. Reboot tablet to apply build.prop changes."

#!/usr/bin/env bash
set -e
PATCH_DIR="$(cd "$(dirname "$0")" && pwd)"
SNAP_DIR="$(cd "$PATCH_DIR/../../snapshots/v1" && pwd)"

if [ ! -f "$SNAP_DIR/build.prop" ]; then
    echo "ERROR: Missing backup $SNAP_DIR/build.prop"
    exit 1
fi

adb root
adb wait-for-device
adb remount
adb push "$SNAP_DIR/build.prop" /system/build.prop
adb shell "chown root:root /system/build.prop && chmod 644 /system/build.prop && sync"
echo "[A33-patch-v1] Rollback complete. Reboot tablet to restore original build.prop."

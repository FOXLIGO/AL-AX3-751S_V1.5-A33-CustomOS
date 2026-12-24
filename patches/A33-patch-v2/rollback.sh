#!/usr/bin/env bash
set -e
adb root
adb wait-for-device
echo "[A33-patch-v2] Restoring animations to 1.0x..."
adb shell "settings put global window_animation_scale 1.0; settings put global transition_animation_scale 1.0; settings put global animator_duration_scale 1.0"
echo "[A33-patch-v2] Restoring swappiness to 100..."
adb shell "echo 100 > /proc/sys/vm/swappiness"
echo "[A33-patch-v2] Rollback complete. Reboot to restore default ZRAM/logger services."

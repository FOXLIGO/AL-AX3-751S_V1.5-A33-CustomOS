#!/usr/bin/env bash
set -e
echo "[A33-patch-v2] Checking ADB root..."
adb root
adb wait-for-device

echo "[A33-patch-v2] Setting animations to 0.5x..."
adb shell "settings put global window_animation_scale 0.5; settings put global transition_animation_scale 0.5; settings put global animator_duration_scale 0.5"

echo "[A33-patch-v2] Stopping logger services live..."
adb shell "stop logger_kernel; stop logger_android; stop logger_service; stop logger_private" || true

echo "[A33-patch-v2] Setting live ZRAM 256 MB and swappiness=60..."
adb shell "swapoff /dev/block/zram0; echo 1 > /sys/block/zram0/reset; echo 268435456 > /sys/block/zram0/disksize; mkswap /dev/block/zram0; swapon /dev/block/zram0; echo 60 > /proc/sys/vm/swappiness"

echo "[A33-patch-v2] Done!"

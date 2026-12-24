#!/sbin/busybox sh

# --- A33 CUSTOM OS CLEAN INIT (DEBUG BUILD) ---
# 1. Disable IPv6 (helps ESP8089 stability when Wi-Fi is used)
echo 1 > /proc/sys/net/ipv6/conf/wlan0/disable_ipv6 2>/dev/null
echo 1 > /proc/sys/net/ipv6/conf/all/disable_ipv6 2>/dev/null

# 2. Safe Linux VM tuning (no /cache/swapfile dd on Raw NAND!)
echo 16384 > /proc/sys/vm/min_free_kbytes
echo 10 > /proc/sys/vm/dirty_ratio
echo 5 > /proc/sys/vm/dirty_background_ratio
echo 50 > /proc/sys/vm/vfs_cache_pressure

# 3. Ensure Setup Wizard flags are set AFTER boot completes (fixes Home button)
(
    while [ "$(getprop sys.boot_completed)" != "1" ]; do
        sleep 2
    done
    settings put global device_provisioned 1
    settings put secure user_setup_complete 1
    settings put system haptic_feedback_enabled 0
    settings put global captive_portal_detection_enabled 0
    settings put global captive_portal_mode 0
    settings put global wifi_watchdog_on 0
) &

# --- DEFAULT ALLWINNER PREINSTALL SCRIPT ---
BUSYBOX="/sbin/busybox"

if [ ! -e /data/system.notfirstrun ]; then
    echo "do preinstall job"
    /system/bin/sh /system/bin/pm preinstall /system/preinstall
    /system/bin/sh /system/bin/pm preinstall /sdcard/preinstall
    $BUSYBOX touch /data/system.notfirstrun
    echo "preinstall ok"
else
    echo "do nothing"
fi

#!/system/bin/sh
echo "Before:"
cat /proc/swaps
echo "Resizing zram0 to 256 MB (268435456 bytes)..."
swapoff /dev/block/zram0
echo 1 > /sys/block/zram0/reset
echo 268435456 > /sys/block/zram0/disksize
mkswap /dev/block/zram0
swapon /dev/block/zram0
echo 80 > /proc/sys/vm/swappiness
echo "After:"
cat /proc/swaps
cat /proc/sys/vm/swappiness

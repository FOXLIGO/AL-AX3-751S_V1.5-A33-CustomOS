# Changelog — FOXY OS (`AL-AX3-751S_V1.5`, Allwinner A33)

## `v1.6-beast-final` — Golden Master Triple-Crown Build (2026-12-28)
- **Golden Master Image:** `FOXY-OS-V16-BEAST-FINAL.img` (`498,517,424 B` / `475.42 MB`, `IMAGEWTY`, `e2fsck -f -y rc=0`, SHA-256 `00c500c12dee34630f9a66de27277b296fa56a18c5da6628c94cd2a3755c6083`).
- **Permanent Triple-Crown OC (`boot_custom_v16_beast.fex`, SHA-256 `e8d595b2...`):**
  - **CPU:** `1440 MHz` safe daily boot max (`1536 MHz` unlocked in `sunxi-cpufreq.c` & `sunxi-cpu-budget-cooling.c`; `cooler0` lifted to `1536000`).
  - **GPU (Mali-400 MP2):** `504 MHz @ 1260 mV` auto-applied late after `sys.boot_completed=1` via stock ABI-matched `mali.ko` writable sysfs (zero binary patch, zero `EGL_BAD_ALLOC`).
  - **RAM (DDR3):** `552 MHz` (`1.713–1.721 GB/s`, `+14%` over stock `456 MHz`, `scaling_max_freq = 552000` synced).
  - **PMU:** `900 mA` runtime charging (`pmu_runtime_chgcur = 900`, `battery/ihold = 900000`).
- **Hardware Deep Sleep FIXED & Permanent:** Full Allwinner A33 (`sun8iw5p1`) `arch/arm/mach-sunxi/pm/` (SRAM `standby.code` / `resume1.code` `0x5AB6138C`) + `CONFIG_SCENELOCK=y`, ABI-safe debloat (`MEDIA_TUNER`, `PPP`, `USB_SERIAL`, `USB_USBNET` disabled).
- **Beast Performance Tuning (`sbin/a33_roomage.sh`, no Wi-Fi/TCP tweaks):** `[noop]` I/O + `read_ahead_kb = 256`, `swappiness = 100`, `dirty_background_ratio = 5`, `dirty_ratio = 15`, `0.25x` UI animations, `persist.sys.ui.hw = 1`.
- **Thermal Control App:** Updated `/app/ThermalControl/ThermalControl.apk` to **`v1.4.0`** (`80,375 B`, `0644`, `0:0`, SHA-256 `9e2aaaf5...`, no stale `oat`/`odex`).

## `v1.0.5` — Golden Build (2026-12-26)
- **Native Allwinner A33 TWRP (1024x600 Landscape):** Built & live-verified `twrp_a33_native_foxy.img` (`14.90 MB`, SHA-256 `f8f42f615109fad69666aed03dfc3566859f0c229f7858d62a70e4603ff8008f`) with full `gslX680` touch, stock kernel + 6/6 `.ko` modules (`gslX680`, `sw_device`, `lcd`, `disp`, `sunxi_keyboard`, `nand`), and exact `/dev/block/nand*` fstab map (`/cache` mount verified).
- **Offline Charging Overhaul (`boot_custom_v5.fex`):** Static double-buffered One UI `/sbin/foxy_charger` (zero blinking/tearing), `disp/attr/lcd=0` true backlight OFF power saving, `foxy_charger_no_sleep` deadlock fix, `foxy_no_deep_sleep`, and permanent `0666` permissions for `lcdbl` & `cpufreq/interactive/*`.
- **System Updates:** `ro.build.display.id=FOXY OS v1.0.5`, resource-only `SystemUI_foxy_v2_slim.apk` (paired with untouched stock `SystemUI.odex`), SimpleKeyboard `v5.37`, Thermal Control `v1.3.2`, `/system/xbin/foxy_display` (`4755`), rebuilt `sunxi-keyboard.ko` (physical Volume Up/Down fix), and custom FOXY `bootlogo.bmp` / `bat*.bmp` verified inside `boot-resource.fex`.
- **Image:** `FOXY-OS-FINAL-v1.0.5.img` (`475.48 MB`, `e2fsck -f -n rc=0`, SHA-256 `99116c65db78e1d2d40abd42fc9215f6632db2487161dba2ece286700c92f07a`).

## `v1.0.1` — Final Golden Build (2026-12-25)
- Replaced `/system/priv-app/SystemUI/SystemUI.apk` with platform-signed `SystemUI_foxy.apk` (`c8a2e9bc...`) — cleanly removes navbar `[Vol-]` & `[Vol+]` buttons (`[Back] [Home] [Recents]` centered, 0 crashes).
- Upgraded built-in **FOXY Launcher** to **`v1.0.4`** (built-in 10-wallpaper picker, 100% transparent edge-to-edge bars, blurred App Drawer).
- Removed unused `/system/vendor/overlay/FoxySysUIOverlay.apk`.
- Verified `STRICT_GATE=PASS` (`FoxyKernel@FOXY-OS` V5.1) & `e2fsck -f -n` `rc=0`.
- Image: `FOXY-OS-FINAL-v1.0.1.img` (`475.28 MB`, SHA-256 `bf78f88f...`), zipped `233.12 MB` (`2a266bf2...`).

## `v1.0.0` — First Final Release (2026-12-25)
- Integrated **FoxyKernel V5.1 (`Linux 3.4.39`, GCC 4.8)**: `1344 MHz` CPU / `408 MHz` GPU / `456 MHz` locked RAM / `88°C` & `96°C` writable thermal trips (`110°C` critical read-only) / SELinux Permissive / `900 mA` AXP223 runtime charge / `0666` `scaling_governor` / LMK `minfree` / `256 MB` ZRAM / `[noop]`.
- Deleted `/system/bin/sayeye` (stopped `1200 MHz` `roomage` overwrites).
- Fixed `About Tablet` (`DeviceInfoSettings.onCreate:140`) crash with `ro.sw.embeded.telephony=true`.
- Added offline Play-Billing stub **`FoxyBillingStub`** (`com.android.vending`, `8.4 KB`) for Smash Hit / `IabHelper` games.
- Added one-time first-boot smart defaults (`0.5x` animations, `stay_on_while_plugged_in=3`, Unknown Sources ON, lockscreen disabled) & auto-provisioning (`device_provisioned=1`, `user_setup_complete=1`).
- Baked built-in **FOXY Launcher v1.0.3** (sole default HOME) and **Thermal Control v1.0.0**.
- Updated 2026 branding (`FOXY OS`, `FOXY Tab A33 / FOXLIGO`), Fox boot logo & boot animation, 10 wallpapers in `/system/media/wallpapers/`.

## `v0.9-debug` — Initial Custom OS Debug Build (2026-12-24)
- Shrunk `/system` partition `2.0 GB -> 1.0 GB` (+1.0 GB `/data` free space).
- Removed stock `preinstall.sh` 256 MB `/cache/swapfile` stall (first boot 20–25 min -> ~30s).
- Removed bloat apps, 7 unused permission XMLs, and 6 unused audio files.
- Verified Kernel V3 baseline (`arm-eabi-4.8`, `42s` boot, 8/8 modules).

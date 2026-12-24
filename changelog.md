# Changelog — FOXY OS (`AL-AX3-751S_V1.5`, Allwinner A33)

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

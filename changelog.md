# A33 Custom OS Changelog

## `A33-patch-v1` (Live ADB Mini-Patch — Offline & 512 MB RAM Tuning)
- **Backup:** Original `/system/build.prop` saved to `snapshots/v1/build.prop`.
- **`/system/build.prop` (Unix LF, `0644 root:root`):**
  - Kept `ro.config.low_ram=true` and `dalvik.vm.heapsize=128m`
  - Changed `dalvik.vm.heapgrowthlimit` from `48m` to `64m`
  - Changed `wifi.supplicant_scan_interval` from `180` to `300`
  - Added `config.disable_cameraservice=true`
  - Added `config.disable_location=true`
  - Added `config.disable_bluetooth=true`
  - Added `config.disable_telephony=true`
  - Added `config.disable_atlas=true`
- **Live ZRAM Test (`zram_test.sh`):**
  - Tests `swapoff /dev/block/zram0` -> resize to `268435456` (256 MB) -> `mkswap` -> `swapon` + `vm.swappiness=80`.
- **Staged Permanent `boot.fex` Edits in `work/boot_ramdisk/` (not repacked yet):**
  - `fstab.sun8i:14`: `zramsize=134217728` -> `zramsize=268435456`
  - `init.sun8i.rc:32`: `write /proc/sys/vm/swappiness 100` -> `write /proc/sys/vm/swappiness 80`

## `A33-patch-v2` (Lag Fix — Animations, Swappiness, Logger Services)
- **Live ADB Tuning (`apply.sh` / `rollback.sh`):**
  - `window_animation_scale`, `transition_animation_scale`, `animator_duration_scale` set to `0.5`
  - Stopped `logger_kernel`, `logger_android`, `logger_service`, `logger_private` live (reduces Raw NAND wear & I/O stalls)
  - Resized live `/dev/block/zram0` to `268435456` (256 MB) and set `vm.swappiness=60`
- **Staged Permanent `boot.fex` Edits in `work/boot_ramdisk/init.common.rc`:**
  - Commented out / disabled `logger_kernel`, `logger_android`, `logger_service`, `logger_private` services

## `A33-patch-v3` (Remove Unused Offline System Apps)
- **Backup:** Saved originals to `snapshots/v3/` (`DownloadProviderUi`, `CertInstaller`, `KeyChain`).
- **Removed from `/system/app/`:**
  - `DownloadProviderUi`
  - `CertInstaller`
  - `KeyChain`
- **Scripts:** `builds/A33-patch-v3/apply.sh` and `rollback.sh`

## `A33-patch-v4` (Remove Unused Hardware Permission XMLs & Disable Wi-Fi)
- **Backup:** Saved 7 XML files to `snapshots/v4/`.
- **Removed from `/system/etc/permissions/`:**
  - `android.hardware.camera.xml`
  - `android.hardware.camera.front.xml`
  - `android.hardware.location.xml`
  - `com.android.location.provider.xml`
  - `android.hardware.wifi.direct.xml`
  - `android.hardware.wifi.xml`
  - `android.software.sip.voip.xml`
- **Live:** Disabled Wi-Fi via `svc wifi disable`.
- **Scripts:** `builds/A33-patch-v4/apply.sh` and `rollback.sh`

## Staged `FINAL.img` Touch Fix (`work/U1.img.dump/sys_config.fex`)
- Changed `ctp_screen_max_x` from `800` to `1024`
- Changed `ctp_screen_max_y` from `480` to `600`
- Compiled test binary with `fex2bin` (`work/U1.img.dump/script_touchfix.bin`)

## `A33-patch-v5` (Custom Bootlogo & Fox Bootanimation)
- **Backup:** Stock files saved in `snapshots/current_bootlogo.bmp` and `snapshots/current_bootanimation.zip`.
- **`bootlogo.bmp` (staged for `boot-resource.fex` in `FINAL.img`):**
  - Converted uploaded `1024×600×32` BMP to top-down `1024×-600×32` (`2,457,654` bytes) at `work/custom_bootlogo.bmp`.
- **`bootanimation.zip` (applied LIVE to `/system/media/bootanimation.zip`):**
  - Optimized `desc.txt` to `800 600 25` / `p 0 0 part0` (Unix LF, 4:3 centered, no stretching)
  - Repacked with `ZIP_STORED` (uncompressed, `68 KB`, 15 PNG frames)

## `A33-patch-v6` (Clean Unused Audio Files)
- **Backup:** Saved to `snapshots/v6/`.
- **Removed from `/system/media/audio/`:** `ringtones/Zeta.ogg`, `alarms/Scandium.ogg`, `ui/Dock.ogg`, `ui/Undock.ogg`, `ui/Trusted.ogg`, `ui/WirelessChargingStarted.ogg`

## `A33-patch-v7` (Custom FOXY Wallpapers in `Home.apk`)
- **Backup:** Stock launcher saved at `snapshots/Home.apk`.
- **Replaced:** 72 wallpaper entries inside `Home.apk` (`res/drawable-nodpi/` & `res/drawable-sw600dp-nodpi/`) with 9 `1024×600` FOXY wallpapers (`ZIP_STORED`).
- **Size:** `26.3 MB` → `8.2 MB` (**~18 MB** saved).
- **Signing:** `zipalign -p 4` + `apksigner` (`work/Home_foxy.apk`).
- **Verified:** Clean boot (`sys.boot_completed=1`), `com.android.launcher` running (`pid 711`).

## `A33-patch-v8` (Fix Home Button Blocked by Setup Wizard Flag)
- **Root Cause:** `device_provisioned=0` and `user_setup_complete=0` caused `WindowManager` to block `CATEGORY_HOME` intents (`Not starting activity because user setup is in progress`).
- **Fix (applied LIVE):**
  - `settings put global device_provisioned 1`
  - `settings put secure user_setup_complete 1`

## `A33-patch-v9` (First-Boot 25m → ~2m Fix & Debug Build Staging)
- **Backup:** Saved original `/system/bin/preinstall.sh` to `snapshots/v9/preinstall.sh`.
- **`/system/bin/preinstall.sh` (applied LIVE, `0755 root:root`, Unix LF):**
  - Removed slow `dd if=/dev/zero of=/cache/swapfile bs=1M count=256` (which filled the 252 MB `/cache` partition on first boot).
  - Waits for `sys.boot_completed=1` before setting `device_provisioned=1`, `user_setup_complete=1`, `haptic_feedback_enabled=0`.
- **`work/boot_ramdisk/default.prop` (staged for DEBUG/FINAL.img):**
  - Changed `dalvik.vm.dex2oat-Xmx` from `512m` to `192m`.
- **`work/U1.img.dump/sys_partition.fex` (staged for DEBUG/FINAL.img):**
  - Resized `system` partition from `4194304` sectors (`2048 MB`) to `2097152` sectors (`1024 MB` / `1.0 GB`), freeing `~1.0 GB` for `UDISK` (`/data`).

## `builds/A33-CustomOS-DEBUG.img` (Debug Full Flashable IMAGEWTY v0x0300)
- **Builder:** `tools/build_debug_img.py` (reads strictly from untouched `source/U1.img` & `extracted_readonly/U1.img.dump/`).
- **Output Size:** `501,948,416` bytes (`478.70 MB` — down from `529,150,976` bytes / `504.64 MB`).
- **Included Changes:**
  - `sys_partition.fex`, `sunxi_mbr.fex` (all 4 copies, CRC32 updated), `dlinfo.fex` (CRC32 updated): `system = 1024 MB` (`2097152` sectors, `262144` 4K blocks), shifting `misc..UDISK` down by `2097152` sectors (~1.0 GB extra for `/data`).
  - `config.fex` + `boot-resource.fex` (`::script.bin`, `::script0.bin`): patched `ctp_screen_max_x = 1024`, `ctp_screen_max_y = 600` (exact 4-byte binary patch verified with `bin2fex`).
  - `boot-resource.fex` (`::bootlogo.bmp`) + `/system/media/bootlogo.bmp`: custom `1024×-600×32-bit` top-down BMP (`2,457,654` bytes).
  - `boot.fex`: `dalvik.vm.dex2oat-Xmx=192m` + native `on property:sys.boot_completed=1` → `service a33_postboot` hook (stock `128 MB ZRAM`, `swappiness=100`, and `logger_*` preserved to avoid lag).
  - `system.fex` (clean `e2fsck -f`, `resize2fs 262144`, `img2simg`, SELinux xattrs preserved):
    - `A33-patch-v3`: removed `DownloadProviderUi`, `CertInstaller`, `KeyChain`
    - `A33-patch-v4`: removed 7 unused hardware permission XMLs (incl. Wi-Fi)
    - `A33-patch-v5`: custom Fox `bootanimation.zip` (`68 KB`, `ZIP_STORED`)
    - `A33-patch-v6`: removed 6 unused audio files
    - `A33-patch-v7`: `Home_foxy.apk` (`8.2 MB`, 9 FOXY `1024×600` wallpapers)
    - `A33-patch-v8` (permanent): `/system/bin/a33_postboot.sh` (`device_provisioned=1`, `user_setup_complete=1`, `haptic_feedback_enabled=0`, captive portal/watchdog off, `svc wifi disable`)
    - `A33-patch-v9`: clean `/system/bin/preinstall.sh` (removed `dd 256MB /cache/swapfile` that caused 20–25 min first boot)
  - Recomputed all `V*.fex` addsum checksums (`Vboot-resource.fex`, `Vboot.fex`, `Vsystem.fex`).

## Staged Fix for `FINAL.img` (`tools/build_debug_img.py`)
- Added `seclabel u:r:su:s0` to `service a33_postboot` in `init.common.rc` (fixes SELinux `Enforcing` block discovered in DEBUG build).
- Updated `/system/bin/a33_postboot.sh` to use absolute paths (`/system/bin/settings`, `/system/bin/svc`).
- *(Note: `FINAL.img` not built yet — waiting for user's go-ahead.)*













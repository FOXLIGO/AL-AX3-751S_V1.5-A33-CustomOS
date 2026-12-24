# A33 Custom OS — Project State Checkpoint

**Last Updated:** 2026-12-24 (Post Kernel v3 Golden Boot Success!)
**Device:** Generic 7-inch Allwinner A33 (`AL-AX3-751S_V1.5`, 512 MB DDR3L, 8 GB Raw NAND, `1024×600`, 120 dpi, `gslX680` / `gsl1680_k70`, `ESP8089`, `astar_y3-eng 5.1.1 LMY47V`)

## Current Live Status on Tablet (100% Booted & Verified!)
- **ROM Base:** `builds/A33-CustomOS-DEBUG.img` (`501,948,416` bytes / `478.70 MB`) flashed via PhoenixSuit (all NAND CRCs matched).
- **Custom Kernel (LIVE on `/dev/block/nandc`):** **`builds/boot_custom_v3.fex`** (`14,141,440` bytes / `13.49 MB`, SHA-256: `9cc7c02be9a550d147cd62d616a06aa3004a3dd8ffee4eb53d1f20f5851b86b6`)
  - **Boot time:** **~42 seconds** (rock-solid!)
  - **`/proc/version`:** `Linux version 3.4.39 (root@MISBAH-PC) (gcc version 4.8 (GCC) ) #1 SMP PREEMPT Thu Dec 24 23:21:44 IST 2026`
  - **Source:** `allwinner-zh/linux-3.4-sunxi` (`~/a33-kernel-build/linux-3.4`)
  - **Toolchain:** Official Android 5.1.1 `arm-eabi-4.8` (`lollipop-mr1-release`, `x86_64`)
  - **All 8 Hardware Modules LIVE:** `gslX680`, `mc32x0`, `sw_device`, `sunxi_schw`, `mali`, `lcd`, `disp`, `nand` (untouched stock `1.58 MB`)
  - **Active Kernel Mods:**
    - `[noop] deadline cfq` (default **`noop`** I/O scheduler for Raw NAND!)
    - **`256 MB` ZRAM** (`zramsize=268435456`) + **`vm.swappiness=80`**
    - **`/proc/config.gz`** live (`CONFIG_IKCONFIG_PROC=y`, `18,610` bytes)
    - **4-symbol targeted CRC allow** in `kernel/module.c` (`check_version()`): `wake_up_process`, `kobject_uevent_env`, `__alloc_pages_nodemask`, `contig_page_data`
    - RAM: `~292 MB` available (`MemFree 103 MB` + `Cached 189 MB`), ZRAM `0 KB` used
- **Storage Layout:**
  - `/system`: **`1007.9M` (`1.0 GB`)**, `448.8M` used, **`559.1M` free**
  - `/data` (`UDISK`): **`5.5G`**, **`5.3G` free** (+1.0 GB gained!)
  - `/cache`: `252.0M`, `4.2M` used (removed slow `dd 256MB /cache/swapfile`)
- **Live System Patches Verified:**
  - `A33-patch-v3`: Removed `DownloadProviderUi`, `CertInstaller`, `KeyChain`
  - `A33-patch-v4`: Removed 7 unused permission XMLs (camera, front camera, location, location.provider, wifi.direct, wifi, sip.voip)
  - `A33-patch-v5`: Custom `bootlogo.bmp` (`1024×-600×32-bit` top-down) + Fox `bootanimation.zip` (`68 KB`, `ZIP_STORED`)
  - `A33-patch-v6`: Removed 6 unused audio files
  - `A33-patch-v7`: `Home_foxy.apk` (`8.2 MB`, down from `26.3 MB`, 9 FOXY `1024×600` wallpapers)
  - `A33-patch-v8`: `device_provisioned=1`, `user_setup_complete=1`, `haptic_feedback_enabled=0` (fixes middle/Home button!)
  - `A33-patch-v9`: Clean `/system/bin/preinstall.sh` (removed `dd 256MB /cache/swapfile`)

## Untouched Backups (DO NOT MODIFY)
- `source/U1.img` (`529,150,976` bytes, read-only)
- `extracted_readonly/U1.img.dump/` (all 28 unpacked files)
- `snapshots/nandc_live_backup.img` (`16,777,216` bytes, SHA-256: `2255e917bc9bf888b3177e399e04c9f4a0f239b4ef256f232d6e0b4186a9795d`)
- `snapshots/kernel_stock.config`, `work/kernel/stock.config`, `work/kernel/custom_v1.config`
- `snapshots/v1/`, `v3/`, `v4/`, `v6/`, `v9/`, `Home.apk`, `current_bootlogo.bmp`, `current_bootanimation.zip`, `touch_record.log`, `home_bug_logcat.log`

## Key Technical Lessons (A-to-Z Proven)
1. **Stock `boot.fex` stores UNCOMPRESSED `arch/arm/boot/Image` (`~10 MB`)**, NOT compressed `zImage` (`4.6 MB`).
2. **Compiler & Tree Matter:**
   - GCC 9.5.0 + `allwinner-zh` = bootloop (both v1 & v2).
   - `realthunder/a33_linux` + `arm-eabi-4.8` = 23–64 CRC mismatches.
   - `BPI-R16-Android6` = Android 6 ABI (`module_layout` mismatch + Mali `API_VERSION=900` vs stock `800`).
   - **`allwinner-zh/linux-3.4-sunxi` + official Android 5.1.1 `arm-eabi-4.8` (`lollipop-mr1-release`) = 100% BOOT IN 42s!**
3. **Only 4 Minimal Source Edits Needed for `v3`:**
   - `scripts/dtc/dtc-lexer.l` & `dtc-lexer.lex.c_shipped`: `extern YYLTYPE yylloc;`
   - `arch/arm/mm/dma-mapping.c` & `drivers/gpu/ion/ion_cma_heap.c`: remove `inline` on `__get_dma_pgprot`
   - `kernel/power/earlysuspend.c`: define `standby_level_e standby_level = STANDBY_INITIAL; EXPORT_SYMBOL(standby_level);`
   - `kernel/module.c` (`check_version()`): 4-symbol targeted allow (`wake_up_process`, `kobject_uevent_env`, `__alloc_pages_nodemask`, `contig_page_data`)
   - Config: `stock.config` + `CONFIG_DEFAULT_IOSCHED="noop"`, `CONFIG_IOSCHED_NOOP=y`, `CONFIG_IOSCHED_DEADLINE=y`, `CONFIG_IKCONFIG_PROC=y`, `# CONFIG_BINFMT_AOUT is not set`, `CONFIG_LOCALVERSION=""`, `# CONFIG_LOCALVERSION_AUTO is not set`, `touch .scmversion`.
4. **Recovery:** Allwinner U-Boot auto-enters Recovery on repeated boot failure. Recover in 2 min via PhoenixSuit (`InstallUSBDrv.exe`) + `builds/A33-CustomOS-DEBUG.img` (or `source/U1.img`). After flash, unplug USB + hold Power 10–15s + press Power (`next work 0x8`).
5. **Staged for `FINAL.img`:**
   - `tools/build_debug_img.py` already has `seclabel u:r:su:s0` + absolute paths in `a33_postboot.sh`.
   - Swap `boot.fex` in `FINAL.img` to `builds/boot_custom_v3.fex` (verified live!).

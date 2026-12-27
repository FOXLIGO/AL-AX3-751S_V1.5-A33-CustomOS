# FOXY OS — Project State (`AL-AX3-751S_V1.5`, Allwinner A33)
Last Updated: 2026-12-28T02:28:00+05:30

## Current Live Status (Tablet)
- **OS:** **FOXY OS** (`03509af9178500000000 device`, `1024x600`, Android 5.1.1)
- **Live Boot Image:** **`builds/boot_custom_v16_beast.fex`** (`13,713,408 B` / `13.08 MB`, `ANDROID!`, SHA-256 `e8d595b2a9c8418177608294995c7299008baf0a9b20f6bfa82b351dba414758`)
- **Live Kernel:** **`3.4.39-FoxyKernel (foxy@foxligo)`** (uncompressed `arch/arm/boot/Image`, `CONFIG_SCENELOCK=y`, ABI-safe debloat)
- **Triple-Crown Permanent OC (Auto-applied on every boot):**
  - **CPU (Quad-Core Cortex-A7):** **`1440 MHz`** safe daily max (`1536 MHz` unlocked in `sunxi-cpufreq.c` & `sunxi-cpu-budget-cooling.c`; `cooler0` lifted to `1536000`). *Note: `1536 MHz @ 1540 mV` + GPU `504` + RAM `552` passed 15s burst (`56–57 °C`) but froze on extended load due to AXP223 `1540 mV` ceiling.*
  - **GPU (Mali-400 MP2):** **`504 MHz @ 1260 mV`** (live via stock ABI-matched `mali.ko.bak_v515` writable sysfs `/sys/devices/platform/mali-utgard.0/dvfs/{voltage,manual}`, triggered late after `sys.boot_completed=1` in `sbin/a33_roomage.sh`).
  - **RAM (DDR3):** **`552 MHz`** (`cur_freq = max_freq = scaling_max_freq = 552000`, `1.713–1.721 GB/s`, `+14%` over stock `456 MHz`).
  - **PMU Charging:** **`900 mA`** runtime (`pmu_runtime_chgcur = 900`, `battery/ihold = 900000`).
- **Beast Performance Tuning (`sbin/a33_roomage.sh`, no Wi-Fi/TCP tweaks):**
  - NAND I/O scheduler: **`[noop]`** + `read_ahead_kb = 256`
  - VM / ZRAM: `swappiness = 100`, `dirty_background_ratio = 5`, `dirty_ratio = 15`
  - UI Animations: **`0.25x`**, Force GPU UI rendering: `persist.sys.ui.hw = 1`
- **Hardware Deep Sleep:** **100% FIXED & PERMANENT** (`arch/arm/mach-sunxi/pm/` SRAM `standby.code` / `resume1.code` `0x5AB6138C`, `CONFIG_SCENELOCK=y`, no `foxy_no_deep_sleep`).
- **Recovery (`/dev/block/nandf`):** **Native Allwinner A33 TWRP** (`1024x600`, `gslX680` touch + 6/6 `.ko` modules + exact `/dev/block/nand*` fstab map) — **100% live-verified**.
- **Display & Modules:** `Display Power: state=ON`, `SurfaceFlinger` healthy, stock ABI-matched `mali.ko` (`a32c6526f44a80eb40a10628ec1ca980` MD5), `sunxi_keyboard` loaded cleanly.

## Golden Master PhoenixSuit Image (Ready to Flash — NOT Flashed Yet)
- **Path:** `builds/FOXY-OS-V16-BEAST-FINAL.img`
- **Size:** `498,517,424 bytes` (`475.42 MB`) | `IMAGEWTY` magic | `e2fsck -f -y rc=0`
- **SHA-256:** **`00c500c12dee34630f9a66de27277b296fa56a18c5da6628c94cd2a3755c6083`**
- **Build Script:** `tools/build_foxy_v16_beast_final.py`
- **Embedded Verified Components:**
  - `boot.fex`: `boot_custom_v16_beast.fex` (`13,713,408 B`, `Vboot.fex=0xF44E9F3C`, SHA-256 `e8d595b2a9c8418177608294995c7299008baf0a9b20f6bfa82b351dba414758`)
  - `system.fex`: sparse (`3aff26ed`, `460,128,252 B`, `Vsystem.fex=0xA3A5F0B5`) with **`ThermalControl-v1.4.0-release.apk`** (`80,375 B`, `0644`, `0:0`, no stale `oat`/`odex`, SHA-256 `9e2aaaf51c86bb9bca41285f4b9734493dcc3cdad8d688d38a04c8c8879959f4`)
  - `/vendor/modules/mali.ko`: untouched stock ABI-matched (`2ae14d0e565d6e91c7b69a8a9fcd6d8275d9b63406c9ed546f70df257745632c`)
  - `/xbin/foxy_display`: intact (`04755 root:root`, `514,336 B`)
  - `u-boot.fex`: untouched (`02d44fbcbe92e475e00b952e225f457aa5a8bcb270878b008ba306b81d0a0725`, checksum `0x6539C05C`)
  - `config.fex` / `sys_config.fex`: untouched (`dram_clk = 552`, SHA-256 `3be04c3d76ab364477606a332b207831c635485bda01b712e9aef1fa8bf56945`)

## Key Previous Builds (All Kept Untouched)
- `builds/FOXY-OS-v1.0.6-RAM552-V3.img` (`498,517,424 B`, SHA-256 `2447464dbf412a7ab4b2dc302cd0bc876f4b9ef200e96d186769ec19cf529531`)
- `builds/FOXY-OS-FINAL-v1.0.6.img` (`498,517,424 B`, SHA-256 `40b5a1d9f57ac155ff99a49435dbe407a97ea7eb75080d2b462905fa565f5fce`)
- `builds/boot_custom_v15_1540mv.fex` (`13,713,408 B`, SHA-256 `732e3e0d07cebae63839e68abfc7b2b88a5a459af60104ea7ee60a4970e10387`)
- `builds/boot_custom_v14_final.fex` (`13,713,408 B`, SHA-256 `aae6cb325168358588a7803486a6241c9dda4d093f586a34cfe862fca5fc2bbf`)
- `builds/boot_custom_v13_oc.fex` (`13,713,408 B`, SHA-256 `c2946b9fd03c46957469ca669f17417fa5073ee11722b086bd5021b37ae9879f`)
- `builds/boot_custom_v12_oc.fex` (`13,713,408 B`, SHA-256 `c4e8040ce5a70dca1606a49fcc3f2f5b64a164f0c340a656240845e58d471ea6`)
- `builds/boot_custom_v10.fex` (`13,713,408 B`, SHA-256 `a47fcb2fb824bfa4d9c05af9b35f54ce8c1d93104bc25e8adb1dc124ec65553e`)
- `work/twrp_port/twrp_a33_native_foxy.img` (`14.90 MB`, SHA-256 `f8f42f615109fad69666aed03dfc3566859f0c229f7858d62a70e4603ff8008f`)

## Touch Diagnostic Verdict (`gslX680` / `GSL1680`)
- Ruled **INNOCENT**: GPU `504 MHz`, CPU `1440 MHz`, USB `900 mA` charging cable, `gslX680` driver reload, overlays, Display/Mali.
- Same `Corrupt Y >= 16384` (`0x4000`) noise packets occurred in **both Android (`6.2–21.5%`) and TWRP (`6.2%`)** while DDR3 was at `552 MHz`.
- Only remaining common factor: `552 MHz` DDR3 EMI or physical `GSL1680` flex/IC aging.

## Backups Kept Safe
- `source/U1.img` & `extracted_readonly/` (untouched stock firmware)
- `backup/boot0_nand.fex.stock`, `backup/mali.ko.bak_v515`, `backup/script0.bin.before_max`, `backup/script0.bin.before_dvfs_oc`, `backup/script0.bin.before_1540mv`
- Device fallback: `/sdcard/boot_custom_v10.fex`, `/system/vendor/modules/mali.ko.bak_v515`
- Kernel source backups in WSL: `.bak_v515`, `.bak_v12`, `.bak_v14`

## Key Reports Saved (`work/`)
- `work/foxy_os_v16_beast_final_report.txt`
- `work/foxykernel_v16_beast_report.txt`
- `work/a33_oc_full_status_and_options.txt`
- `work/touch30_glitch_report.txt`
- `work/foxykernel_v14_final_triple_crown_report.txt`
- `work/foxykernel_v13_oc_final_report.txt`
- `work/foxykernel_v13_gpu_oc_live_report.txt`
- `work/foxykernel_v13_display_fix_report.txt`

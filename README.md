# AL-AX3-751S_V1.5 — Allwinner A33 Offline Custom OS

Ultra-lean offline Custom OS ROM, patches, and firmware tooling for the generic 7-inch Allwinner A33 tablet:
- **Motherboard / PCB:** ALONG `AL-AX3-751S_V1.5` (`2015.05.04`)
- **SoC:** Allwinner A33 (`sun8i`, Quad-Core Cortex-A7, ARMv7, Mali-400 MP2)
- **RAM:** 512 MB DDR3L (`H5TC4G63CFR-PBA`) + **256 MB ZRAM**
- **Storage:** 8 GB Raw NAND (`SDTNRGAMA-008G`, TSOP-48)
- **Display / Touch:** `1024×600` (120 dpi) / Silead `GSL1680` (`gsl1680_k70`)
- **Wi-Fi IC:** Espressif `ESP8089` (disabled in offline profile)
- **Base OS:** `astar_y3-eng 5.1.1 LMY47V 20160628 test-keys` (`U1.img`)

---

## Downloads (GitHub Release `v0.9-debug`)
1. **`A33-CustomOS-DEBUG.img.zip`** — PhoenixSuit-flashable `IMAGEWTY` v0x0300 image (`478.70 MB` unzipped; `/system = 1.0 GB`, `/data = 5.5 GB`)
2. **`boot_custom_v3.fex`** — Verified custom **`Linux 3.4.39` (`arm-eabi-4.8`)** boot image (`14,141,440` bytes, SHA-256: `9cc7c02be9a550d147cd62d616a06aa3004a3dd8ffee4eb53d1f20f5851b86b6`)

> **Full Kernel Source, Build Guide & Patches:**
> https://github.com/slayergaming47786-cyber/AL-AX3-751S_V1.5-kernel-3.4.39

---

## What Is Modified & Verified
- **Partition Resize:** `/system` resized `2.0 GB → 1.0 GB` (`448.8 MB` used, `559.1 MB` free), giving **`+1.0 GB` extra space to `/data` (`4.5 GB → 5.5 GB`)**.
- **First-Boot Speed Fix (`A33-patch-v9`):** Removed slow `dd 256MB /cache/swapfile` from `/system/bin/preinstall.sh` (filled the 252 MB `/cache` partition on first boot).
- **Custom Kernel v3 (Live on `/dev/block/nandc`):**
  - Compiled from `allwinner-zh/linux-3.4-sunxi` with official Android 5.1.1 `arm-eabi-4.8`
  - Default I/O scheduler: **`[noop]`** (best for Raw NAND)
  - **`256 MB` ZRAM** + **`vm.swappiness=80`**
  - Live **`/proc/config.gz`** enabled
  - All 8 hardware modules working (`gslX680`, `mc32x0`, `sw_device`, `sunxi_schw`, `mali`, `lcd`, `disp`, `nand`)
  - Boots cleanly in **~42 seconds**
- **Debloat & Custom Branding:**
  - `A33-patch-v3`: Removed `DownloadProviderUi`, `CertInstaller`, `KeyChain` (4 core apps left in `/system/app/`)
  - `A33-patch-v4`: Removed 7 unused hardware permission XMLs (camera, location, Wi-Fi, SIP)
  - `A33-patch-v5`: Custom `bootlogo.bmp` (`1024×-600×32-bit` top-down) + Fox `bootanimation.zip` (`68 KB`, `ZIP_STORED`)
  - `A33-patch-v6`: Removed 6 unused audio files
  - `A33-patch-v7`: Custom `Home_foxy.apk` (`26.3 MB → 8.2 MB`, 9 FOXY `1024×600` wallpapers)
  - `A33-patch-v8`: Home button fix (`device_provisioned=1`, `user_setup_complete=1`, `haptic_feedback_enabled=0`)

---

## Flashing Instructions (PhoenixSuit on Windows)
1. Unzip `A33-CustomOS-DEBUG.img.zip` → `A33-CustomOS-DEBUG.img`.
2. Open **PhoenixSuit** → **Firmware** → select `A33-CustomOS-DEBUG.img`.
3. Power off tablet (hold Power 10–15s) → enter **FEL mode** (hold Volume + plug USB + press Power 5–6×).
   - If PhoenixSuit doesn't detect `USB\VID_1F3A&PID_EFE8`, install `Drivers\AW_Driver\InstallUSBDrv.exe` as Administrator.
4. Click **Yes → Yes** when prompted to format.
5. **Important after flash (`next work 0x8`):** Unplug USB cable → hold Power 10–15s → press Power normally. Boots to home screen in **~1.5 min**.
6. *(Optional)* Flash **`boot_custom_v3.fex`** via ADB root to upgrade to the custom `Linux 3.4.39` (`[noop]`, `256 MB ZRAM`, `/proc/config.gz`) kernel (always back up `/dev/block/nandc` and verify read-back SHA-256 before rebooting!).

---

## Known Notes (Debug Build `v0.9-debug`)
- `a33_postboot.sh` lacked `seclabel u:r:su:s0` in `v0.9-debug` (already staged in `tools/build_debug_img.py` for upcoming `FINAL.img`). After first boot on `v0.9-debug`, run:
  ```bash
  adb shell "settings put global device_provisioned 1; settings put secure user_setup_complete 1; settings put system haptic_feedback_enabled 0"
  ```
- Physical `gsl1680_k70` digitizer firmware reports `0..800 × 0..480` internally (measured `Raw X: 10..789`, `Raw Y: 12..470`, ~98% glass responsive).

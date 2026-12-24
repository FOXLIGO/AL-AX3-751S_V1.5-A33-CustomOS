# FOXY OS v1.0.1 — Allwinner A33 (`AL-AX3-751S_V1.5`)

Ultra-lean, fast-booting, offline-first **Android 5.1.1 Custom OS** + custom **FoxyKernel V5.1 (`Linux 3.4.39`)** built for the generic 7-inch Allwinner A33 tablet (`AL-AX3-751S_V1.5`).

> **Download Final Golden Firmware (`v1.0.1`):**
> https://github.com/FOXLIGO/AL-AX3-751S_V1.5-A33-CustomOS/releases/tag/v1.0.1

## Screenshots

| Home Screen (`[Back] [Home] [Recents]`, Transparent Bars) | Blurred Wallpaper App Drawer |
| :---: | :---: |
| ![FOXY OS Home](docs/screenshots/01_home.png) | ![App Drawer](docs/screenshots/02_app_drawer.png) |
| **Built-in 10-Wallpaper Picker (`SET_WALLPAPER`)** | **Thermal Control v1.0.0 (Live V5.1 Telemetry)** |
| ![Wallpaper Picker](docs/screenshots/03_wallpaper_picker.png) | ![Thermal Control](docs/screenshots/04_thermal_control.png) |
| **About Tablet (`FOXY Tab A33` / `FoxyKernel@FOXY-OS`)** | **Clean Offline Settings** |
| ![About Tablet](docs/screenshots/05_about_tablet.png) | ![Settings](docs/screenshots/06_settings.png) |

## Hardware Profile
- **Board:** ALONG `AL-AX3-751S_V1.5` (Allwinner A33, Quad-Core Cortex-A7, Mali-400 MP2)
- **RAM:** 512 MB DDR3L (locked `456 MHz` + `256 MB` LZO ZRAM)
- **Storage:** 8 GB Raw NAND (`system=1.0 GB`, `cache=256 MB`, **`UDISK /data = 5.5 GB` (`5.3 GB` free)**)
- **Display / Touch:** `1024×600` @ 120 dpi (`gslX680` / `gsl1680_k70`)
- **PMIC:** X-Powers `AXP223` (`900 mA` runtime charging)

## FoxyKernel V5.1 Specs (`Linux 3.4.39`)
- **Banner:** `Linux version 3.4.39 (FoxyKernel@FOXY-OS) (gcc version 4.8 (GCC) ) #6 SMP PREEMPT`
- **Clocks:** **`1344 MHz` CPU** (`0666` `scaling_governor`) / **`408 MHz` GPU** / **`456 MHz` RAM locked**
- **Thermal:** Writable `trip_point_0_temp = 88°C` & `trip_point_1_temp = 96°C` (`110°C` critical permanently read-only `0444`)
- **Power & VM:** `900 mA` AXP223 screen-ON charge (`chgintmicrocur=900000`, `vholden=1`), **SELinux Permissive**, `256 MB` ZRAM (`swappiness=80`), `[noop]` I/O scheduler (`read_ahead_kb=256`, `add_random=0`), LMK `minfree="4096,6144,8192,12288,16384,20480"`
- **First-Boot Timing:** ~`30 s` (stock 20–25 min `/cache/swapfile` stall eliminated!)

## Built-in Apps & UI
- **FOXY Launcher `v1.0.4`** — Sole default `HOME` (no picker popup!), 100% transparent edge-to-edge bars, blurred wallpaper App Drawer, built-in 10-wallpaper picker (~10 MB PSS)
- **Thermal Control `v1.0.0`** (`com.a33.thermalcontrol`) — Live CPU/GPU/RAM/Thermal preset & slider control (~10 MB PSS)
- **FoxyBillingStub** (`com.android.vending`, `8.4 KB`) — Offline Play-Billing stub so games like Smash Hit (`IabHelper`) launch cleanly without NPE crashes
- **Clean Navbar:** Platform-signed `SystemUI_foxy.apk` removing `[Vol-]` & `[Vol+]` — ONLY `[Back] [Home] [Recents]` centered!
- **Smart First-Boot Defaults** (`ramdisk/a33_roomage.sh`): `0.5x` animations, Stay Awake on AC/USB (`stay_on_while_plugged_in=3`), Unknown Sources ON, Lockscreen None, auto-provisioned Home button (`device_provisioned=1`, `user_setup_complete=1`)
- **2026 Branding & Fixes:** `FOXY OS v1.0.1`, `FOXY Tab A33 / FOXLIGO`, `ro.sw.embeded.telephony=true` (`About Tablet` crash fixed!), `/system/bin/sayeye` deleted (prevents `1200 MHz` resets), custom Fox boot logo & boot animation

## Flashing Guide (PhoenixSuit V1.19)
1. Download **`FOXY-OS-FINAL-v1.0.1.zip`** from the [v1.0.1 Release](https://github.com/FOXLIGO/AL-AX3-751S_V1.5-A33-CustomOS/releases/tag/v1.0.1) and verify SHA-256:
   - **`.zip` (`244,440,147` B / `233.12 MB`):** `2a266bf216c83bedc085f23e376d6111d576dafe8209b72fd967de2414681e68`
2. Extract **`FOXY-OS-FINAL-v1.0.1.img`** and verify SHA-256:
   - **`.img` (`498,368,512` B / `475.28 MB`):** `bf78f88f4ef26e17d0e7a4430807ed83be6ad218a9fdfa4a68bb62e3e6ed79f9`
3. Open **PhoenixSuit V1.19** → **Firmware** → **Image** → select `FOXY-OS-FINAL-v1.0.1.img`.
4. Put tablet in FEL mode (hold `Vol-` / `Vol+` while plugging USB).
5. Flash to **100%**, then **unplug USB → hold Power 10–15s → press Power once** to boot!

## Related FOXLIGO Repositories
- **FoxyKernel V5.1 Kit:** https://github.com/FOXLIGO/AL-AX3-751S_V1.5-kernel-3.4.39
- **Linux 3.4 Source Fork:** https://github.com/FOXLIGO/linux-3.4-sunxi
- **FOXY OS Launcher (`v1.0.4`):** https://github.com/FOXLIGO/FOXY-OS-Launcher
- **A33 Thermal Control (`v1.0.0`):** https://github.com/FOXLIGO/A33-Thermal-Control

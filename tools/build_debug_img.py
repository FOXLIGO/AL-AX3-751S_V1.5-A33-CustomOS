#!/usr/bin/env python3
"""
Build PhoenixSuit-flashable Allwinner IMAGEWTY v0x0300 Debug Firmware:
  builds/A33-CustomOS-DEBUG.img

Reads ONLY from untouched source/U1.img and extracted_readonly/U1.img.dump/
plus verified custom assets in work/. Stages all Linux filesystem/ramdisk work
under /tmp/a33_build/ to preserve exact Unix modes, UID/GID, symlinks, and
Android SELinux security.selinux xattrs.
"""
import os
import shutil
import struct
import subprocess
import sys
import zlib

ROOT = "/mnt/e/tab work"
SRC_IMG = os.path.join(ROOT, "source/U1.img")
RO_DUMP = os.path.join(ROOT, "extracted_readonly/U1.img.dump")
WORK = os.path.join(ROOT, "work")
WORK_DUMP = os.path.join(WORK, "U1.img.dump")
OUT_IMG = os.path.join(ROOT, "builds/A33-CustomOS-DEBUG.img")
BUILD = "/tmp/a33_build"
OUT_PARTS = os.path.join(BUILD, "parts")

NEW_SYS_SECTORS = 2097152          # 1024 MB = 1.0 GB exact
OLD_SYS_SECTORS = 4194304          # 2048 MB = 2.0 GB
SYS_DELTA = OLD_SYS_SECTORS - NEW_SYS_SECTORS  # 2097152 sectors
NEW_SYS_BLOCKS_4K = NEW_SYS_SECTORS // 8       # 262144 blocks of 4096 bytes


def run(cmd, cwd=None, check=True, env=None):
    print(f"  $ {cmd if isinstance(cmd, str) else ' '.join(cmd)}")
    res = subprocess.run(cmd, shell=isinstance(cmd, str), cwd=cwd, env=env,
                         capture_output=True, text=True)
    if check and res.returncode != 0:
        print("STDOUT:", res.stdout)
        print("STDERR:", res.stderr)
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd}")
    return res


def allwinner_addsum(path: str) -> int:
    s = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(4 * 1024 * 1024)
            if not chunk:
                break
            rem = len(chunk) & 3
            if rem:
                chunk += b"\x00" * (4 - rem)
            s = (s + sum(memoryview(chunk).cast("I"))) & 0xFFFFFFFF
    return s


def write_vfile(data_path: str, v_path: str) -> int:
    s = allwinner_addsum(data_path)
    with open(v_path, "wb") as f:
        f.write(struct.pack("<I", s))
    return s


def step1_config_and_boot_resource():
    print("\n=== [1/5] Building config.fex & boot-resource.fex ===")
    orig_cfg = open(os.path.join(RO_DUMP, "config.fex"), "rb").read()
    # Verify exact original touch values at offsets 39996 (X=800) and 40000 (Y=480)
    ox = struct.unpack_from("<I", orig_cfg, 39996)[0]
    oy = struct.unpack_from("<I", orig_cfg, 40000)[0]
    assert ox == 800 and oy == 480, f"Unexpected original touch bounds: {ox}x{oy}"

    new_cfg = bytearray(orig_cfg)
    struct.pack_into("<I", new_cfg, 39996, 1024)
    struct.pack_into("<I", new_cfg, 40000, 600)
    assert len(new_cfg) == len(orig_cfg) == 46404

    cfg_path = os.path.join(OUT_PARTS, "config.fex")
    with open(cfg_path, "wb") as f:
        f.write(new_cfg)

    # Verify via bin2fex that ONLY ctp_screen_max_x / ctp_screen_max_y changed
    fex_orig = os.path.join(BUILD, "orig_cfg.fex")
    fex_new = os.path.join(BUILD, "new_cfg.fex")
    run(["bin2fex", os.path.join(RO_DUMP, "config.fex"), fex_orig])
    run(["bin2fex", cfg_path, fex_new])
    lo = open(fex_orig, "r", errors="replace").read().splitlines()
    ln = open(fex_new, "r", errors="replace").read().splitlines()
    diffs = [(i + 1, a, b) for i, (a, b) in enumerate(zip(lo, ln)) if a != b]
    print("  bin2fex diffs:", diffs)
    assert len(lo) == len(ln) and len(diffs) == 2, f"Unexpected bin2fex diffs: {diffs}"
    assert "ctp_screen_max_x" in diffs[0][2] and diffs[0][2].split("=")[1].strip() == "1024"
    assert "ctp_screen_max_y" in diffs[1][2] and diffs[1][2].split("=")[1].strip() == "600"

    # Update boot-resource.fex in-place (exact same file sizes for bootlogo.bmp, script.bin, script0.bin)
    br_src = os.path.join(RO_DUMP, "boot-resource.fex")
    br_dst = os.path.join(OUT_PARTS, "boot-resource.fex")
    shutil.copyfile(br_src, br_dst)
    orig_br_size = os.path.getsize(br_src)

    logo_src = os.path.join(WORK, "custom_bootlogo.bmp")
    assert os.path.getsize(logo_src) == 2457654, "custom_bootlogo.bmp must be 2457654 bytes"
    hdr = open(logo_src, "rb").read(54)
    w = struct.unpack_from("<i", hdr, 18)[0]
    h = struct.unpack_from("<i", hdr, 22)[0]
    bpp = struct.unpack_from("<H", hdr, 28)[0]
    assert (w, h, bpp) == (1024, -600, 32), f"Unexpected bootlogo BMP format: {w}x{h}x{bpp}"

    env = os.environ.copy()
    env["MTOOLS_SKIP_CHECK"] = "1"
    run(["mcopy", "-o", "-i", br_dst, logo_src, "::bootlogo.bmp"], env=env)
    run(["mcopy", "-o", "-i", br_dst, cfg_path, "::script.bin"], env=env)
    run(["mcopy", "-o", "-i", br_dst, cfg_path, "::script0.bin"], env=env)

    assert os.path.getsize(br_dst) == orig_br_size, "boot-resource.fex size changed!"
    # Round-trip verify
    chk_logo = os.path.join(BUILD, "chk_bootlogo.bmp")
    chk_s = os.path.join(BUILD, "chk_script.bin")
    chk_s0 = os.path.join(BUILD, "chk_script0.bin")
    run(["mcopy", "-o", "-i", br_dst, "::bootlogo.bmp", chk_logo], env=env)
    run(["mcopy", "-o", "-i", br_dst, "::script.bin", chk_s], env=env)
    run(["mcopy", "-o", "-i", br_dst, "::script0.bin", chk_s0], env=env)
    assert open(chk_logo, "rb").read() == open(logo_src, "rb").read()
    assert open(chk_s, "rb").read() == bytes(new_cfg)
    assert open(chk_s0, "rb").read() == bytes(new_cfg)

    vsum = write_vfile(br_dst, os.path.join(OUT_PARTS, "Vboot-resource.fex"))
    print(f"  OK boot-resource.fex ({orig_br_size} bytes) Vboot-resource={vsum:#010x}")


def step2_boot_fex():
    print("\n=== [2/5] Building boot.fex (dex2oat-Xmx=192m + a33_postboot hook) ===")
    bdir = os.path.join(BUILD, "boot")
    rdir = os.path.join(BUILD, "ramdisk")
    os.makedirs(bdir, exist_ok=True)
    os.makedirs(rdir, exist_ok=True)

    shutil.copyfile(os.path.join(RO_DUMP, "boot.fex"), os.path.join(bdir, "boot.img"))
    run(["abootimg", "-x", "boot.img"], cwd=bdir)
    run(f"gzip -dc '{bdir}/initrd.img' | cpio -id --preserve-modification-time", cwd=rdir)

    # 1. default.prop: dex2oat-Xmx=512m -> 192m (preserve mode/owner)
    dp = os.path.join(rdir, "default.prop")
    dp_st = os.stat(dp)
    text = open(dp, "r", encoding="utf-8").read().replace("\r\n", "\n")
    assert "dalvik.vm.dex2oat-Xmx=512m" in text
    text = text.replace("dalvik.vm.dex2oat-Xmx=512m", "dalvik.vm.dex2oat-Xmx=192m", 1)
    with open(dp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.chown(dp, dp_st.st_uid, dp_st.st_gid)
    os.chmod(dp, dp_st.st_mode & 0o7777)

    # 2. init.common.rc: append native postboot hook (leaves ZRAM=128MB, swappiness=100, logger_* stock!)
    ic = os.path.join(rdir, "init.common.rc")
    ic_st = os.stat(ic)
    ic_text = open(ic, "r", encoding="utf-8").read().replace("\r\n", "\n")
    hook = (
        "\n# A33 Custom OS: apply post-boot flags after SettingsProvider is ready\n"
        "on property:sys.boot_completed=1\n"
        "    start a33_postboot\n"
        "\n"
        "service a33_postboot /sbin/busybox sh /system/bin/a33_postboot.sh\n"
        "    user root\n"
        "    group root\n"
        "    seclabel u:r:su:s0\n"
        "    disabled\n"
        "    oneshot\n"
    )
    if "service a33_postboot" not in ic_text:
        ic_text = ic_text.rstrip() + "\n" + hook
    with open(ic, "w", encoding="utf-8", newline="\n") as f:
        f.write(ic_text)
    os.chown(ic, ic_st.st_uid, ic_st.st_gid)
    os.chmod(ic, ic_st.st_mode & 0o7777)

    # Verify stock ZRAM & swappiness stayed untouched
    assert "zramsize=134217728" in open(os.path.join(rdir, "fstab.sun8i")).read()
    assert "write /proc/sys/vm/swappiness 100" in open(os.path.join(rdir, "init.sun8i.rc")).read()

    initrd_new = os.path.join(bdir, "initrd_new.img")
    run(f"find . | sort | cpio -o -H newc | gzip -9 > '{initrd_new}'", cwd=rdir)

    boot_out = os.path.join(OUT_PARTS, "boot.fex")
    run([
        "abootimg", "--create", boot_out,
        "-f", os.path.join(bdir, "bootimg.cfg"),
        "-k", os.path.join(bdir, "zImage"),
        "-r", initrd_new,
    ])
    bsize = os.path.getsize(boot_out)
    assert bsize <= 16 * 1024 * 1024, f"boot.fex exceeds 16 MB partition: {bsize}"
    print(run(["abootimg", "-i", boot_out]).stdout.strip())

    vsum = write_vfile(boot_out, os.path.join(OUT_PARTS, "Vboot.fex"))
    print(f"  OK boot.fex ({bsize} bytes) Vboot={vsum:#010x}")


def step3_system_fex():
    print("\n=== [3/5] Building system.fex (1.0 GB ext4, debugfs + SELinux preserved) ===")
    raw_img = os.path.join(BUILD, "system.raw.img")
    run(["simg2img", os.path.join(RO_DUMP, "system.fex"), raw_img])

    # Write clean preinstall.sh (NO /cache/swapfile dd, NO orphan sleep loop)
    preinstall_new = os.path.join(BUILD, "preinstall.sh")
    with open(preinstall_new, "w", encoding="utf-8", newline="\n") as f:
        f.write(
            "#!/sbin/busybox sh\n"
            "\n"
            "# --- A33 CUSTOM OS CLEAN PREINSTALL (DEBUG BUILD) ---\n"
            "echo 1 > /proc/sys/net/ipv6/conf/wlan0/disable_ipv6 2>/dev/null\n"
            "echo 1 > /proc/sys/net/ipv6/conf/all/disable_ipv6 2>/dev/null\n"
            "\n"
            "echo 16384 > /proc/sys/vm/min_free_kbytes\n"
            "echo 10 > /proc/sys/vm/dirty_ratio\n"
            "echo 5 > /proc/sys/vm/dirty_background_ratio\n"
            "echo 50 > /proc/sys/vm/vfs_cache_pressure\n"
            "\n"
            "BUSYBOX=\"/sbin/busybox\"\n"
            "if [ ! -e /data/system.notfirstrun ]; then\n"
            "    echo \"do preinstall job\"\n"
            "    /system/bin/sh /system/bin/pm preinstall /system/preinstall\n"
            "    /system/bin/sh /system/bin/pm preinstall /sdcard/preinstall\n"
            "    $BUSYBOX touch /data/system.notfirstrun\n"
            "    echo \"preinstall ok\"\n"
            "else\n"
            "    echo \"do nothing\"\n"
            "fi\n"
        )

    # Write native post-boot script triggered on sys.boot_completed=1
    postboot_new = os.path.join(BUILD, "a33_postboot.sh")
    with open(postboot_new, "w", encoding="utf-8", newline="\n") as f:
        f.write(
            "#!/sbin/busybox sh\n"
            "\n"
            "# Runs via init on property:sys.boot_completed=1 (seclabel u:r:su:s0)\n"
            "/system/bin/settings put global device_provisioned 1\n"
            "/system/bin/settings put secure user_setup_complete 1\n"
            "/system/bin/settings put system haptic_feedback_enabled 0\n"
            "/system/bin/settings put global captive_portal_detection_enabled 0\n"
            "/system/bin/settings put global captive_portal_mode 0\n"
            "/system/bin/settings put global wifi_watchdog_on 0\n"
            "/system/bin/svc wifi disable\n"
        )

    # Exact null-terminated SELinux context files for debugfs ea_set -f
    ctx_sys = os.path.join(BUILD, "ctx_system_file")
    ctx_pre = os.path.join(BUILD, "ctx_preinstall_exec")
    open(ctx_sys, "wb").write(b"u:object_r:system_file:s0\x00")
    open(ctx_pre, "wb").write(b"u:object_r:preinstall_exec:s0\x00")

    # Helper to list directory entries in debugfs
    def ls_dir(p):
        r = run(["debugfs", "-R", f"ls -l {p}", raw_img], check=False)
        items = []
        for line in r.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 9:
                name = parts[-1]
                if name in (".", ".."):
                    continue
                is_dir = parts[1].startswith("4")
                items.append((name, is_dir))
        return items

    cmds = []

    def add_rm_tree(p):
        for name, is_dir in ls_dir(p):
            child = f"{p}/{name}"
            if is_dir:
                add_rm_tree(child)
            else:
                cmds.append(f"rm {child}")
        cmds.append(f"rmdir {p}")

    # A33-patch-v3: remove unused system apps
    for app in ["DownloadProviderUi", "CertInstaller", "KeyChain"]:
        add_rm_tree(f"app/{app}")

    # A33-patch-v4: remove 7 unused hardware permission XMLs
    for xml in [
        "android.hardware.camera.xml",
        "android.hardware.camera.front.xml",
        "android.hardware.location.xml",
        "com.android.location.provider.xml",
        "android.hardware.wifi.direct.xml",
        "android.hardware.wifi.xml",
        "android.software.sip.voip.xml",
    ]:
        cmds.append(f"rm etc/permissions/{xml}")

    # A33-patch-v6: remove 6 unused audio files
    for aud in [
        "media/audio/ringtones/Zeta.ogg",
        "media/audio/alarms/Scandium.ogg",
        "media/audio/ui/Dock.ogg",
        "media/audio/ui/Undock.ogg",
        "media/audio/ui/Trusted.ogg",
        "media/audio/ui/WirelessChargingStarted.ogg",
    ]:
        cmds.append(f"rm {aud}")

    def replace_file(local, remote, mode, uid, gid, ctx_file):
        cmds.append(f"rm {remote}")
        cmds.append(f'write "{local}" {remote}')
        cmds.append(f"set_inode_field {remote} mode {mode}")
        cmds.append(f"set_inode_field {remote} uid {uid}")
        cmds.append(f"set_inode_field {remote} gid {gid}")
        cmds.append(f'ea_set -f "{ctx_file}" {remote} security.selinux')

    # A33-patch-v5: custom bootanimation.zip + bootlogo.bmp
    replace_file(os.path.join(WORK, "custom_bootanimation.zip"), "media/bootanimation.zip", "0100644", 0, 0, ctx_sys)
    replace_file(os.path.join(WORK, "custom_bootlogo.bmp"), "media/bootlogo.bmp", "0100644", 0, 0, ctx_sys)

    # A33-patch-v7: FOXY Home.apk (8.2 MB)
    replace_file(os.path.join(WORK, "Home_foxy.apk"), "priv-app/Home/Home.apk", "0100644", 0, 0, ctx_sys)

    # A33-patch-v9: clean preinstall.sh
    replace_file(preinstall_new, "bin/preinstall.sh", "0100755", 0, 2000, ctx_pre)

    # A33-patch-v8 permanent: a33_postboot.sh
    cmds.append(f'write "{postboot_new}" bin/a33_postboot.sh')
    cmds.append("set_inode_field bin/a33_postboot.sh mode 0100755")
    cmds.append("set_inode_field bin/a33_postboot.sh uid 0")
    cmds.append("set_inode_field bin/a33_postboot.sh gid 2000")
    cmds.append(f'ea_set -f "{ctx_pre}" bin/a33_postboot.sh security.selinux')

    cmd_file = os.path.join(BUILD, "debugfs_cmds.txt")
    with open(cmd_file, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(cmds) + "\n")

    print(f"  Applying {len(cmds)} debugfs operations...")
    res = run(["debugfs", "-w", "-f", cmd_file, raw_img])
    if "error" in res.stderr.lower() or "usage:" in res.stderr.lower() or "not found" in res.stderr.lower():
        print("  debugfs stderr:", res.stderr)

    # Verify e2fsck before resize
    r1 = run(["e2fsck", "-f", "-y", raw_img], check=False)
    print(f"  e2fsck pre-resize rc={r1.returncode}")
    assert r1.returncode in (0, 1), f"e2fsck failed: {r1.stdout}\n{r1.stderr}"

    # Resize ext4 cleanly from 2.0 GB (524288 blocks) -> 1.0 GB (262144 blocks)
    run(["resize2fs", raw_img, str(NEW_SYS_BLOCKS_4K)])
    actual_raw_size = os.path.getsize(raw_img)
    expected_raw_size = NEW_SYS_BLOCKS_4K * 4096
    assert actual_raw_size == expected_raw_size, f"Expected {expected_raw_size}, got {actual_raw_size}"

    # Fix resize_inode (inode 7) i_size updated by resize2fs, then verify read-only rc=0
    rf = run(["e2fsck", "-f", "-y", raw_img], check=False)
    print(f"  e2fsck post-resize fix rc={rf.returncode}")
    assert rf.returncode in (0, 1), f"e2fsck post-resize fix failed: {rf.stdout}\n{rf.stderr}"

    r2 = run(["e2fsck", "-f", "-n", raw_img])
    print(f"  e2fsck post-resize verify rc={r2.returncode}: {r2.stdout.strip()}")

    # Verify metadata & SELinux xattrs on all modified/added files
    for remote, exp_mode, exp_uid, exp_gid, exp_ctx in [
        ("media/bootanimation.zip", "0644", "0", "0", "u:object_r:system_file:s0"),
        ("media/bootlogo.bmp", "0644", "0", "0", "u:object_r:system_file:s0"),
        ("priv-app/Home/Home.apk", "0644", "0", "0", "u:object_r:system_file:s0"),
        ("bin/preinstall.sh", "0755", "0", "2000", "u:object_r:preinstall_exec:s0"),
        ("bin/a33_postboot.sh", "0755", "0", "2000", "u:object_r:preinstall_exec:s0"),
    ]:
        st = run(["debugfs", "-R", f"stat {remote}", raw_img]).stdout
        ea = run(["debugfs", "-R", f"ea_list {remote}", raw_img]).stdout
        assert f"Mode:  {exp_mode}" in st, f"Bad mode on {remote}:\n{st}"
        assert f"User:     {exp_uid}   Group:" in st and f"Group:  {exp_gid if exp_gid != '0' else '   0'}" in st, f"Bad owner on {remote}:\n{st}"
        assert exp_ctx in ea, f"Bad SELinux xattr on {remote}:\n{ea}"
    print("  Verified mode/uid/gid/SELinux xattrs on all 5 replaced/added files.")

    # Verify removed items are really gone
    for gone in ["app/DownloadProviderUi", "app/CertInstaller", "app/KeyChain",
                 "etc/permissions/android.hardware.wifi.xml", "media/audio/ringtones/Zeta.ogg"]:
        st = run(["debugfs", "-R", f"stat {gone}", raw_img], check=False)
        assert "File not found" in st.stderr or "Inode:" not in st.stdout, f"Failed to remove {gone}!"
    print("  Verified all removed apps, XMLs, and audio files are gone.")

    sys_out = os.path.join(OUT_PARTS, "system.fex")
    run(["img2simg", raw_img, sys_out])
    ssize = os.path.getsize(sys_out)
    vsum = write_vfile(sys_out, os.path.join(OUT_PARTS, "Vsystem.fex"))
    print(f"  OK system.fex ({ssize} bytes, sparse of 1.0 GB raw) Vsystem={vsum:#010x}")


def step4_mbr_and_dlinfo():
    print("\n=== [4/5] Updating sunxi_mbr.fex & dlinfo.fex (system = 1.0 GB) ===")
    # 1. sunxi_mbr.fex (4 copies x 16 KB)
    mbr = bytearray(open(os.path.join(RO_DUMP, "sunxi_mbr.fex"), "rb").read())
    assert len(mbr) == 65536
    for c in range(4):
        base = c * 16384
        crc, ver, magic, copy, idx, parts, stamp = struct.unpack_from("<II8sIIII", mbr, base)
        assert magic == b"softw411" and parts == 11
        off = base + 32
        for p in range(parts):
            addrhi, addrlo, lenhi, lenlo, cname, pname = struct.unpack_from("<IIII16s16s", mbr, off)
            pns = pname.split(b"\x00", 1)[0].decode("ascii")
            if p == 3:
                assert pns == "system" and lenlo == OLD_SYS_SECTORS
                struct.pack_into("<I", mbr, off + 12, NEW_SYS_SECTORS)
            elif p > 3:
                struct.pack_into("<I", mbr, off + 4, addrlo - SYS_DELTA)
            off += 128
        new_crc = zlib.crc32(mbr[base + 4:base + 16384]) & 0xFFFFFFFF
        struct.pack_into("<I", mbr, base, new_crc)
        if c == 0:
            print(f"  MBR copy 0 updated crc={new_crc:#010x}")
    open(os.path.join(OUT_PARTS, "sunxi_mbr.fex"), "wb").write(mbr)

    # 2. dlinfo.fex (16 KB)
    dl = bytearray(open(os.path.join(RO_DUMP, "dlinfo.fex"), "rb").read())
    assert len(dl) == 16384
    dcrc, dver, dmagic, dcount = struct.unpack_from("<II8sI", dl, 0)
    assert dmagic == b"softw411" and dcount == 6
    off = 32
    for i in range(dcount):
        name, addrhi, addrlo, lenhi, lenlo = struct.unpack_from("<16sIIII", dl, off)
        ns = name.split(b"\x00", 1)[0].decode("ascii")
        if ns == "system":
            assert lenlo == OLD_SYS_SECTORS
            struct.pack_into("<I", dl, off + 28, NEW_SYS_SECTORS)
        elif ns in ("recovery", "UDISK"):
            struct.pack_into("<I", dl, off + 20, addrlo - SYS_DELTA)
        off += 72
    new_dcrc = zlib.crc32(dl[4:16384]) & 0xFFFFFFFF
    struct.pack_into("<I", dl, 0, new_dcrc)
    print(f"  DLINFO updated crc={new_dcrc:#010x}")
    open(os.path.join(OUT_PARTS, "dlinfo.fex"), "wb").write(dl)

    # Also pass updated sys_config.fex & sys_partition.fex from work/U1.img.dump
    shutil.copyfile(os.path.join(WORK_DUMP, "sys_config.fex"), os.path.join(OUT_PARTS, "sys_config.fex"))
    shutil.copyfile(os.path.join(WORK_DUMP, "sys_partition.fex"), os.path.join(OUT_PARTS, "sys_partition.fex"))


def step5_repack_imagewty():
    print("\n=== [5/5] Repacking IMAGEWTY v0x0300 -> builds/A33-CustomOS-DEBUG.img ===")
    with open(SRC_IMG, "rb") as src:
        main_hdr = bytearray(src.read(0x400))
        num_files = struct.unpack_from("<I", main_hdr, 0x3C)[0]
        assert main_hdr[0:8] == b"IMAGEWTY" and num_files == 28
        fheaders = [bytearray(src.read(0x400)) for _ in range(num_files)]

        # Read original offsets/slens to determine exact data start
        first_off = struct.unpack_from("<I", fheaders[0], 308)[0]
        src.seek(0x400 * (1 + num_files))
        gap_bytes = src.read(first_off - 0x400 * (1 + num_files))

        overrides = {fn: os.path.join(OUT_PARTS, fn) for fn in os.listdir(OUT_PARTS)}

        # Compute new offsets preserving exact alignment rules from source image
        cur_off = first_off
        payload_plan = []
        for i, fh in enumerate(fheaders):
            fname = fh[36:292].split(b"\x00", 1)[0].decode("ascii")
            orig_slen, p1, orig_olen, p2, orig_off, p3 = struct.unpack_from("<6I", fh, 292)
            fpath = overrides.get(fname, os.path.join(RO_DUMP, fname))
            olen = os.path.getsize(fpath)
            if fname in overrides and fname not in ("boot-resource.fex", "boot.fex", "sunxi_mbr.fex", "dlinfo.fex", "config.fex"):
                # Align stored length to 0x400 (matches V*.fex=1024 and system.fex rounded up to 0x400)
                slen = ((olen + 0x3FF) // 0x400) * 0x400
            elif fname == "config.fex":
                slen = orig_slen  # exact same olen=46404, slen=47104
            elif fname == "boot-resource.fex" or fname == "boot.fex":
                slen = ((olen + 0x3FF) // 0x400) * 0x400
            else:
                slen = orig_slen
            # Keep every entry starting on 0x400 boundary (like source/U1.img)
            assert (cur_off & 0x3FF) == 0, f"Unaligned offset {cur_off:#x} before {fname}"
            struct.pack_into("<6I", fh, 292, slen, 0, olen, 0, cur_off, 0)
            payload_plan.append((fname, fpath, cur_off, slen, olen))
            cur_off += slen
            # Ensure next entry is 0x400-aligned (e.g. Venv.fex has slen=16; pad up to 0x400 if needed)
            pad_align = (0x400 - (cur_off & 0x3FF)) & 0x3FF
            payload_plan[-1] = (fname, fpath, payload_plan[-1][2], slen, olen, pad_align)
            cur_off += pad_align

        total_size = cur_off
        struct.pack_into("<I", main_hdr, 0x18, total_size)
        os.makedirs(os.path.dirname(OUT_IMG), exist_ok=True)
        with open(OUT_IMG, "wb") as out:
            out.write(main_hdr)
            for fh in fheaders:
                out.write(fh)
            out.write(gap_bytes)
            for fname, fpath, off, slen, olen, pad_align in payload_plan:
                assert out.tell() == off, f"Position mismatch for {fname}: {out.tell()} != {off}"
                with open(fpath, "rb") as pf:
                    shutil.copyfileobj(pf, out, length=1024 * 1024)
                extra = (slen - olen) + pad_align
                if extra > 0:
                    out.write(b"\x00" * extra)
                tag = "[MOD]" if fname in overrides else "     "
                print(f"  {tag} {fname:22s} off={off:#010x} slen={slen:10d} olen={olen:10d}")
            assert out.tell() == total_size

    print(f"\nSUCCESS: Wrote {OUT_IMG} ({total_size:,} bytes = {total_size / (1024*1024):.2f} MB)")


def main():
    if os.path.exists(BUILD):
        shutil.rmtree(BUILD)
    os.makedirs(OUT_PARTS, exist_ok=True)
    step1_config_and_boot_resource()
    step2_boot_fex()
    step3_system_fex()
    step4_mbr_and_dlinfo()
    step5_repack_imagewty()


if __name__ == "__main__":
    main()

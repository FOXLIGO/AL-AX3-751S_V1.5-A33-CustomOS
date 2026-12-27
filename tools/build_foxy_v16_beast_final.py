#!/usr/bin/env python3
"""Build Golden Master PhoenixSuit image: FOXY-OS-V16-BEAST-FINAL.img."""
import hashlib
import os
import shutil
import struct
import subprocess

ROOT = "/mnt/e/tab work"
BASE_IMG = os.path.join(ROOT, "builds/FOXY-OS-v1.0.6-RAM552-V3.img")
BOOT_V16 = os.path.join(ROOT, "builds/boot_custom_v16_beast.fex")
TC_APK = "/mnt/e/GEMINI APP/perf app/release/ThermalControl-v1.4.0-release.apk"
OUT_IMG = os.path.join(ROOT, "builds/FOXY-OS-V16-BEAST-FINAL.img")

EXPECTED_BOOT_SHA = "e8d595b2a9c8418177608294995c7299008baf0a9b20f6bfa82b351dba414758"
EXPECTED_BOOT_SIZE = 13713408
EXPECTED_TC_SHA = "9e2aaaf51c86bb9bca41285f4b9734493dcc3cdad8d688d38a04c8c8879959f4"
EXPECTED_TC_SIZE = 80375

WORK = os.path.join(ROOT, "work/final_v16_pack")
BUILD = "/tmp/foxy_v16_beast_final"
PARTS = os.path.join(BUILD, "parts")


def run(cmd, check=True):
    print(f"  $ {cmd}", flush=True)
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and res.returncode != 0:
        print("STDOUT:", res.stdout, flush=True)
        print("STDERR:", res.stderr, flush=True)
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd}")
    return res


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(4 * 1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def allwinner_addsum(path):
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


def write_vfile(data_path, v_path):
    s = allwinner_addsum(data_path)
    with open(v_path, "wb") as f:
        f.write(struct.pack("<I", s))
    return s


def read_imagewty_entries(img_path):
    entries = {}
    with open(img_path, "rb") as f:
        main_hdr = f.read(0x400)
        assert main_hdr[:8] == b"IMAGEWTY", f"Bad magic: {main_hdr[:8]}"
        num_files = struct.unpack_from("<I", main_hdr, 0x3C)[0]
        for i in range(num_files):
            fh = f.read(0x400)
            fname = fh[36:292].split(b"\x00", 1)[0].decode("ascii", "replace")
            slen, _, olen, _, off, _ = struct.unpack_from("<6I", fh, 292)
            entries[fname] = (i, off, slen, olen)
    return num_files, entries


def extract_entry(img_path, off, olen, out_path):
    with open(img_path, "rb") as src, open(out_path, "wb") as dst:
        src.seek(off)
        rem = olen
        while rem > 0:
            c = src.read(min(rem, 4 * 1024 * 1024))
            dst.write(c)
            rem -= len(c)


def main():
    print("=== [1/6] Pre-Flight Input Verification ===", flush=True)
    for p in (BASE_IMG, BOOT_V16, TC_APK):
        assert os.path.isfile(p), f"Missing input: {p}"

    base_size = os.path.getsize(BASE_IMG)
    base_sha = sha256_file(BASE_IMG)
    boot_size = os.path.getsize(BOOT_V16)
    boot_sha = sha256_file(BOOT_V16)
    tc_size = os.path.getsize(TC_APK)
    tc_sha = sha256_file(TC_APK)

    print(f"BASE_IMG: {BASE_IMG} ({base_size:,} B) SHA256={base_sha}", flush=True)
    print(f"BOOT_V16: {BOOT_V16} ({boot_size:,} B) SHA256={boot_sha}", flush=True)
    print(f"TC_APK:   {TC_APK} ({tc_size:,} B) SHA256={tc_sha}", flush=True)

    assert boot_size == EXPECTED_BOOT_SIZE, f"boot_v16 size mismatch: {boot_size}"
    assert boot_sha == EXPECTED_BOOT_SHA, f"boot_v16 SHA mismatch: {boot_sha}"
    assert tc_size == EXPECTED_TC_SIZE, f"TC APK size mismatch: {tc_size}"
    assert tc_sha == EXPECTED_TC_SHA, f"TC APK SHA mismatch: {tc_sha}"

    with open(BOOT_V16, "rb") as f:
        assert f.read(8) == b"ANDROID!", "boot_custom_v16_beast.fex bad ANDROID! magic"
    print("PREFLIGHT=PASS", flush=True)

    print("=== [2/6] Unpack Base .img into Clean Workspace ===", flush=True)
    if os.path.exists(WORK):
        shutil.rmtree(WORK)
    os.makedirs(WORK, exist_ok=True)
    if os.path.exists(BUILD):
        shutil.rmtree(BUILD)
    os.makedirs(PARTS, exist_ok=True)

    num_files, entries = read_imagewty_entries(BASE_IMG)
    print(f"IMAGEWTY entries: {num_files}", flush=True)
    for key in ("boot.fex", "system.fex", "u-boot.fex", "config.fex", "sys_config.fex", "boot0_nand.fex"):
        if key in entries:
            idx, off, slen, olen = entries[key]
            print(f"  [{idx:2d}] {key:18s} off={off:#010x} slen={slen:10d} olen={olen:10d}", flush=True)
            extract_entry(BASE_IMG, off, olen, os.path.join(WORK, key))
    for req in ("boot.fex", "system.fex", "u-boot.fex"):
        assert os.path.isfile(os.path.join(WORK, req)), f"Missing {req} in base image"
    assert os.path.isfile(os.path.join(WORK, "config.fex")) or os.path.isfile(os.path.join(WORK, "sys_config.fex")), \
        "Missing config.fex / sys_config.fex in base image"

    uboot_base_sha = sha256_file(os.path.join(WORK, "u-boot.fex"))
    cfg_name = "config.fex" if os.path.isfile(os.path.join(WORK, "config.fex")) else "sys_config.fex"
    cfg_base_sha = sha256_file(os.path.join(WORK, cfg_name))
    print(f"BASE u-boot.fex SHA256={uboot_base_sha}", flush=True)
    print(f"BASE {cfg_name} SHA256={cfg_base_sha}", flush=True)

    # Check dram_clk in sys_config.fex if present, or via bin2fex on config.fex
    if os.path.isfile(os.path.join(WORK, "sys_config.fex")):
        with open(os.path.join(WORK, "sys_config.fex"), "r", errors="ignore") as f:
            for line in f:
                if line.strip().startswith("dram_clk"):
                    print(f"  BASE sys_config.fex: {line.strip()}", flush=True)
    if os.path.isfile(os.path.join(WORK, "config.fex")):
        res = run(f'bin2fex "{os.path.join(WORK, "config.fex")}" "{BUILD}/base_cfg.fex" 2>/dev/null', check=False)
        if res.returncode == 0 and os.path.isfile(f"{BUILD}/base_cfg.fex"):
            with open(f"{BUILD}/base_cfg.fex", "r", errors="ignore") as f:
                for line in f:
                    if line.strip().startswith("dram_clk"):
                        print(f"  BASE config.fex: {line.strip()}", flush=True)

    print("=== [3/6] Replace boot.fex with FoxyKernel V16 BEAST ===", flush=True)
    new_boot = os.path.join(PARTS, "boot.fex")
    shutil.copyfile(BOOT_V16, new_boot)
    assert sha256_file(new_boot) == EXPECTED_BOOT_SHA
    assert os.path.getsize(new_boot) == EXPECTED_BOOT_SIZE
    vboot_sum = write_vfile(new_boot, os.path.join(PARTS, "Vboot.fex"))
    print(f"STAGED boot.fex SHA256={EXPECTED_BOOT_SHA} Vboot.fex=0x{vboot_sum:08X}", flush=True)

    print("=== [4/6] Inject ThermalControl v1.4.0 into system.fex ===", flush=True)
    sys_src = os.path.join(WORK, "system.fex")
    sys_raw = os.path.join(BUILD, "system.ext4")
    with open(sys_src, "rb") as f:
        sys_magic = f.read(4)
    is_sparse = (sys_magic == b"\x3a\xff\x26\xed")
    print(f"system.fex is_sparse={is_sparse} (magic={sys_magic.hex()})", flush=True)
    if is_sparse:
        run(f'simg2img "{sys_src}" "{sys_raw}"')
    else:
        shutil.copyfile(sys_src, sys_raw)

    # Record untouched mali.ko and foxy_display before edit
    mali_before = os.path.join(BUILD, "mali_before.ko")
    run(f'debugfs -R "dump /vendor/modules/mali.ko {mali_before}" "{sys_raw}"', check=False)
    mali_before_sha = sha256_file(mali_before) if os.path.isfile(mali_before) and os.path.getsize(mali_before) > 0 else "MISSING"
    print(f"BEFORE /vendor/modules/mali.ko SHA256={mali_before_sha}", flush=True)

    foxy_disp_stat = run(f'debugfs -R "stat /xbin/foxy_display" "{sys_raw}"', check=False).stdout
    print("BEFORE /xbin/foxy_display:\n" + "\n".join(foxy_disp_stat.splitlines()[:6]), flush=True)

    tc_dir_ls = run(f'debugfs -R "ls -l /app/ThermalControl" "{sys_raw}"', check=False).stdout
    print("BEFORE /app/ThermalControl:\n" + tc_dir_ls.strip(), flush=True)

    cmds = []
    # Ensure directory exists if somehow absent
    if "ThermalControl.apk" not in tc_dir_ls:
        cmds.append("mkdir /app/ThermalControl")
        cmds.append("sif /app/ThermalControl mode 040755")
        cmds.append("sif /app/ThermalControl uid 0")
        cmds.append("sif /app/ThermalControl gid 0")
        cmds.append('ea_set /app/ThermalControl security.selinux "u:object_r:system_file:s0\\000"')

    # Remove any stale oat / odex inside /app/ThermalControl/
    for line in tc_dir_ls.splitlines():
        parts = line.split()
        if not parts:
            continue
        name = parts[-1]
        if name in (".", ".."):
            continue
        if name == "oat" or name.endswith(".odex"):
            print(f"  Removing stale: /app/ThermalControl/{name}", flush=True)
            if name == "oat":
                oat_ls = run(f'debugfs -R "ls -l /app/ThermalControl/oat" "{sys_raw}"', check=False).stdout
                for ol in oat_ls.splitlines():
                    op = ol.split()
                    if op and op[-1] not in (".", ".."):
                        sub = op[-1]
                        sub_ls = run(f'debugfs -R "ls -l /app/ThermalControl/oat/{sub}" "{sys_raw}"', check=False).stdout
                        for sl in sub_ls.splitlines():
                            sp = sl.split()
                            if sp and sp[-1] not in (".", ".."):
                                cmds.append(f"rm /app/ThermalControl/oat/{sub}/{sp[-1]}")
                        cmds.append(f"rmdir /app/ThermalControl/oat/{sub}")
                cmds.append("rmdir /app/ThermalControl/oat")
            else:
                cmds.append(f"rm /app/ThermalControl/{name}")

    # Replace ThermalControl.apk cleanly
    if "ThermalControl.apk" in tc_dir_ls:
        cmds.append("rm /app/ThermalControl/ThermalControl.apk")
    cmds += [
        f'write "{TC_APK}" /app/ThermalControl/ThermalControl.apk',
        "sif /app/ThermalControl/ThermalControl.apk mode 0100644",
        "sif /app/ThermalControl/ThermalControl.apk uid 0",
        "sif /app/ThermalControl/ThermalControl.apk gid 0",
        'ea_set /app/ThermalControl/ThermalControl.apk security.selinux "u:object_r:system_file:s0\\000"',
    ]

    cf = os.path.join(BUILD, "inject_tc.txt")
    with open(cf, "w") as f:
        f.write("\n".join(cmds) + "\n")
    run(f'debugfs -w -f "{cf}" "{sys_raw}"')

    # Verify inside modified raw ext4 image
    tc_verify = os.path.join(BUILD, "tc_after.apk")
    run(f'debugfs -R "dump /app/ThermalControl/ThermalControl.apk {tc_verify}" "{sys_raw}"')
    tc_after_sha = sha256_file(tc_verify)
    tc_after_size = os.path.getsize(tc_verify)
    assert tc_after_sha == EXPECTED_TC_SHA, f"Injected TC APK SHA mismatch: {tc_after_sha}"
    assert tc_after_size == EXPECTED_TC_SIZE, f"Injected TC APK size mismatch: {tc_after_size}"
    print(f"VERIFIED /app/ThermalControl/ThermalControl.apk: {tc_after_size:,} B SHA256={tc_after_sha}", flush=True)

    mali_after = os.path.join(BUILD, "mali_after.ko")
    run(f'debugfs -R "dump /vendor/modules/mali.ko {mali_after}" "{sys_raw}"', check=False)
    mali_after_sha = sha256_file(mali_after) if os.path.isfile(mali_after) and os.path.getsize(mali_after) > 0 else "MISSING"
    assert mali_after_sha == mali_before_sha, "mali.ko changed!"
    print(f"VERIFIED /vendor/modules/mali.ko UNTOUCHED SHA256={mali_after_sha}", flush=True)

    # Run e2fsck -f -y
    res = run(f'e2fsck -f -y "{sys_raw}"', check=False)
    print(f"E2FSCK_RC={res.returncode}", flush=True)
    if res.returncode not in (0, 1):
        print(res.stdout, res.stderr, flush=True)
        raise RuntimeError(f"e2fsck failed with rc={res.returncode}")

    new_sys = os.path.join(PARTS, "system.fex")
    if is_sparse:
        run(f'img2simg "{sys_raw}" "{new_sys}"')
    else:
        shutil.copyfile(sys_raw, new_sys)
    vsys_sum = write_vfile(new_sys, os.path.join(PARTS, "Vsystem.fex"))
    print(f"STAGED system.fex ({os.path.getsize(new_sys):,} B) Vsystem.fex=0x{vsys_sum:08X}", flush=True)

    print("=== [5/6] Repack IMAGEWTY -> FOXY-OS-V16-BEAST-FINAL.img ===", flush=True)
    overrides = {fn: os.path.join(PARTS, fn) for fn in os.listdir(PARTS)}
    with open(BASE_IMG, "rb") as src:
        main_hdr = bytearray(src.read(0x400))
        nf = struct.unpack_from("<I", main_hdr, 0x3C)[0]
        fheaders = [bytearray(src.read(0x400)) for _ in range(nf)]
        first_off = struct.unpack_from("<I", fheaders[0], 308)[0]
        src.seek(0x400 * (1 + nf))
        gap_bytes = src.read(first_off - 0x400 * (1 + nf))
        cur_off = first_off
        plan = []
        for fh in fheaders:
            fname = fh[36:292].split(b"\x00", 1)[0].decode("ascii")
            orig_slen, _, orig_olen, _, orig_off, _ = struct.unpack_from("<6I", fh, 292)
            if fname in overrides:
                fpath = overrides[fname]
                olen = os.path.getsize(fpath)
                slen = ((olen + 0x3FF) // 0x400) * 0x400
                plan.append((fname, fpath, 0, cur_off, slen, olen))
            else:
                plan.append((fname, None, orig_off, cur_off, orig_slen, orig_olen))
                slen, olen = orig_slen, orig_olen
            struct.pack_into("<6I", fh, 292, slen, 0, olen, 0, cur_off, 0)
            cur_off += slen
        total_size = cur_off
        struct.pack_into("<I", main_hdr, 0x18, total_size)
        with open(OUT_IMG, "wb") as out:
            out.write(main_hdr)
            for fh in fheaders:
                out.write(fh)
            out.write(gap_bytes)
            for fname, fpath, orig_off, dst_off, slen, olen in plan:
                assert out.tell() == dst_off, f"Offset mismatch at {fname}"
                if fpath is not None:
                    with open(fpath, "rb") as pf:
                        shutil.copyfileobj(pf, out, length=1024 * 1024)
                else:
                    src.seek(orig_off)
                    rem = olen
                    while rem > 0:
                        c = src.read(min(rem, 1024 * 1024))
                        out.write(c)
                        rem -= len(c)
                if slen > olen:
                    out.write(b"\x00" * (slen - olen))

    print("=== [6/6] Post-Pack Integrity Check ===", flush=True)
    out_nf, out_entries = read_imagewty_entries(OUT_IMG)
    assert out_nf == num_files

    # 1. Verify boot.fex inside packed .img
    _, boff, _, bolen = out_entries["boot.fex"]
    b_chk = os.path.join(BUILD, "verify_boot.fex")
    extract_entry(OUT_IMG, boff, bolen, b_chk)
    b_chk_sha = sha256_file(b_chk)
    assert b_chk_sha == EXPECTED_BOOT_SHA, f"Packed boot.fex SHA mismatch: {b_chk_sha}"
    print(f"CHECK boot.fex:  SHA256={b_chk_sha} (PASS)", flush=True)

    # 2. Verify u-boot.fex untouched
    _, uoff, _, uolen = out_entries["u-boot.fex"]
    u_chk = os.path.join(BUILD, "verify_uboot.fex")
    extract_entry(OUT_IMG, uoff, uolen, u_chk)
    u_chk_sha = sha256_file(u_chk)
    assert u_chk_sha == uboot_base_sha, "u-boot.fex changed!"
    print(f"CHECK u-boot.fex: UNTOUCHED SHA256={u_chk_sha} (PASS)", flush=True)

    # 3. Verify config.fex / sys_config.fex untouched
    _, coff, _, colen = out_entries[cfg_name]
    c_chk = os.path.join(BUILD, f"verify_{cfg_name}")
    extract_entry(OUT_IMG, coff, colen, c_chk)
    c_chk_sha = sha256_file(c_chk)
    assert c_chk_sha == cfg_base_sha, f"{cfg_name} changed!"
    print(f"CHECK {cfg_name}: UNTOUCHED SHA256={c_chk_sha} (PASS)", flush=True)

    # 4. Verify ThermalControl-v1.4.0 inside packed system.fex
    _, soff, _, solen = out_entries["system.fex"]
    s_chk_simg = os.path.join(BUILD, "verify_system.simg")
    s_chk_raw = os.path.join(BUILD, "verify_system.ext4")
    extract_entry(OUT_IMG, soff, solen, s_chk_simg)
    if is_sparse:
        run(f'simg2img "{s_chk_simg}" "{s_chk_raw}"')
    else:
        shutil.copyfile(s_chk_simg, s_chk_raw)
    tc_final = os.path.join(BUILD, "verify_tc_final.apk")
    run(f'debugfs -R "dump /app/ThermalControl/ThermalControl.apk {tc_final}" "{s_chk_raw}"')
    tc_final_size = os.path.getsize(tc_final)
    tc_final_sha = sha256_file(tc_final)
    assert tc_final_size == EXPECTED_TC_SIZE and tc_final_sha == EXPECTED_TC_SHA
    print(f"CHECK ThermalControl.apk: {tc_final_size:,} B SHA256={tc_final_sha} (PASS)", flush=True)

    out_bytes = os.path.getsize(OUT_IMG)
    out_sha = sha256_file(OUT_IMG)
    print("\n============================================================", flush=True)
    print("GOLDEN MASTER BUILD COMPLETE", flush=True)
    print(f"OUT_IMG: {OUT_IMG}", flush=True)
    print(f"SIZE:    {out_bytes:,} bytes ({out_bytes / (1024 * 1024):.2f} MB)", flush=True)
    print(f"SHA256:  {out_sha}", flush=True)
    print("MAGIC:   IMAGEWTY (PASS)", flush=True)
    print("PHOENIXSUIT_READINESS: PASS", flush=True)
    print("============================================================", flush=True)


if __name__ == "__main__":
    main()

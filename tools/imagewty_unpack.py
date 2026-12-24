#!/usr/bin/env python3
"""Read-only IMAGEWTY v0x0300 unpacker for Allwinner PhoenixSuit firmware images."""
import os
import struct
import sys


def unpack_imagewty(img_path: str, out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    with open(img_path, "rb") as f:
        hdr = f.read(0x400)
        magic = hdr[0:8]
        if magic != b"IMAGEWTY":
            raise ValueError(f"Unexpected magic: {magic!r}")
        hver, hsize, ram_base, ver, img_size, attr, fhdr_size = struct.unpack_from("<7I", hdr, 8)
        num_files = struct.unpack_from("<I", hdr, 0x3C)[0]
        print(f"Magic: {magic.decode()}  HeaderVer: {hver:#x}  ImageSize: {img_size}  Files: {num_files}")
        # Read actual header table starting at 0x400
        entries = []
        f.seek(0x400)
        for i in range(num_files):
            fh = f.read(0x400)
            flen, thsize = struct.unpack_from("<2I", fh, 0)
            mtype = fh[8:16].rstrip(b"\x00").decode("ascii", "replace")
            stype = fh[16:32].rstrip(b"\x00").decode("ascii", "replace")
            fname = fh[36:292].split(b"\x00", 1)[0].decode("ascii", "replace")
            slen, _, olen, _, off = struct.unpack_from("<5I", fh, 292)
            # Some v3 images store filename at offset 36 and sizes at 292; verify if valid
            if not fname or off == 0:
                # Fallback: check v3 alternate layout (maintype at 8, subtype at 16, fname at 36, len at 292)
                print(f"  [{i:2d}] SKIP/ALT mtype={mtype!r} stype={stype!r} fname={fname!r} off={off:#x} slen={slen} olen={olen}")
                continue
            entries.append((i, mtype, stype, fname, off, slen, olen))
            print(f"  [{i:2d}] {mtype:8s} {stype:16s} {fname:36s} off={off:#010x} slen={slen:10d} olen={olen:10d}")

        if not entries:
            print("No entries matched standard v3 layout.")
            return

        print(f"\nExtracting {len(entries)} files to {out_dir} ...")
        for i, mtype, stype, fname, off, slen, olen in entries:
            out_path = os.path.join(out_dir, os.path.basename(fname))
            f.seek(off)
            remaining = olen if olen > 0 else slen
            with open(out_path, "wb") as out:
                while remaining > 0:
                    chunk = f.read(min(1024 * 1024, remaining))
                    if not chunk:
                        break
                    out.write(chunk)
                    remaining -= len(chunk)
        print("Done!")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <input.img> <output_dir>")
        sys.exit(1)
    unpack_imagewty(sys.argv[1], sys.argv[2])

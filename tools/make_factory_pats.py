#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""KUBYZ BREAKER's factory patterns: the 64 patterns of a backup (tools/fm1_backup.py backup FILE --magic LBRK) as the
firmware's defaults, LZSS-packed: app/factory_pats.h. A new FM-1 and RESET ALL start with them; a saved group never
changes (app.c grp_factory).

    python3 tools/make_factory_pats.py BACKUP.fmbk app/factory_pats.h

Each object is packed on its own (a back-reference never leaves it): per group its patterns (OBJ_PG0 + g, pats.p),
the kick's notes and the HITS (OBJ_KG0 + g, pats.kn + pats.hits), the drum steps' bytes (OBJ_SG0 + g, steps.b), then
the group's drums' bars 3-4 (its part of OBJ_DX's dx.b). LZSS: a flag byte for the next eight items, its bit set a
literal byte, clear a copy of 2 bytes: offset - 1 in 12 bits (bits 4-15), length - 3 in 4 bits (bits 0-3).
"""
import struct
import sys

PG, KG, SG, DX = 5, 9, 13, 19          # the backup's object ids (app.h APP_BACKUP_OBJS order: store ids)


def objects(path):
    b = open(path, "rb").read()
    assert b[:4] == b"LBRK", "not a KUBYZ BREAKER / LOAF BREAKER backup"
    n = struct.unpack_from("<H", b, 6)[0]
    o, d = 16, {}
    for _ in range(n):
        i, ln, _c = struct.unpack_from("<HHI", b, o)
        o += 8
        d[i] = b[o:o + ln]
        o += ln
    return d


def lzss(x):
    out, i = bytearray(), 0
    while i < len(x):
        flag_at, flag = len(out), 0
        out.append(0)
        for bit in range(8):
            if i >= len(x):
                break
            best_len, best_off = 0, 0
            for j in range(max(0, i - 4096), i):
                k = 0
                while k < 18 and i + k < len(x) and x[j + k] == x[i + k]:
                    k += 1
                if k > best_len:
                    best_len, best_off = k, i - j
            if best_len >= 3:
                v = (best_off - 1) << 4 | (best_len - 3)
                out += bytes((v & 0xFF, v >> 8))
                i += best_len
            else:
                flag |= 1 << bit
                out.append(x[i])
                i += 1
        out[flag_at] = flag
    return bytes(out)


def unlzss(z, n):
    out, i = bytearray(), 0
    while len(out) < n:
        flag = z[i]
        i += 1
        for bit in range(8):
            if len(out) >= n:
                break
            if flag >> bit & 1:
                out.append(z[i])
                i += 1
            else:
                v = z[i] | z[i + 1] << 8
                i += 2
                off, ln = (v >> 4) + 1, (v & 15) + 3
                for _ in range(ln):
                    out.append(out[-off])
    return bytes(out)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    d = objects(src)
    parts = []
    dxb = d[DX][4:]                                  # (its magic left out): [NGRP][NPAT][6] uint16
    assert len(dxb) == 768
    for g in range(4):
        parts += [(f"g{g} patterns", d[PG + g]), (f"g{g} notes+hits", d[KG + g]), (f"g{g} steps", d[SG + g]),
                  (f"g{g} bars 3-4", dxb[g * 192:(g + 1) * 192])]
    blob, offs, total = bytearray(), [], 0
    for name, x in parts:
        z = lzss(x)
        assert unlzss(z, len(x)) == x, name
        offs.append((len(blob), len(x)))
        blob += z
        total += len(x)
    with open(dst, "w") as f:
        f.write("/* SPDX-License-Identifier: MPL-2.0 */\n")
        f.write(f"/* KUBYZ BREAKER's factory patterns, made by tools/make_factory_pats.py from {src.split('/')[-1]}: "
                f"{total} bytes as {len(blob)}. Regenerate it, don't edit it. */\n#pragma once\n#include <stdint.h>\n")
        f.write("/* per group g: [4g] its patterns, [4g + 1] the notes and HITS, [4g + 2] the steps' bytes, [4g + 3] dx.b[g] */\n")
        f.write("static const uint16_t FP_AT[16][2] = {" + ", ".join(f"{{{a}u, {n}u}}" for a, n in offs) + "};\n")
        f.write(f"static const uint8_t FP_Z[{len(blob)}] = {{\n")
        for k in range(0, len(blob), 24):
            f.write("    " + ", ".join(f"0x{c:02X}u" for c in blob[k:k + 24]) + ",\n")
        f.write("};\n")
    print(f"{dst}: {total} bytes as {len(blob)}")


if __name__ == "__main__":
    main()

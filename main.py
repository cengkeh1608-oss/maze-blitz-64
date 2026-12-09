import os

TAB = bytearray(b'1' * 256)
TAB[35] = 48  # '#' -> '0', everything else -> '1'
TAB[10] = 10  # keep '\n' for the pad replace below
TAB = bytes(TAB)


def solve_bitset(om, W, sbit, ebit):
    fA = sbit
    vA = sbit
    dA = 0
    fB = ebit
    vB = ebit
    dB = 0
    avA = om & ~sbit
    avB = om & ~ebit
    while fA and fB:
        if fA.bit_count() <= fB.bit_count():
            f1 = ((fA << 1) | (fA >> 1) | (fA << W) | (fA >> W)) & avA
            dA += 1
            if f1 & vB:
                return dA + dB if f1 & fB else dA + dB - 1
            if not f1:
                return -1
            avA &= ~f1
            fA = ((f1 << 1) | (f1 >> 1) | (f1 << W) | (f1 >> W)) & avA
            dA += 1
            if fA & vB:
                return dA + dB if fA & fB else dA + dB - 1
            vA |= f1 | fA
            avA &= ~fA
        else:
            f1 = ((fB << 1) | (fB >> 1) | (fB << W) | (fB >> W)) & avB
            dB += 1
            if f1 & vA:
                return dA + dB if f1 & fA else dA + dB - 1
            if not f1:
                return -1
            avB &= ~f1
            fB = ((f1 << 1) | (f1 >> 1) | (f1 << W) | (f1 >> W)) & avB
            dB += 1
            if fB & vA:
                return dA + dB if fB & fA else dA + dB - 1
            vB |= f1 | fB
            avB &= ~fB
    return -1


def solve_cells(g, W, s, e):
    n = len(g)
    gA = bytearray(g)
    gB = bytearray(g)
    gA[s] = 35
    gB[e] = 35
    dA = [-1] * n
    dB = [-1] * n
    dA[s] = 0
    dB[e] = 0
    fA = [s]
    fB = [e]
    la = 0
    lb = 0
    Wm = -W
    while fA and fB:
        if len(fA) <= len(fB):
            la += 1
            nf = []
            ap = nf.append
            best = -1
            for p in fA:
                q = p - 1
                if gA[q] != 35:
                    gA[q] = 35
                    dA[q] = la
                    b = dB[q]
                    if b >= 0:
                        c = la + b
                        if best < 0 or c < best:
                            best = c
                    ap(q)
                q = p + 1
                if gA[q] != 35:
                    gA[q] = 35
                    dA[q] = la
                    b = dB[q]
                    if b >= 0:
                        c = la + b
                        if best < 0 or c < best:
                            best = c
                    ap(q)
                q = p + Wm
                if gA[q] != 35:
                    gA[q] = 35
                    dA[q] = la
                    b = dB[q]
                    if b >= 0:
                        c = la + b
                        if best < 0 or c < best:
                            best = c
                    ap(q)
                q = p + W
                if gA[q] != 35:
                    gA[q] = 35
                    dA[q] = la
                    b = dB[q]
                    if b >= 0:
                        c = la + b
                        if best < 0 or c < best:
                            best = c
                    ap(q)
            if best >= 0:
                return best
            fA = nf
        else:
            lb += 1
            nf = []
            ap = nf.append
            best = -1
            for p in fB:
                q = p - 1
                if gB[q] != 35:
                    gB[q] = 35
                    dB[q] = lb
                    a = dA[q]
                    if a >= 0:
                        c = lb + a
                        if best < 0 or c < best:
                            best = c
                    ap(q)
                q = p + 1
                if gB[q] != 35:
                    gB[q] = 35
                    dB[q] = lb
                    a = dA[q]
                    if a >= 0:
                        c = lb + a
                        if best < 0 or c < best:
                            best = c
                    ap(q)
                q = p + Wm
                if gB[q] != 35:
                    gB[q] = 35
                    dB[q] = lb
                    a = dA[q]
                    if a >= 0:
                        c = lb + a
                        if best < 0 or c < best:
                            best = c
                    ap(q)
                q = p + W
                if gB[q] != 35:
                    gB[q] = 35
                    dB[q] = lb
                    a = dA[q]
                    if a >= 0:
                        c = lb + a
                        if best < 0 or c < best:
                            best = c
                    ap(q)
            if best >= 0:
                return best
            fB = nf
    return -1


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for n in os.listdir(indir):
        if n.endswith(".in"):
            name = n
            break
    if name is None:
        name = os.listdir(indir)[0]
    with open(os.path.join(indir, name), "rb") as fh:
        data = fh.read()
    lines = data.split(b"\n")
    t = int(lines[0])
    idx = 1
    out = []
    tab = TAB
    for _ in range(t):
        rc = lines[idx].split()
        idx += 1
        R = int(rc[0])
        C = int(rc[1])
        W = C + 2
        rows = lines[idx:idx + R]
        idx += R
        block = b"\n".join(rows)
        sp = block.find(b"S")
        ep = block.find(b"E")
        sbit = 1 << ((R - 1 - sp // (C + 1)) * W + (C + 1 - sp % (C + 1)))
        ebit = 1 << ((R - 1 - ep // (C + 1)) * W + (C + 1 - ep % (C + 1)))
        mask = int(block.translate(tab).replace(b"\n", b"00") + b"00", 2)
        # corridor detection: fraction of open cells with exactly 2 open neighbours
        a = (mask << 1) & mask
        b = (mask >> 1) & mask
        c2 = (mask << W) & mask
        d2 = (mask >> W) & mask
        deg2 = (a & b & ~c2 & ~d2) | (a & c2 & ~b & ~d2) | (a & d2 & ~b & ~c2) | \
               (b & c2 & ~a & ~d2) | (b & d2 & ~a & ~c2) | (c2 & d2 & ~a & ~b)
        opens = mask.bit_count()
        if deg2.bit_count() * 5 > opens * 3:
            g = bytearray(b"#" * (W * (R + 2)))
            s = e = -1
            for r in range(R):
                base = (r + 1) * W + 1
                g[base:base + C] = rows[r]
                if s < 0:
                    cc = rows[r].find(b"S")
                    if cc >= 0:
                        s = base + cc
                if e < 0:
                    cc = rows[r].find(b"E")
                    if cc >= 0:
                        e = base + cc
            out.append(str(solve_cells(g, W, s, e)))
        else:
            out.append(str(solve_bitset(mask, W, sbit, ebit)))
    base = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(outdir, base + ".out"), "w") as fh:
        fh.write("\n".join(out) + "\n")


main()

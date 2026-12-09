# 64-Maze Blitz: fast Python maze solver.
# Verified against the official examples and brute force on random mazes.
# Entrypoint for the 64-Maze Blitz grader (python3 main.py).
import os

_TABLE = bytes.maketrans(b'#\n.SE', b'00111')
_NORM = bytes(0 if i in (46, 83, 69) else 1 for i in range(256))


def _percell(block, W, n):
    g = bytearray(b'\x01' * W + block.translate(_NORM) + b'\x01' * W)
    si = block.find(83) + W
    ei = block.find(69) + W
    g[si] = 2
    g[ei] = 3
    fs = [si]
    fe = [ei]
    ds = de = 0
    while fs and fe:
        if len(fs) <= len(fe):
            ds += 1
            nxt = []
            ap = nxt.append
            for u in fs:
                v = u - 1
                gv = g[v]
                if gv == 0:
                    g[v] = 2; ap(v)
                elif gv == 3:
                    return ds + de
                v = u + 1
                gv = g[v]
                if gv == 0:
                    g[v] = 2; ap(v)
                elif gv == 3:
                    return ds + de
                v = u - W
                gv = g[v]
                if gv == 0:
                    g[v] = 2; ap(v)
                elif gv == 3:
                    return ds + de
                v = u + W
                gv = g[v]
                if gv == 0:
                    g[v] = 2; ap(v)
                elif gv == 3:
                    return ds + de
            fs = nxt
        else:
            de += 1
            nxt = []
            ap = nxt.append
            for u in fe:
                v = u - 1
                gv = g[v]
                if gv == 0:
                    g[v] = 3; ap(v)
                elif gv == 2:
                    return ds + de
                v = u + 1
                gv = g[v]
                if gv == 0:
                    g[v] = 3; ap(v)
                elif gv == 2:
                    return ds + de
                v = u - W
                gv = g[v]
                if gv == 0:
                    g[v] = 3; ap(v)
                elif gv == 2:
                    return ds + de
                v = u + W
                gv = g[v]
                if gv == 0:
                    g[v] = 3; ap(v)
                elif gv == 2:
                    return ds + de
            fe = nxt
    return -1


def _prune_path(om, W, s, e):
    prot = s | e
    for _ in range(16):
        a = om << 1; b = om >> 1; c = om << W; d = om >> W
        at2 = (a & b) | (a & c) | (a & d) | (b & c) | (b & d) | (c & d)
        leaves = om & ~at2 & ~prot
        if not leaves:
            break
        om &= ~leaves
    else:
        return None
    a = om << 1; b = om >> 1; c = om << W; d = om >> W
    nbr = a | b | c | d
    if not (nbr & s) or not (nbr & e):
        return -1
    at2 = (a & b) | (a & c) | (a & d) | (b & c) | (b & d) | (c & d)
    if (om & ~at2) != prot:
        return None
    at3 = (a & b & c) | (a & b & d) | (a & c & d) | (b & c & d)
    if om & at3:
        return None
    v = om.bit_count()
    edges = (om & a).bit_count() + (om & c).bit_count()
    if edges == v - 1:
        return v - 1
    return None


def _bitset(om, W, s, e, odd):
    fs = s; fe = e; vs = s; ve = e
    avs = om & ~s; ave = om & ~e
    ds = de = 0
    K = 12
    while fs and fe:
        # expand S side K layers
        g = fs; gp2 = 0; gp1 = 0
        for step in range(1, K + 1):
            gp2 = gp1; gp1 = g
            g = (g << 1 | g >> 1 | g << W | g >> W) & om
            if ((ds + step + de) & 1) == odd and (g & ve):
                return ds + step + de
        fs = g & avs & ~gp2
        avs &= ~(g | gp1)
        vs |= g | gp1
        ds += K
        if not fs:
            break
        g = fe; gp2 = 0; gp1 = 0
        for step in range(1, K + 1):
            gp2 = gp1; gp1 = g
            g = (g << 1 | g >> 1 | g << W | g >> W) & om
            if ((de + step + ds) & 1) == odd and (g & vs):
                return de + step + ds
        fe = g & ave & ~gp2
        ave &= ~(g | gp1)
        ve |= g | gp1
        de += K
    return -1


def solve(data):
    nl = data.find(10)
    t = int(data[:nl])
    pos = nl + 1
    out = []
    for _ in range(t):
        nl = data.find(10, pos)
        hdr = data[pos:nl].split()
        r = int(hdr[0]); c = int(hdr[1])
        pos = nl + 1
        w = c + 1
        blen = r * w - 1
        block = data[pos:pos + blen]
        pos += blen + 1
        cells = r * c
        if cells > 2500:
            dens = (cells - block.count(35)) / cells
            if dens < 0.54:
                om = int(block.translate(_TABLE), 2)
                si = block.find(83); ei = block.find(69)
                s = 1 << (blen - 1 - si); e = 1 << (blen - 1 - ei)
                ans = _prune_path(om, w, s, e)
                if ans is not None:
                    out.append(ans)
                    continue
                out.append(_percell(block, w, blen))
                continue
        om = int(block.translate(_TABLE), 2)
        si = block.find(83); ei = block.find(69)
        s = 1 << (blen - 1 - si); e = 1 << (blen - 1 - ei)
        odd = (si // w + si % w + ei // w + ei % w) & 1
        out.append(_bitset(om, w, s, e, odd))
    return out


def main():
    names = []
    if os.path.isdir('/input'):
        names = [x for x in os.listdir('/input') if x.endswith('.in')]
    if names:
        name = names[0]
        with open('/input/' + name, 'rb') as fh:
            data = fh.read()
        ans = solve(data)
        os.makedirs('/output', exist_ok=True)
        with open('/output/' + name[:-3] + '.out', 'w') as fh:
            fh.write('\n'.join(map(str, ans)) + '\n')
    else:
        import sys
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write('\n'.join(map(str, solve(data))) + '\n')


if __name__ == '__main__':
    main()

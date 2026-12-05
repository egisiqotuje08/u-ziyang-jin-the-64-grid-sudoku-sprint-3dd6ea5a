import os


def build_tables():
    units = []
    for r in range(9):
        units.append(tuple(r * 9 + c for c in range(9)))
    for c in range(9):
        units.append(tuple(r * 9 + c for r in range(9)))
    for br in range(3):
        for bc in range(3):
            units.append(tuple((br * 3 + r) * 9 + bc * 3 + c
                               for r in range(3) for c in range(3)))

    peer_sets = [set() for _ in range(81)]
    cell_units = [[] for _ in range(81)]

    for ui, u in enumerate(units):
        for c in u:
            cell_units[c].append(ui)
            peer_sets[c].update(u)

    peers = []
    for c in range(81):
        peer_sets[c].discard(c)
        peers.append(tuple(peer_sets[c]))

    return tuple(units), tuple(tuple(x) for x in cell_units), tuple(peers)


UNITS, CELL_UNITS, PEERS = build_tables()

PC = [0] * 512
BITS = [[] for _ in range(512)]
BIT_IDX = [0] * 512
DIG = [48] * 512

for i in range(512):
    x = i
    n = 0
    bs = []
    while x:
        b = x & -x
        x ^= b
        n += 1
        bs.append(b)
    PC[i] = n
    BITS[i] = tuple(bs)

for k in range(9):
    b = 1 << k
    BIT_IDX[b] = k
    DIG[b] = 49 + k

BM = [511] * 256
for k in range(9):
    BM[49 + k] = 1 << k
BM[48] = 511


def find_digit_cell(cand, unit, bit, UNITS=UNITS):
    for c in UNITS[unit]:
        if cand[c] & bit:
            return c
    return -1


def remove_bit(cand, cnt, queue, c, bit,
               CELL_UNITS=CELL_UNITS, BIT_IDX=BIT_IDX, UNITS=UNITS):
    v = cand[c]
    if not (v & bit):
        return True

    nv = v ^ bit
    if not nv:
        return False
    cand[c] = nv

    d = BIT_IDX[bit]
    base_d = d
    for u in CELL_UNITS[c]:
        idx = u * 9 + base_d
        n = cnt[idx] - 1
        cnt[idx] = n
        if n <= 0:
            return False
        if n == 1:
            sc = -1
            for x in UNITS[u]:
                if cand[x] & bit:
                    sc = x
                    break
            if sc < 0:
                return False
            if cand[sc] != bit:
                if not assign_cell(cand, cnt, queue, sc, bit):
                    return False

    if not (nv & (nv - 1)):
        queue.append(c)

    return True


def assign_cell(cand, cnt, queue, c, bit, BITS=BITS):
    v = cand[c]
    if not (v & bit):
        return False
    other = v & ~bit
    if not other:
        return True
    for b in BITS[other]:
        if not remove_bit(cand, cnt, queue, c, b):
            return False
    return True


def propagate(cand, cnt, queue, PEERS=PEERS):
    pop = queue.pop
    while queue:
        c = pop()
        b = cand[c]
        if b & (b - 1):
            continue
        for p in PEERS[c]:
            if not remove_bit(cand, cnt, queue, p, b):
                return False
    return True


def init_state(line, bm_get=BM.__getitem__, BITS=BITS,
               CELL_UNITS=CELL_UNITS, UNITS=UNITS):
    cand = [bm_get(x) for x in line]
    cnt = [0] * 243

    for c, v in enumerate(cand):
        cu = CELL_UNITS[c]
        for b in BITS[v]:
            d = BIT_IDX[b]
            cnt[cu[0] * 9 + d] += 1
            cnt[cu[1] * 9 + d] += 1
            cnt[cu[2] * 9 + d] += 1

    queue = [i for i, v in enumerate(cand) if not (v & (v - 1))]

    for idx in range(243):
        n = cnt[idx]
        if n <= 0:
            return None, None, None
        if n == 1:
            u = idx // 9
            bit = 1 << (idx - u * 9)
            sc = -1
            for c in UNITS[u]:
                if cand[c] & bit:
                    sc = c
                    break
            if sc < 0:
                return None, None, None
            if cand[sc] != bit:
                if not assign_cell(cand, cnt, queue, sc, bit):
                    return None, None, None

    return cand, cnt, queue


def solve(cand, cnt, queue, PC=PC):
    if not propagate(cand, cnt, queue):
        return None

    best = 10
    bc = -1

    for c, v in enumerate(cand):
        if v & (v - 1):
            n = PC[v]
            if n < best:
                best = n
                bc = c
                if n == 2:
                    break

    if bc < 0:
        return cand

    v = cand[bc]
    for bit in BITS[v]:
        new_cand = cand[:]
        new_cnt = cnt[:]
        new_queue = []
        if assign_cell(new_cand, new_cnt, new_queue, bc, bit):
            r = solve(new_cand, new_cnt, new_queue)
            if r is not None:
                return r

    return None


def main():
    in_dir = "/input"
    names = sorted(f for f in os.listdir(in_dir) if not f.startswith("."))
    name = names[0]

    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    tokens = data.split()
    n = int(tokens[0])
    grids = tokens[1:1 + n]

    dig_get = DIG.__getitem__
    out = []
    append = out.append

    for line in grids:
        cand, cnt, queue = init_state(line)
        if cand is None:
            append(bytes(line))
            continue

        res = solve(cand, cnt, queue)
        if res is None:
            append(bytes(line))
        else:
            append(bytes(map(dig_get, res)))

    if name.endswith(".in"):
        oname = name[:-3] + ".out"
    else:
        oname = name + ".out"

    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", oname), "wb") as f:
        f.write(b"\n".join(out) + b"\n")


main()

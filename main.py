import os


def greedy_alpha(adj, verts, order):
    taken = 0
    cnt = 0
    for v in order:
        if not (taken >> v) & 1:
            cnt += 1
            taken |= adj[v] | (1 << v)
    return cnt


def color_sort(adj, cand):
    # Greedy colouring of the complement graph: each colour class is a
    # clique in the original graph, so the colour number of a vertex
    # bounds how many more independent vertices can still be taken.
    # Returns (verts, colours) with colours ascending. No remapping:
    # candidate sets stay as bitmasks over the original labels.
    verts = []
    cols = []
    va = verts.append
    ca = cols.append
    rest = cand
    c = 0
    while rest:
        c += 1
        avail = rest
        while avail:
            b = avail & -avail
            v = b.bit_length() - 1
            va(v)
            ca(c)
            rest ^= b
            avail &= adj[v]
    return verts, cols


def alpha_mcs(adj, cand, best):
    # Colour-cutoff branch and bound for maximum independent set, viewed
    # as maximum clique in the complement graph. The candidate mask is
    # carried alongside the colour-sorted list, so the child candidate
    # set is one AND operation instead of a list rebuild.
    verts, cols = color_sort(adj, cand)
    stack = [(0, verts, cols, cand)]
    while stack:
        depth, vs, cs, pm = stack.pop()
        while vs:
            if depth + cs[-1] <= best:
                break
            v = vs.pop()
            cs.pop()
            pm ^= 1 << v
            sub = pm & ~adj[v]
            if sub:
                sv, sc = color_sort(adj, sub)
                if depth + 1 + sc[-1] > best:
                    stack.append((depth, vs, cs, pm))
                    depth += 1
                    vs, cs, pm = sv, sc, sub
                    continue
            elif depth + 1 > best:
                best = depth + 1
    return best


def alpha_plain(adj, alive, best):
    # Sparse/small regime: branch on a maximum-degree vertex (take it or
    # drop it), with degree 0/1 and triangle degree-2 reductions. The
    # colour bound is weak there, so this cheaper node wins.
    box = [best]

    def rec(alive, depth):
        while True:
            m = alive
            red = False
            while m:
                b = m & -m
                v = b.bit_length() - 1
                m ^= b
                nb = adj[v] & alive
                d = nb.bit_count()
                if d == 0:
                    depth += 1
                    alive ^= b
                    red = True
                elif d == 1:
                    depth += 1
                    alive &= ~(b | nb)
                    red = True
                    m &= alive
                elif d == 2:
                    a = (nb & -nb).bit_length() - 1
                    bb = (nb ^ (1 << a)).bit_length() - 1
                    if (adj[a] >> bb) & 1:
                        depth += 1
                        alive &= ~(b | nb)
                        red = True
                        m &= alive
            if not red:
                break
        if not alive:
            if depth > box[0]:
                box[0] = depth
            return
        if depth + alive.bit_count() <= box[0]:
            return
        m = alive
        bv = -1
        bd = -1
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            d = (adj[v] & alive).bit_count()
            if d > bd:
                bd = d
                bv = v
        rec(alive & ~(adj[bv] | (1 << bv)), depth + 1)
        rec(alive & ~(1 << bv), depth)

    rec(alive, 0)
    return box[0]


def solve_one(n, adj):
    # Kernel reductions: isolated vertices are always taken; a leaf can
    # always be taken (swap argument), removing leaf and its neighbour.
    alive = (1 << n) - 1
    extra = 0
    changed = True
    while changed:
        changed = False
        m = alive
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            d = (adj[v] & alive).bit_count()
            if d == 0:
                extra += 1
                alive ^= b
                changed = True
            elif d == 1:
                u = (adj[v] & alive).bit_length() - 1
                extra += 1
                alive &= ~(b | (1 << u))
                changed = True
                m &= alive
    if not alive:
        return n - extra
    # One pass builds the vertex list and degrees; sorting (degree,
    # vertex) pairs reuses them for the greedy order and the dispatch.
    pairs = []
    m = alive
    while m:
        b = m & -m
        v = b.bit_length() - 1
        m ^= b
        pairs.append(((adj[v] & alive).bit_count(), v))
    pairs.sort()
    by_deg = [v for _, v in pairs]
    k = len(by_deg)
    best = greedy_alpha(adj, by_deg, by_deg)
    if k >= 28:
        # Multi-seed greedy: rotations of the degree order are cheap
        # extra seeds that raise the lower bound before branching.
        for s in range(1, 4):
            cut = (s * k) // 4
            cand_best = greedy_alpha(adj, by_deg, by_deg[cut:] + by_deg[:cut])
            if cand_best > best:
                best = cand_best
    avg_deg = sum(d for d, _ in pairs) / k
    if k <= 26 or (avg_deg <= 4.2 and k <= 36):
        alpha = alpha_plain(adj, alive, best)
    else:
        alpha = alpha_mcs(adj, alive, best)
    return n - (extra + alpha)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(solve_one(n, adj)))
    out_name = name[:-3] + ".out"
    fd = os.open(os.path.join(out_dir, out_name),
                 os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    with os.fdopen(fd, "wb") as f:
        f.write(("\n".join(out) + "\n").encode())


if __name__ == "__main__":
    main()

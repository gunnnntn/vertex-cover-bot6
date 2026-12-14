from os import listdir

BIT = [1 << i for i in range(40)]


def _matching(adj, left, right_mask):
    # Maximum bipartite matching size: greedy warm start, then
    # augmenting-path (Kuhn) search for each still-unmatched vertex.
    match_r = [-1] * 40
    seen = [0] * 40
    stamp = 0
    size = 0
    rest = []
    for u in left:
        m = adj[u] & right_mask
        while m:
            b = m & -m
            v = b.bit_length() - 1
            if match_r[v] < 0:
                match_r[v] = u
                size += 1
                break
            m ^= b
        else:
            rest.append(u)
    for u in rest:
        stamp += 1
        parent = {}
        stack = [(u, adj[u] & right_mask)]
        found = -1
        while stack and found < 0:
            x, m = stack[-1]
            advanced = False
            while m:
                b = m & -m
                m ^= b
                v = b.bit_length() - 1
                if seen[v] == stamp:
                    continue
                seen[v] = stamp
                parent[v] = x
                w = match_r[v]
                if w < 0:
                    found = v
                    break
                stack[-1] = (x, m)
                stack.append((w, adj[w] & right_mask))
                advanced = True
                break
            if found >= 0:
                break
            if not advanced:
                if m:
                    stack[-1] = (x, m)
                else:
                    stack.pop()
        if found >= 0:
            v = found
            while True:
                x = parent[v]
                nxt = -1
                for vv in range(40):
                    if match_r[vv] == x:
                        nxt = vv
                        break
                match_r[v] = x
                if nxt < 0:
                    break
                v = nxt
            size += 1
    return size


def _bipartite_cover(adj, mask):
    # Min vertex cover size if the induced subgraph is bipartite
    # (Koenig's theorem: size of a maximum matching), else -1.
    # Bitmask BFS colouring of every part.
    left = 0
    seen = 0
    rest = mask
    while rest:
        b = rest & -rest
        frontier = b
        seen |= b
        colour = 0
        while frontier:
            nxt = 0
            f = frontier
            while f:
                bb = f & -f
                nb = adj[bb.bit_length() - 1]
                if nb & frontier:
                    return -1
                nxt |= nb
                f ^= bb
            if colour == 0:
                left |= frontier
            colour ^= 1
            nxt &= mask & ~seen
            seen |= nxt
            frontier = nxt
        rest = mask & ~seen
    right = mask & ~left
    left_list = []
    m = left
    while m:
        b = m & -m
        left_list.append(b.bit_length() - 1)
        m ^= b
    if len(left_list) * 2 > mask.bit_count():
        right_list = []
        m = right
        while m:
            b = m & -m
            right_list.append(b.bit_length() - 1)
            m ^= b
        return _matching(adj, right_list, left)
    return _matching(adj, left_list, right)


def _greedy_min(adj, mask):
    # Greedy independent set: repeatedly take a minimum-degree vertex.
    cnt = 0
    while mask:
        bv = -1
        bd = 99
        m = mask
        while m:
            b = m & -m
            v = b.bit_length() - 1
            d = (adj[v] & mask).bit_count()
            if d < bd:
                bd = d
                bv = v
                if d == 0:
                    break
            m ^= b
        cnt += 1
        mask &= ~(BIT[bv] | adj[bv])
    return cnt


def _alpha(adj, mask, deg_sum):
    # Exact maximum independent set size of the induced subgraph on
    # mask, as a maximum clique in the complement graph, branch and
    # bound (Tomita MCS style). The bound colours the complement:
    # each colour class is a clique of the original graph, built
    # greedily with bitmask intersections, so an independent set
    # takes at most one vertex per class. Vertices are branched on
    # from the highest colour class down; taking v keeps only its
    # non-neighbours as candidates.
    k = mask.bit_count()
    cadj = [0] * 40
    m = mask
    while m:
        b = m & -m
        v = b.bit_length() - 1
        cadj[v] = mask & ~adj[v] & ~b
        m ^= b
    best = _greedy_min(adj, mask)
    # Second cheap incumbent: vertices in increasing degree order.
    verts = []
    m = mask
    while m:
        b = m & -m
        verts.append(b.bit_length() - 1)
        m ^= b
    verts.sort(key=lambda v: (adj[v] & mask).bit_count())
    taken = 0
    cnt = 0
    for v in verts:
        if not adj[v] & taken:
            taken |= BIT[v]
            cnt += 1
    if cnt > best:
        best = cnt
    if best == k:
        return best
    leaf = deg_sum * 2 <= 9 * k  # sparse: degree<=1 reduction pays off

    def expand(cand, depth):
        nonlocal best
        if leaf:
            # Take every vertex of degree <= 1 into the independent
            # set (one at a time when two of them are adjacent).
            while cand:
                low = 0
                low_nb = 0
                mm = cand
                while mm:
                    b = mm & -mm
                    v = b.bit_length() - 1
                    nb = adj[v] & cand
                    if nb.bit_count() <= 1:
                        low |= b
                        low_nb |= nb
                    mm ^= b
                if not low:
                    break
                conflict = False
                lm = low
                while lm:
                    b = lm & -lm
                    if adj[b.bit_length() - 1] & low:
                        conflict = True
                        break
                    lm ^= b
                if conflict:
                    b = low & -low
                    depth += 1
                    cand &= ~(b | adj[b.bit_length() - 1])
                else:
                    depth += low.bit_count()
                    cand &= ~(low | low_nb)
            if not cand:
                if depth > best:
                    best = depth
                return
        # Greedy clique cover of cand (colouring of the complement).
        buckets = []
        un = cand
        while un:
            b = un & -un
            v = b.bit_length() - 1
            bucket = [v]
            un &= ~b
            rest = un & adj[v]
            while rest:
                b2 = rest & -rest
                u = b2.bit_length() - 1
                bucket.append(u)
                un &= ~b2
                rest &= adj[u]
            buckets.append(bucket)
        for ci in range(len(buckets) - 1, -1, -1):
            if depth + ci + 1 <= best:
                return
            for v in buckets[ci]:
                newcand = cand & cadj[v]
                if newcand:
                    expand(newcand, depth + 1)
                elif depth + 1 > best:
                    best = depth + 1
                cand &= ~BIT[v]

    expand(mask, 0)
    return best


def _solve_component(adj, mask):
    n = mask.bit_count()
    if n <= 2:
        return n - 1
    bc = _bipartite_cover(adj, mask)
    if bc >= 0:
        return bc
    deg_sum = 0
    m = mask
    while m:
        b = m & -m
        deg_sum += (adj[b.bit_length() - 1] & mask).bit_count()
        m ^= b
    return n - _alpha(adj, mask, deg_sum)


def solve_graph(adj, n):
    # Drop isolated vertices, split into connected components, and
    # solve each component exactly; covers add over components.
    active = 0
    for v in range(n):
        if adj[v]:
            active |= BIT[v]
    total = 0
    rest = active
    while rest:
        b = rest & -rest
        comp = b
        frontier = b
        while frontier:
            nxt = 0
            f = frontier
            while f:
                bb = f & -f
                nxt |= adj[bb.bit_length() - 1]
                f ^= bb
            nxt &= rest & ~comp
            comp |= nxt
            frontier = nxt
        total += _solve_component(adj, comp)
        rest &= ~comp
    return total


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = list(map(int, fh.read().split()))
    out = []
    i = 1
    for _ in range(data[0]):
        n = data[i]
        m = data[i + 1]
        i += 2
        adj = [0] * n
        for _ in range(m):
            u = data[i]
            v = data[i + 1]
            i += 2
            adj[u] |= BIT[v]
            adj[v] |= BIT[u]
        out.append(str(solve_graph(adj, n)))
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

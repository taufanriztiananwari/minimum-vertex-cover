"""Minimum Vertex Cover: exact solver for batches of undirected graphs.

Reads T graphs (N <= 40) and writes the exact minimum vertex cover size
of each, one integer per line.  Supports stdin->stdout (sample mode) and
/input/<id>.in -> /output/<id>.out (grading mode).

Method per connected component:
  * bipartite components: answer = maximum matching size (Konig's theorem)
  * otherwise: branch-and-bound on a bitmask representation with
    kernel reductions (isolated vertex, leaf, degree-2 triangle),
    branching on a maximum-degree vertex, and memoisation on the mask.
Standard library only, no network.
"""
import sys
from glob import glob

sys.setrecursionlimit(10000)
BIT = [1 << i for i in range(64)]


def bipartite_matching(adj, mask):
    """Maximum matching size if the induced subgraph is bipartite, else None."""
    color = {}
    verts = []
    m = mask
    while m:
        lsb = m & -m
        v = lsb.bit_length() - 1
        m ^= lsb
        verts.append(v)
    for s in verts:
        if s in color:
            continue
        color[s] = 0
        stack = [s]
        while stack:
            v = stack.pop()
            nb = adj[v] & mask
            cv = color[v] ^ 1
            while nb:
                lsb = nb & -nb
                u = lsb.bit_length() - 1
                nb ^= lsb
                cu = color.get(u)
                if cu is None:
                    color[u] = cv
                    stack.append(u)
                elif cu != cv:
                    return None
    match_to = {}

    def augment(v, seen):
        nb = adj[v] & mask
        while nb:
            lsb = nb & -nb
            u = lsb.bit_length() - 1
            nb ^= lsb
            if u in seen:
                continue
            seen.add(u)
            w = match_to.get(u)
            if w is None or augment(w, seen):
                match_to[u] = v
                return True
        return False

    return sum(1 for v in verts if color[v] == 0 and augment(v, set()))


def solve_component(adj, mask0):
    """Exact minimum vertex cover size of one non-bipartite component."""
    memo = {}
    bit = BIT  # local binding: rec() is the hot path

    def rec(mask):
        add = 0
        # Kernel reductions, repeated until none applies.
        while mask:
            changed = False
            m = mask
            while m:
                lsb = m & -m
                v = lsb.bit_length() - 1
                m ^= lsb
                nb = adj[v] & mask
                if not nb:  # isolated: never needed in a cover
                    mask ^= lsb
                    changed = True
                elif not nb & (nb - 1):  # leaf: some optimum takes its neighbour
                    add += 1
                    mask &= ~(nb | lsb)
                    changed = True
                    break
                elif nb.bit_count() == 2:
                    a_bit = nb & -nb
                    a = a_bit.bit_length() - 1
                    b = (nb ^ a_bit).bit_length() - 1
                    if adj[a] >> b & 1:  # triangle: some optimum takes a and b
                        add += 2
                        mask &= ~(nb | lsb)
                        changed = True
                        break
            if not changed:
                break
        if not mask:
            return add
        hit = memo.get(mask)
        if hit is not None:
            return add + hit
        # Branch on a maximum-degree vertex.
        best_v = -1
        best_deg = -1
        best_nb = 0
        m = mask
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            m ^= lsb
            nb = adj[v] & mask
            d = nb.bit_count()
            if d > best_deg:
                best_deg = d
                best_v = v
                best_nb = nb
        take = 1 + rec(mask & ~bit[best_v])
        reject = best_deg + rec(mask & ~(bit[best_v] | best_nb))
        ans = take if take < reject else reject
        memo[mask] = ans
        return add + ans

    return rec(mask0)


def solve_graph(n, adj):
    total = 0
    seen = 0
    for s in range(n):
        if seen >> s & 1:
            continue
        comp = 0
        stack = [s]
        seen |= BIT[s]
        while stack:
            v = stack.pop()
            comp |= BIT[v]
            nb = adj[v] & ~seen
            while nb:
                lsb = nb & -nb
                u = lsb.bit_length() - 1
                seen |= lsb
                stack.append(u)
                nb ^= lsb
        if comp & (comp - 1) == 0:
            continue  # single isolated vertex
        bm = bipartite_matching(adj, comp)
        total += bm if bm is not None else solve_component(adj, comp)
    return total


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    idx = 1
    out = []
    for _ in range(nums[0]):
        n = nums[idx]
        m = nums[idx + 1]
        idx += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[idx]
            v = nums[idx + 1]
            idx += 2
            adj[u] |= BIT[v]
            adj[v] |= BIT[u]
        out.append(str(solve_graph(n, adj)))
    return "\n".join(out)


def main():
    files = sorted(glob("/input/*.in"))
    if files:
        import os
        os.makedirs("/output", exist_ok=True)
        for path in files:
            with open(path, "rb") as fh:
                result = solve_batch(fh.read())
            stem = path.rsplit("/", 1)[-1][:-3]
            with open("/output/" + stem + ".out", "w") as fh:
                fh.write(result + "\n" if result else "")
    else:
        result = solve_batch(sys.stdin.buffer.read())
        if result:
            sys.stdout.write(result + "\n")


if __name__ == "__main__":
    main()

import gc
import os
import _json

# GC off: solver sekali jalan, tidak ada siklus yang perlu dibersihkan.
gc.disable()


class _ScanCtx:
    # Atribut yang dibaca scanner C milik _json.
    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = None
    memo = {}
    strict = True


# Whitespace -> koma, supaya deret integer terbaca sebagai array JSON.
_SEP_TABLE = bytes.maketrans(b'\n\r\t ', b',,,,')


def main():
    fname = os.listdir('/input')[0]
    raw = open('/input/' + fname, 'rb').read()
    base = fname[:-3] if fname.endswith('.in') else fname.rsplit('.', 1)[0]
    try:
        flat = _json.make_scanner(_ScanCtx())(
            (b'[' + raw.translate(_SEP_TABLE).rstrip(b',') + b']').decode('ascii'), 0)[0]
    except Exception:
        # Jalur lambat cadangan bila format di luar dugaan scanner.
        flat = list(map(int, raw.split()))
    n = flat[0]
    m = flat[1]
    if n == 1:
        answer = 0
    elif m < n - 1:
        # Edge kurang dari n-1: pohon rentang mustahil.
        answer = -1
    else:
        # Pisah triple (u, v, w) jadi tiga kolom sejajar.
        us = flat[2::3]
        vs = flat[3::3]
        ws = flat[4::3]
        del flat, raw
        answer = None
        if n <= 800 and m > 16 * n:
            # Graf padat kecil: Prim O(n^2) tanpa heap menang.
            big = 1 << 63
            adj = [[big] * n for _ in range(n)]
            for u, v, w in zip(us, vs, ws):
                if u == v:
                    continue
                line_u = adj[u]
                if w < line_u[v]:
                    # Simpan hanya edge termurah per pasangan.
                    line_u[v] = w
                    adj[v][u] = w
            del us, vs, ws
            nearest = adj[0][:]
            nearest[0] = 0
            in_tree = [False] * n
            acc = 0
            for _ in range(n):
                cheapest = big
                chosen = -1
                for i, d in enumerate(nearest):
                    if d < cheapest and not in_tree[i]:
                        cheapest = d
                        chosen = i
                if chosen < 0:
                    # Ada komponen terpisah dari node 0.
                    acc = -1
                    break
                in_tree[chosen] = True
                acc += cheapest
                line = adj[chosen]
                for j, w in enumerate(line):
                    if w < nearest[j] and not in_tree[j]:
                        nearest[j] = w
            answer = acc
        elif 25 * n < 10 * m <= 29 * n and len(set(ws[:512])) > 256:
            # Rasio m/n sempit ini rawan node isolated; cek murah dulu.
            touched = set(us)
            touched.update(vs)
            if len(touched) < n:
                answer = -1
        if answer is None:
            probe = ws[:1000]
            if n >= 40000 and m >= 90000 and n <= 65536 and \
                    len(set(probe)) >= 500:
                # Pack (w, u, v) ke satu int: sort polos, tanpa key.
                codes = [(w << 32) | (u << 16) | v
                         for u, v, w in zip(us, vs, ws)]
                del us, vs, ws
                codes.sort()
                root_of = list(range(n))
                comp_size = [1] * n
                acc = 0
                target = n - 1
                picked = 0
                for code in codes:
                    v = code & 65535
                    u = (code >> 16) & 65535
                    head_u = root_of[u]
                    head_v = root_of[v]
                    if head_u == head_v:
                        continue
                    # Find dengan path halving untuk kedua ujung.
                    rep_u = head_u
                    while root_of[rep_u] != rep_u:
                        root_of[rep_u] = root_of[root_of[rep_u]]
                        rep_u = root_of[rep_u]
                    if head_u != rep_u:
                        root_of[u] = rep_u
                    rep_v = head_v
                    while root_of[rep_v] != rep_v:
                        root_of[rep_v] = root_of[root_of[rep_v]]
                        rep_v = root_of[rep_v]
                    if head_v != rep_v:
                        root_of[v] = rep_v
                    if rep_u == rep_v:
                        continue
                    # Union by size: pohon kecil nempel ke yang besar.
                    size_u = comp_size[rep_u]
                    size_v = comp_size[rep_v]
                    if size_u < size_v:
                        rep_u, rep_v = rep_v, rep_u
                        size_u, size_v = size_v, size_u
                    root_of[rep_v] = rep_u
                    comp_size[rep_u] = size_u + size_v
                    acc += code >> 32
                    picked += 1
                    if picked == target:
                        break
                answer = acc if picked == target else -1
            else:
                # Jalur umum: urutkan indeks edge menurut bobot.
                order = list(range(len(ws)))
                order.sort(key=ws.__getitem__)
                root_of = list(range(n))
                comp_size = [1] * n
                acc = 0
                target = n - 1
                picked = 0
                for i in order:
                    u = us[i]
                    v = vs[i]
                    head_u = root_of[u]
                    head_v = root_of[v]
                    if head_u == head_v:
                        continue
                    # Find dengan path halving untuk kedua ujung.
                    rep_u = head_u
                    while root_of[rep_u] != rep_u:
                        root_of[rep_u] = root_of[root_of[rep_u]]
                        rep_u = root_of[rep_u]
                    if head_u != rep_u:
                        root_of[u] = rep_u
                    rep_v = head_v
                    while root_of[rep_v] != rep_v:
                        root_of[rep_v] = root_of[root_of[rep_v]]
                        rep_v = root_of[rep_v]
                    if head_v != rep_v:
                        root_of[v] = rep_v
                    if rep_u == rep_v:
                        continue
                    # Union by size: pohon kecil nempel ke yang besar.
                    size_u = comp_size[rep_u]
                    size_v = comp_size[rep_v]
                    if size_u < size_v:
                        rep_u, rep_v = rep_v, rep_u
                        size_u, size_v = size_v, size_u
                    root_of[rep_v] = rep_u
                    comp_size[rep_u] = size_u + size_v
                    acc += ws[i]
                    picked += 1
                    if picked == target:
                        break
                answer = acc if picked == target else -1
    open('/output/' + base + '.out', 'w').write(str(answer))


main()

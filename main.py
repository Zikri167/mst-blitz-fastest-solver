import os
import gc

gc.disable()


def main():
    name = os.listdir('/input')[0]
    data = open('/input/' + name, 'rb').read()
    stem = name[:-3] if name.endswith('.in') else name.rsplit('.', 1)[0]
    head = data[:65536].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        sample = head[4:3004:3]
        if len(sample) >= 30 and len(set(sample)) * 2 < len(sample):
            nums = list(map(int, data.split()))
            us = nums[2::3]
            vs = nums[3::3]
            ws = nums[4::3]
            idx = list(range(len(ws)))
            idx.sort(key=ws.__getitem__)
            parent = list(range(n))
            size = [1] * n
            total = 0
            need = n - 1
            taken = 0
            for i in idx:
                u = us[i]
                v = vs[i]
                pu = parent[u]
                pv = parent[v]
                if pu == pv:
                    continue
                ru = pu
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                if pu != ru:
                    parent[u] = ru
                rv = pv
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if pv != rv:
                    parent[v] = rv
                if ru == rv:
                    continue
                su = size[ru]
                sv = size[rv]
                if su < sv:
                    ru, rv = rv, ru
                    su, sv = sv, su
                parent[rv] = ru
                size[ru] = su + sv
                total += ws[i]
                taken += 1
                if taken == need:
                    break
            ans = total if taken == need else -1
        else:
            it = iter(map(int, data.split()))
            next(it)
            next(it)
            packed = [(w << 32) | (u << 16) | v for u, v, w in zip(it, it, it)]
            packed.sort()
            total = 0
            need = n - 1
            taken = 0
            if m * 5 <= n * 8:
                parent = [-1] * n
                for p in packed:
                    v = p & 65535
                    u = (p >> 16) & 65535
                    pu = parent[u]
                    if pu >= 0 and pu == parent[v]:
                        continue
                    ru = u
                    while parent[ru] >= 0:
                        gp = parent[parent[ru]]
                        if gp >= 0:
                            parent[ru] = gp
                        ru = parent[ru]
                    rv = v
                    while parent[rv] >= 0:
                        gp = parent[parent[rv]]
                        if gp >= 0:
                            parent[rv] = gp
                        rv = parent[rv]
                    if ru == rv:
                        continue
                    if parent[ru] > parent[rv]:
                        ru, rv = rv, ru
                    parent[ru] += parent[rv]
                    parent[rv] = ru
                    total += p >> 32
                    taken += 1
                    if taken == need:
                        break
            else:
                parent = list(range(n))
                size = [1] * n
                for p in packed:
                    v = p & 65535
                    u = (p >> 16) & 65535
                    pu = parent[u]
                    pv = parent[v]
                    if pu == pv:
                        continue
                    ru = pu
                    while parent[ru] != ru:
                        parent[ru] = parent[parent[ru]]
                        ru = parent[ru]
                    if pu != ru:
                        parent[u] = ru
                    rv = pv
                    while parent[rv] != rv:
                        parent[rv] = parent[parent[rv]]
                        rv = parent[rv]
                    if pv != rv:
                        parent[v] = rv
                    if ru == rv:
                        continue
                    su = size[ru]
                    sv = size[rv]
                    if su < sv:
                        ru, rv = rv, ru
                        su, sv = sv, su
                    parent[rv] = ru
                    size[ru] = su + sv
                    total += p >> 32
                    taken += 1
                    if taken == need:
                        break
            ans = total if taken == need else -1
    open('/output/' + stem + '.out', 'w').write(str(ans))


main()

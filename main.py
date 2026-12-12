import os
import gc
import _json

gc.disable()


class _Ctx:
    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = None
    memo = {}
    strict = True


_TABLE = bytes.maketrans(b'\n\r\t ', b',,,,')


def main():
    name = os.listdir('/input')[0]
    data = open('/input/' + name, 'rb').read()
    stem = name[:-3] if name.endswith('.in') else name.rsplit('.', 1)[0]
    try:
        nums = _json.make_scanner(_Ctx())(
            (b'[' + data.translate(_TABLE).rstrip(b',') + b']').decode(), 0)[0]
    except Exception:
        nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        us = nums[2::3]
        vs = nums[3::3]
        ws = nums[4::3]
        del nums, data
        sample = ws[:1000]
        if n >= 40000 and m >= 90000 and n <= 65536 and \
                len(set(sample)) * 2 >= len(sample):
            packed = [(w << 32) | (u << 16) | v
                      for u, v, w in zip(us, vs, ws)]
            del us, vs, ws
            packed.sort()
            parent = list(range(n))
            size = [1] * n
            total = 0
            need = n - 1
            taken = 0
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
        else:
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
    open('/output/' + stem + '.out', 'w').write(str(ans))


main()

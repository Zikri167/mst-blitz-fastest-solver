import os


def main():
    src = None
    for nm in os.listdir('/input'):
        if nm.endswith('.in'):
            src = nm
            break
    with open('/input/' + src, 'rb') as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        U = nums[2::3]
        V = nums[3::3]
        W = nums[4::3]
        order = sorted(range(len(W)), key=W.__getitem__)
        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for i in order:
            ru = U[i]
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = V[i]
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += W[i]
                taken += 1
                if taken == need:
                    break
        ans = total if taken == need else -1
    with open('/output/' + src[:-3] + '.out', 'w') as fh:
        fh.write(str(ans))


main()

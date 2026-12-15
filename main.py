import os, sys
from math import gcd, isqrt


def sp(l):
    s = bytearray([1]) * l
    s[:2] = b"\0\0"
    for i in range(2, isqrt(l) + 1):
        if s[i]:
            s[i*i::i] = bytearray(len(s[i*i::i]))
    return [i for i in range(l) if s[i]]


P = sp(4096)


def pr(n):
    for p in P[:12]:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rh(n):
    c = 1
    while 1:
        y = c
        r = q = g = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                z = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                z = (z * z + c) % n
                g = gcd(x - z, n)
        if g != n:
            return g
        c += 1


def fac(n, o):
    for p in P:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            o[p] = o.get(p, 0) + e
    if n == 1:
        return
    st = [n]
    while st:
        m = st.pop()
        if pr(m):
            o[m] = o.get(m, 0) + 1
            continue
        r = isqrt(m)
        if r * r == m:
            t = {}
            fac(r, t)
            for p, e in t.items():
                o[p] = o.get(p, 0) + 2 * e
        else:
            d = rh(m)
            st.append(d)
            st.append(m // d)


def sig(x):
    f = {}
    fac(x, f)
    s = 1
    for p, e in f.items():
        s *= (p ** (e + 1) - 1) // (p - 1)
    return s


def main():
    d = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    w = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(d):
        f = sorted(x for x in os.listdir(d) if x.endswith(".in"))[0]
        t = open(os.path.join(d, f), "rb").read().decode()
        g = os.path.join(w, f[:-3] + ".out")
    else:
        t = sys.stdin.read()
        g = None
    a = [int(x) for x in t.split()]
    s = "\n".join(str(sig(x)) for x in a[1:1 + a[0]]) + "\n"
    if g is None:
        sys.stdout.write(s)
    else:
        os.makedirs(w, exist_ok=True)
        open(g, "wb").write(s.encode())


if __name__ == "__main__":
    main()

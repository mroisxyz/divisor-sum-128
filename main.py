"""Sum of divisors for up to 128 62-bit integers.

Reads /input/<id>.in (MAKEFUN_INPUT_DIR honoured), writes /output/<id>.out
(MAKEFUN_OUTPUT_DIR honoured).  Factorisation: trial division by the primes
below 4096, then a deterministic Miller-Rabin test, then Pollard's rho with
Brent's cycle search on the composite leftovers.
"""
import os
import sys
from math import gcd, isqrt


def _primes_below(limit):
    sieve = bytearray([1]) * limit
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i in range(limit) if sieve[i]]


SMALL = _primes_below(4096)


def is_prime(n):
    """Deterministic Miller-Rabin for n < 2^64."""
    if n < 2:
        return False
    for p in SMALL[:12]:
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


def brent(n):
    """A non-trivial factor of the odd composite n."""
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y, r, q, g = c, 1, 1, 1
        m = 128
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def factor(n, out):
    """Append (prime, exponent) pairs of n to out."""
    for p in SMALL:
        if p * p > n:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            out.append((p, e))
    if n == 1:
        return
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            out.append((m, 1))
            continue
        r = isqrt(m)
        if r * r == m:
            sub = []
            factor(r, sub)
            out.extend((p, 2 * e) for p, e in sub)
            continue
        d = brent(m)
        stack.append(d)
        stack.append(m // d)


def sigma(x):
    facts = []
    factor(x, facts)
    total = {}
    for p, e in facts:
        total[p] = total.get(p, 0) + e
    s = 1
    for p, e in total.items():
        s *= (p ** (e + 1) - 1) // (p - 1)
    return s


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(in_dir):
        name = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read().decode()
        out_name = name[:-3] + ".out"
        out_path = os.path.join(out_dir, out_name)
    else:  # local testing through stdin
        data = sys.stdin.read()
        out_path = None
    nums = [int(t) for t in data.split()]
    n = nums[0]
    lines = [str(sigma(x)) for x in nums[1:1 + n]]
    text = "\n".join(lines) + "\n"
    if out_path is None:
        sys.stdout.write(text)
    else:
        os.makedirs(out_dir, exist_ok=True)
        # binary write: the grader compares exact bytes, so no CRLF translation
        with open(out_path, "wb") as fh:
            fh.write(text.encode())


if __name__ == "__main__":
    main()

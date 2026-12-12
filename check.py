"""Independent binary32 checks. Python 3.10+, standard library only."""

from fractions import Fraction as Q
import struct


def require(ok, why):
    if not ok:
        raise ValueError(why)


def bits(x):
    return struct.unpack(">I", struct.pack(">f", x))[0]


def value(word):
    return struct.unpack(">f", struct.pack(">I", word))[0]


def f32(exact):
    """Test the host result against both adjacent floats using exact rationals."""
    word = bits(float(exact))
    require(1 <= word < 0x7F7FFFFF, "expected a finite positive interior value")
    result = value(word)
    distance = abs(exact - Q(result))
    for neighbor in (word - 1, word + 1):
        other = abs(exact - Q(value(neighbor)))
        require(
            distance < other or (distance == other and word % 2 == 0),
            f"bad nearest-even rounding for {exact}",
        )
    return result


def add(x, y):
    # The exact sum of the two already rounded inputs is the next rounding target.
    rounded = f32(Q(x) + Q(y))
    require(bits(x + y) == bits(rounded), "host addition differs from reference")
    return rounded


def passes(x):
    return x >= 0.75


def show(label, x):
    verdict = "PASS" if passes(x) else "FAIL"
    print(f"{label:24} {x:27.24f}   0x{bits(x):08x}   {verdict}")


def main():
    cents = [None] + [f32(Q(i, 100)) for i in range(1, 74)]
    a, b, c = cents[21], cents[25], cents[29]
    require(
        (bits(a), bits(b), bits(c)) == (0x3E570A3D, 0x3E800000, 0x3E947AE1),
        "input bits changed",
    )
    left = add(add(a, b), c)
    right = add(a, add(b, c))
    require((bits(left), bits(right)) == (0x3F400000, 0x3F3FFFFF), "wrong result bits")
    require(passes(left) and not passes(right), "no threshold flip")
    require(f"{left:.2f}" == f"{right:.2f}" == "0.75", "display control failed")
    require(Q(add(a, b)) + Q(c) == Q(3, 4) - Q(1, 2**25), "left midpoint")
    require(Q(a) + Q(add(b, c)) == Q(3, 4) - Q(3, 2**26), "right rounding")
    show("(0.21 + 0.25) + 0.29", left)
    show("0.21 + (0.25 + 0.29)", right)

    # A different question: round the decimal total once or stage each operation?
    x, y, z = map(Q, ("0.1", "0.2", "0.44999997"))
    direct = f32(x + y + z)
    staged = add(add(f32(x), f32(y)), f32(z))
    require(direct == right and staged == left, "staged control failed")
    show("0.74999997 rounded once", direct)
    show("three-term staged sum", staged)

    # Enumerate independently of the Lean recursion. A zero amount is excluded.
    counts = {(p, q): 0 for p in (False, True) for q in (False, True)}
    unequal = strict_flips = 0
    for i in range(1, 74):
        for j in range(1, 75 - i):
            k = 75 - i - j
            x, y, z = cents[i], cents[j], cents[k]
            lhs = add(add(x, y), z)
            rhs = add(x, add(y, z))
            counts[passes(lhs), passes(rhs)] += 1
            unequal += lhs != rhs
            strict_flips += (lhs > 0.75) != (rhs > 0.75)
    n = sum(counts.values())
    flips = counts[True, False] + counts[False, True]
    require(n == 74 * 73 // 2 and flips == 186, "unexpected census")
    require(counts[True, False] == counts[False, True] == 93, "asymmetric census")
    require((unequal, strict_flips) == (334, 148), "wrong control counts")
    print(f"{flips}/{n} flips. 93 pass only on the left, 93 only on the right.")
    print(
        f"{unequal} pairs of sums differ. With > instead of >=, {strict_flips} verdicts flip."
    )
    print(f"Both pass: {counts[True, True]}. Both fail: {counts[False, False]}.")


if __name__ == "__main__":
    main()

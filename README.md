# The 75-cent test

**Can you move a pair of parentheses and turn a pass into a fail?**

Add 21¢, 25¢ and 29¢ in that order. Store the amounts in dollars as
float32, round each addition to float32, and compare the result with
`>= 0.75` **before** displaying it to two decimal places.

![Both sums display 0.75. Grouping the first two amounts passes. Grouping the last two fails.](verdict.png)

| Grouping | Exact value of the final float32 | Bits | Decision |
| --- | ---: | --- | --- |
| `(0.21 + 0.25) + 0.29` | 0.75 | `0x3f400000` | Pass |
| `0.21 + (0.25 + 0.29)` | 0.749999940395355224609375 | `0x3f3fffff` | Fail |

## Try it in a JavaScript console

Ordinary JavaScript addition uses binary64. [Math.fround](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Math/fround)
makes each binary32 rounding explicit.

```js
{
  const f = Math.fround
  const [a, b, c] = [0.21, 0.25, 0.29].map(f)
  const left  = f(f(a + b) + c)
  const right = f(a + f(b + c))
  for (const x of [left, right]) console.log(x.toFixed(2), x, x >= 0.75)
}
```

```text
0.75 0.75 true
0.75 0.7499999403953552 false
```

## How often does it flip on this grid?

Split 75 cents into three **positive whole-cent amounts**, counting order.
Choosing two cuts from the 74 gaps gives 2,701 triples. Every triple totals
exactly 75 cents in decimal arithmetic.

| Left grouping | Right grouping | Triples |
| --- | --- | ---: |
| Pass | Pass | 2,482 |
| Pass | Fail | 93 |
| Fail | Pass | 93 |
| Fail | Fail | 33 |

**186 of 2,701** change the decision. The two sums have different bits
in 334 cases. Switching the rule to strict `> 0.75` changes the flip count
to 148. This is an exhaustive count on a grid chosen to hit the cutoff.
It gives no estimate of the frequency in other data.

## Check it yourself

[Download the source](https://github.com/pranjalbhatia710/the-75-cent-test/archive/refs/heads/main.zip)
or clone it. The Python check needs only Python 3.10 or newer and its
standard library.

```sh
git clone https://github.com/pranjalbhatia710/the-75-cent-test.git
cd the-75-cent-test
python3 -I -B check.py
```

For the proofs, [install Lean](https://lean-lang.org/install/). With
`elan` on your PATH, run these commands in the repository. The first
install downloads [Lean 4.19.0](https://github.com/leanprover/lean4/releases/tag/v4.19.0).
No Mathlib or Lake build is required.

```sh
elan toolchain install leanprover/lean4:v4.19.0
python3 -I -B verify.py
```

[verify.py](verify.py) runs the Python check and checks six exact theorem
reports. It changes the claimed right-hand verdict to `true` in a temporary
file and requires Lean to reject that proposition as false. A missing
compiler or an unrelated error fails the check. The last line on success is
`PASS. Lean rejected the claim that both groupings pass.`

To check only the Lean file, run `lean -j1 -DwarningAsError=true Threshold.lean`.
A standalone Lean 4.19.0 installation also works. Set `LEAN` to the absolute
path of its executable for the Python verifier.

## Where the decision changes

Between 0.5 and 1, adjacent binary32 numbers are spaced by 2⁻²⁴.
Call that distance one step. The two inputs to the **last** addition
have already been rounded.

- On the left, their exact sum is half a step below 0.75. It is a tie.
  The significand of 0.75 is even, so the sum rounds up to 0.75.
- On the right, their exact sum is three quarters of a step below 0.75.
  It rounds down to the preceding float.

For another control, `0.1 + 0.2 + 0.44999997` equals `0.74999997`
exactly in decimal. Rounding that total once gives the lower float.
Rounding each input and adding from left to right gives 0.75.

## What is proved?

[Threshold.lean](Threshold.lean) models positive normal binary32 values in
the interval [1/128, 1). One unit in the model is 1 / (10⁸ × 2³⁰).
Every input and rounded value here can be represented exactly in those
integer units. In each power-of-two interval the grid spacing follows
the 24-bit significand. The model takes the nearest grid point and
breaks halfway ties toward the even significand.
See [Oracle's Numerical Computation Guide](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_math.html)
for the format and rounding rules.

| Lean theorem | Claim in the model |
| --- | --- |
| `checkedSteps`, `stagedSteps` | The two examples use the right grid intervals and satisfy the distance and parity tests at every rounding. |
| `why` | The last additions lie half a step and three quarters of a step below the cutoff. |
| `verdict`, `roundOnce` | The exact totals, rounded values and opposite decisions for the two examples. |
| `exactly186` | Lean's kernel evaluates the count of differing inclusive decisions over the 73 rows of the triangular enumeration. |

The count uses `decide +kernel`. All six theorems report no axiom
dependencies. The proof is about the stated arithmetic model. It does
not verify a particular processor, compiler, decimal parser or library.

[check.py](check.py) independently checks the input bits and the sweep.
For each conversion and addition, it uses exact rational distances to
both neighboring floats to check the host rounding, including tie parity.
The four table cells, the 334 unequal sums and the strict comparison
are executable checks. The Lean count concerns the 186 inclusive flips.

For a rule defined in whole cents, comparing integer cents directly keeps
the exact total at 75 in either order.

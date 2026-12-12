import Std

/-!
For the examples here every unrounded operand and intermediate lies in
[1/128, 1). Use natural numbers in units of 1 / (10^8 * 2^30) to keep
both decimal inputs and binary32 results exact. No Float primitives.
-/
namespace Threshold

def D : Nat := 100000000
def scale : Nat := D * 2^30
def cents (n : Nat) := n * (scale / 100)
def decimal8 (n : Nat) := n * 2^30
def cutoff := cents 75

-- In [2^e, 2^(e+1)) the 24-bit significand advances by 2^(e-23).
-- The separate certificate below checks the chosen interval at every step.
def step (x : Nat) : Nat :=
  if x < scale / 64 then D else
  if x < scale / 32 then 2 * D else
  if x < scale / 16 then 4 * D else
  if x < scale / 8  then 8 * D else
  if x < scale / 4  then 16 * D else
  if x < scale / 2  then 32 * D else 64 * D

def rn (x : Nat) : Nat :=
  let s := step x
  let k := x / s
  let r := x % s
  if 2*r < s ∨ (2*r = s ∧ k % 2 = 0) then k*s else (k+1)*s

-- Check the distance and parity directly, independently of the quotient
-- branch above. The upper endpoint can be the first float of the next binade.
def certified (x : Nat) : Bool :=
  let s := step x
  let y := rn x
  decide (scale / 128 ≤ x ∧ x < scale ∧
    2^23 * s ≤ x ∧ x < 2^24 * s ∧ y % s = 0 ∧
    2*x ≤ 2*y + s ∧ 2*y ≤ 2*x + s ∧
    ((2*x = 2*y + s ∨ 2*y = 2*x + s) → (y / s) % 2 = 0))

def left (a b c : Nat) := rn (rn (rn a + rn b) + rn c)
def right (a b c : Nat) := rn (rn a + rn (rn b + rn c))
def accepts (x : Nat) := decide (x ≥ cutoff)

def a := cents 21
def b := cents 25
def c := cents 29
def ulp := scale / 2^24

theorem checkedSteps :
    certified a && certified b && certified c &&
    certified (rn a + rn b) && certified (rn b + rn c) &&
    certified (rn (rn a + rn b) + rn c) &&
    certified (rn a + rn (rn b + rn c)) := by decide

-- The final left addition is halfway between the same two floats.
-- The right addition is strictly closer to the lower one.
theorem why :
    2 * (rn (rn a + rn b) + rn c) + ulp = 2 * cutoff ∧
    4 * (rn a + rn (rn b + rn c)) + 3 * ulp = 4 * cutoff ∧
    cutoff / ulp % 2 = 0 ∧ (cutoff - ulp) / ulp % 2 = 1 := by decide

theorem verdict :
    a + b + c = cutoff ∧ 4 * cutoff = 3 * scale ∧
    left a b c = cutoff ∧ right a b c + ulp = cutoff ∧
    accepts (left a b c) = true ∧ accepts (right a b c) = false := by decide

-- Separate example: rounding the exact total once versus staging the adds.
def x := cents 10
def y := cents 20
def z := decimal8 44999997

theorem stagedSteps :
    certified x && certified y && certified z && certified (x + y + z) &&
    certified (rn x + rn y) && certified (rn (rn x + rn y) + rn z) := by decide

theorem roundOnce :
    x + y + z = decimal8 74999997 ∧
    rn (x + y + z) + ulp = cutoff ∧ left x y z = cutoff ∧
    accepts (rn (x + y + z)) = false ∧ accepts (left x y z) = true := by decide

#print axioms checkedSteps
#print axioms why
#print axioms verdict
#print axioms stagedSteps
#print axioms roundOnce

-- Enumerate j = 1,...,74-i, leaving k = 75-i-j at least one cent.
def different (i j : Nat) : Nat :=
  let u := cents i
  let v := cents j
  let w := cents (75-i-j)
  if accepts (left u v w) = accepts (right u v w) then 0 else 1

def row (i : Nat) : Nat → Nat
  | 0 => 0
  | j+1 => row i j + different i (j+1)

def count : Nat → Nat
  | 0 => 0
  | i+1 => count i + row (i+1) (74-(i+1))

theorem exactly186 : count 73 = 186 := by decide +kernel

#print axioms exactly186
end Threshold

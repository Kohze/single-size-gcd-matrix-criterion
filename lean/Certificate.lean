import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Finset.Max
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

noncomputable section
namespace Certificate
open Finset Real
variable {ι : Type*}

/-- Any real eigenpair on the indicated finite set obeys the positive-vector bound.
    B may be an entrywise overestimate, for instance by rounding up. -/
theorem eigen_upper (s : Finset ι) (A B : ι → ι → ℝ) (x w : ι → ℝ) (l b : ℝ)
    (ha : ∀ i ∈ s, ∀ j ∈ s, 0 ≤ A i j ∧ A i j ≤ B i j)
    (hw : ∀ i ∈ s, 0 < w i)
    (hn : ∃ i ∈ s, x i ≠ 0)
    (he : ∀ i ∈ s, ∑ j ∈ s, A i j*x j = l*x i)
    (hb : ∀ i ∈ s, ∑ j ∈ s, B i j*w j < b*w i) :
    |l| < b := by
  obtain ⟨i,hi,hx⟩ := hn
  obtain ⟨a,hsa,hm⟩ := exists_max_image s (fun j => |x j|/w j) ⟨i,hi⟩
  let c := |x a|/w a
  have hc : 0 < c := (div_pos (abs_pos.mpr hx) (hw i hi)).trans_le (hm i hi)
  have hc' : c*w a = |x a| := div_mul_cancel₀ _ (hw a hsa).ne'
  have hxa : 0 < |x a| := hc' ▸ mul_pos hc (hw a hsa)
  apply lt_of_mul_lt_mul_right _ hxa.le
  calc
    _ = |∑ j ∈ s,A a j*x j| := by rw [he a hsa,abs_mul]
    _ ≤ ∑ j ∈ s, |A a j*x j| := abs_sum_le_sum_abs _ _
    _ ≤ ∑ j ∈ s, c*(B a j*w j) := by
      apply sum_le_sum
      intro j hj
      obtain ⟨h0,h1⟩ := ha a hsa j hj
      rw [abs_mul,abs_of_nonneg h0]
      have h2 : |x j| ≤ c*w j := (div_le_iff₀ (hw j hj)).mp (hm j hj)
      calc
        _ ≤ B a j*(c*w j) := mul_le_mul h1 h2 (abs_nonneg _) (h0.trans h1)
        _ = _ := by ring
    _ = c*(∑ j ∈ s,B a j*w j) := (mul_sum _ _ _).symm
    _ < c*(b*w a) := mul_lt_mul_of_pos_left (hb a hsa) hc
    _ = b*|x a| := by rw [mul_left_comm,hc']

theorem support_bound (s : Finset ι) (m : ι → ℝ) (N : ℝ)
    (hn : 0 < N) (hs : ∑ i ∈ s, m i ≤ 1) (hm : ∀ i ∈ s, 1/N ≤ m i) :
    (s.card : ℝ) ≤ N := by
  have hh := (sum_le_sum hm).trans hs
  rw [sum_const,nsmul_eq_mul,← mul_div_assoc,mul_one,div_le_iff₀ hn,one_mul] at hh
  exact hh

theorem upper_round (n d t k : ℕ) (hd : 0 < d) (ht : 0 < t)
    (hk : k=(t*n+d-1)/d) :
    (n:ℝ)/d ≤ (k:ℝ)/t := by
  have hs : t*n+d-1 < (k+1)*d := by
    rw [← Nat.div_lt_iff_lt_mul hd,← hk]
    exact Nat.lt_succ_self _
  have hh : n*t ≤ k*d := by
    rw [Nat.add_mul,one_mul] at hs
    rw [Nat.mul_comm n]
    omega
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  exact_mod_cast hh

theorem separation (l b : ℝ) (hl : l < 15194665/10000000)
    (hb : 1519467/1000000 < b) : l < b := by linarith

#print axioms eigen_upper
#print axioms support_bound
#print axioms upper_round
#print axioms separation
end Certificate

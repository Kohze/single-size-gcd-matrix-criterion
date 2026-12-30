import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

noncomputable section
namespace Grid
open Real Set Finset

/-- Sorting two parallel pairs increases the bilinear pairing. -/
theorem compress_pair (a b c d t : ℝ) (ht : t ≤ 1) :
    a*c+b*d+t*(a*d+b*c) ≤
    max a b*max c d + min a b*min c d + t*(max a b*min c d+min a b*max c d) := by
  rcases le_total a b with h | h <;> rcases le_total c d with k | k
  · rw [max_eq_right h,min_eq_left h,max_eq_right k,min_eq_left k]
    exact le_of_eq (by ring)
  · rw [max_eq_right h,min_eq_left h,max_eq_left k,min_eq_right k]
    linarith [mul_nonneg (mul_nonneg (sub_nonneg.mpr h) (sub_nonneg.mpr k)) (sub_nonneg.mpr ht)]
  · rw [max_eq_left h,min_eq_right h,max_eq_right k,min_eq_left k]
    linarith [mul_nonneg (mul_nonneg (sub_nonneg.mpr h) (sub_nonneg.mpr k)) (sub_nonneg.mpr ht)]
  · rw [max_eq_left h,min_eq_right h,max_eq_left k,min_eq_right k]

theorem fourth_spacing (m : ℝ) (hm : 1 ≤ m) :
    (m+1)^4-m^4 ≤ 15*m^3 := by
  have h0 : 0 ≤ m := by linarith
  have h1 := mul_le_mul_of_nonneg_right hm h0
  have h2 := mul_le_mul_of_nonneg_right hm (sq_nonneg m)
  linarith

theorem quadratic_loss (g : ℝ → ℝ) (a b h y n C : ℝ) 
    (hs : ‖b-a‖ ≤ C*y*|h|/n)
    (hd : ∀ t ∈ Set.uIcc a b, DifferentiableAt ℝ g t)
    (hb : ∀ t ∈ Set.uIcc a b, ‖deriv g t‖ ≤ |h|) :
    g b-g a ≤ C*y*h^2/n := by
  have hh := Convex.norm_image_sub_le_of_norm_deriv_le
    (f := g) (fun t h => hd t h) (fun t h => hb t h)
    (convex_uIcc a b) (Set.left_mem_uIcc) (Set.right_mem_uIcc)
  have he := mul_le_mul_of_nonneg_left hs (abs_nonneg h)
  calc
    _ ≤ ‖g b-g a‖ := by rw [Real.norm_eq_abs]; exact le_abs_self _
    _ ≤ |h| * ‖b-a‖ := hh
    _ ≤ |h| * (C*y*|h|/n) := he
    _ = _ := by
      rw [← mul_div_assoc, show |h| * (C*y*|h|)=C*y*|h|^2 by ring,sq_abs]

theorem negative_grid (A F B R C g y L U gap err : ℝ)
    (ha : A ≤ C+F+y*L+err) (hg : B+y*L-g ≤ gap)
    (hu : U=F-B-R) :
    A-g-(C+R) ≤ U+err+gap := by linarith

theorem positive_grid (A F B R C g gp y L U gap err : ℝ)
    (ha : C+gp-err ≤ A) (hg : F+y*L-gp ≤ gap) (hg0 : g ≤ B+y*L)
    (hu : U=F-B-R) :
    U-err-gap ≤ A-g-(C+R) := by linarith

theorem squared_ratio (h g : ℝ) (hh : 0 ≤ h) :
    h^2*(1/4+g^2) ≤ (max (1/2) h)^2*(h^2+g^2) := by
  rcases le_total (1/2:ℝ) h with h1|h1
  · rw [max_eq_right h1]
    have hb : 1/4 ≤ h^2 := by nlinarith
    exact mul_le_mul_of_nonneg_left (by linarith) (sq_nonneg _)
  · rw [max_eq_left h1]
    have hb : h^2 ≤ 1/4 := by nlinarith
    linarith [mul_le_mul_of_nonneg_right hb (sq_nonneg g)]

theorem full_margin (h C B : ℝ) (hh : h ≤ 43/2) (hc : C ≤ 462/10000)
    (hb : 0 < B) : B*max (1/2) h*C < B := by
  have hv : max (1/2) h ≤ 43/2 := max_le (by norm_num) hh
  have hp : 0 ≤ max (1/2) h := le_trans (by norm_num) (le_max_left _ _)
  have h1 := mul_le_mul_of_nonneg_left hc hp
  have h2 : max (1/2) h*C < 1 := by linarith
  rw [mul_assoc]
  exact mul_lt_of_lt_one_right hb h2

#print axioms compress_pair
#print axioms fourth_spacing
#print axioms quadratic_loss
#print axioms negative_grid
#print axioms positive_grid
#print axioms squared_ratio
#print axioms full_margin
end Grid

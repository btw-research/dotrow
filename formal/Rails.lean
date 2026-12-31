import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

/-!
Certificates for two symmetric lanes. D is the largest horizontal deficit.
Four times the optimum squared movement at gap z is c² + D² - z².
A supporting line from a longest path gives a global optimality test.
-/

namespace DotRow.Rails

/-- Swapping a crossed matching cannot increase its horizontal bound. -/
theorem uncross {a b x y r : ℝ} (hab : a ≤ b) (hxy : x ≤ y)
    (hay : |a-y| ≤ r) (hbx : |b-x| ≤ r) : |a-x| ≤ r ∧ |b-y| ≤ r := by
  rw [abs_le] at hay hbx
  simp only [abs_le]
  constructor <;> constructor <;> linarith

theorem min_gap {a b c z h p q : ℝ} (hab : a ≤ b)
    (identity : z^2+4*h^2 = c^2) (hp : p = h ∨ p = -h) (hq : q = h ∨ q = -h)
    (away : c^2 ≤ (b-a)^2 + (p-q)^2) : z ≤ b-a := by
  have e : (p-q)^2 ≤ 4*h^2 := by
    rcases hp with hp|hp <;> rcases hq with hq|hq <;> rw [hp,hq] <;> nlinarith [sq_nonneg h]
  nlinarith

/-- In any three consecutive places two marks share a lane. -/
theorem skip_gap {a b d c h p q r : ℝ}
    (ab : a ≤ b) (bd : b ≤ d)
    (hp : p = h ∨ p = -h) (hq : q = h ∨ q = -h) (hr : r = h ∨ r = -h)
    (pq : c^2 ≤ (b-a)^2+(p-q)^2) (qr : c^2 ≤ (d-b)^2+(q-r)^2)
    (pr : c^2 ≤ (d-a)^2+(p-r)^2) : c ≤ d-a := by
  have tied : p=q ∨ q=r ∨ p=r := by
    rcases hp with hp|hp <;> rcases hq with hq|hq <;> rcases hr with hr|hr <;>
      simp [hp,hq,hr]
  rcases tied with e|e|e
  · rw [e] at pq
    have : c ≤ b-a := by nlinarith
    linarith
  · rw [e] at qr
    have : c ≤ d-b := by nlinarith
    linarith
  · rw [e] at pr
    nlinarith

theorem adjacent {a b c z h : ℝ} (hz : 0 ≤ z) (gap : z ≤ b-a)
    (identity : z^2+4*h^2 = c^2) :
    c^2 ≤ (b-a)^2+(h-(-h))^2 := by nlinarith

theorem nonadjacent {a b c p q : ℝ} (hc : 0 ≤ c) (gap : c ≤ b-a) :
    c^2 ≤ (b-a)^2+(p-q)^2 := by nlinarith [sq_nonneg (p-q)]

/-- Any path of required horizontal gaps gives a lower bound. -/
theorem path_cost {a b x y T r : ℝ} (left : |x-a| ≤ r)
    (right : |y-b| ≤ r) (gap : T ≤ y-x) : T - (b-a) ≤ 2*r := by
  rw [abs_le] at left right
  linarith

/-- A schedule with delays between 0 and D can be centered. -/
theorem balance {a y D : ℝ} (low : 0 ≤ y-a) (high : y-a ≤ D) :
    |(y-D/2)-a| ≤ D/2 := by
  rw [abs_le]
  constructor <;> linarith

theorem gap_after_shifting (a b D : ℝ) : (b-D/2)-(a-D/2)=b-a := by ring

theorem upper_support {D E z w m : ℝ} (hD : 0 ≤ D) (hz : z ≤ w)
    (hm : 1 ≤ m) (rise : z ≤ m*D) (support : D+m*(w-z) ≤ E) :
    D^2-z^2 ≤ E^2-w^2 := by
  have hn : 0 ≤ m*(w-z) := mul_nonneg (by linarith) (sub_nonneg.mpr hz)
  have hs : (D+m*(w-z))^2 ≤ E^2 := by nlinarith
  have h₁ := mul_nonneg (sub_nonneg.mpr rise) (sub_nonneg.mpr hz)
  have h₂ := mul_nonneg (show 0 ≤ m^2-1 by nlinarith) (sq_nonneg (w-z))
  nlinarith only [hs,h₁,h₂]

theorem lower_support {D E z w m : ℝ} (hD : 0 ≤ D) (hw : 0 ≤ w)
    (hz : w ≤ z) (hm : m = 0 ∨ 1 ≤ m)
    (fall : m*D ≤ z) (support : D+m*(w-z) ≤ E) :
    D^2-z^2 ≤ E^2-w^2 := by
  rcases hm with rfl|hm
  · nlinarith
  by_cases h : m*(z-w) ≤ D
  · have hs : (D-m*(z-w))^2 ≤ E^2 := by nlinarith
    have h₁ := mul_nonneg (sub_nonneg.mpr fall) (sub_nonneg.mpr hz)
    have h₂ := mul_nonneg (show 0 ≤ m^2-1 by nlinarith) (sq_nonneg (z-w))
    nlinarith only [hs,h₁,h₂]
  · have h₁ := mul_nonneg hD (show 0 ≤ m*(z-w)-D by linarith)
    have h₂ := mul_nonneg (sub_nonneg.mpr fall) (sub_nonneg.mpr hz)
    have h₃ := mul_nonneg hw (sub_nonneg.mpr hz)
    nlinarith only [h₁,h₂,h₃,sq_nonneg E]

theorem optimal {D E c z w m n : ℝ} (hD : 0 ≤ D) (hw : 0 ≤ w) (hwc : w ≤ c)
    (hm : m = 0 ∨ 1 ≤ m) (left : z = 0 ∨ m*D ≤ z)
    (right : z = c ∨ 1 ≤ n ∧ z ≤ n*D)
    (ls : D+m*(w-z) ≤ E) (rs : D+n*(w-z) ≤ E) :
    (c^2+D^2-z^2)/4 ≤ (c^2+E^2-w^2)/4 := by
  rcases lt_trichotomy w z with h|h|h
  · rcases left with he|hf
    · linarith
    · linarith [lower_support hD hw h.le hm hf ls]
  · rw [h] at ls ⊢
    nlinarith
  · rcases right with he|⟨hn,hr⟩
    · linarith
    · linarith [upper_support hD h.le hn hr rs]

/-- No two locations in a radius-r disk about a common anchor can be farther
    apart than 2r. Combine with any attaining placement, even on two lanes. -/
theorem tied_anchor {a b p q r c : ℝ} (hr : 0 ≤ r)
    (ha : a^2+p^2 ≤ r^2) (hb : b^2+q^2 ≤ r^2)
    (sep : c^2 ≤ (a-b)^2+(p-q)^2) : c ≤ 2*r := by
  nlinarith [sq_nonneg (a+b),sq_nonneg (p+q)]

/-- Slopes of globally supporting lines at a sample gap. -/
def Support (f : ℝ → ℝ) (z m : ℝ) : Prop :=
  ∀ w, f z + m*(w-z) ≤ f w

theorem constant_support (z c : ℝ) : Support (fun _ => c) z 0 := by
  intro w
  simp

theorem step_support {f : ℝ → ℝ} {z m : ℝ} (hf : Support f z m) (gap : ℝ) :
    Support (fun w => f w + (w-gap)) z (m+1) := by
  intro w
  dsimp only
  linarith [hf w]

theorem skip_support {f : ℝ → ℝ} {z m : ℝ} (hf : Support f z m) (c gap : ℝ) :
    Support (fun w => f w + (c-gap)) z m := by
  intro w
  dsimp only
  linarith [hf w]

theorem active_support {f g : ℝ → ℝ} {z m : ℝ}
    (hf : Support f z m) (winner : g z ≤ f z) :
    Support (fun w => max (f w) (g w)) z m := by
  intro w
  dsimp only
  rw [max_eq_left winner]
  exact le_trans (hf w) (le_max_left _ _)

theorem optimum_at_gap {f : ℝ → ℝ} {c z m n : ℝ} (hD : 0 ≤ f z)
    (hm : m = 0 ∨ 1 ≤ m) (left : z = 0 ∨ m*f z ≤ z)
    (right : z = c ∨ 1 ≤ n ∧ z ≤ n*f z)
    (ls : Support f z m) (rs : Support f z n)
    {w : ℝ} (hw : 0 ≤ w) (hwc : w ≤ c) :
    (c^2 + (f z)^2 - z^2)/4 ≤ (c^2 + (f w)^2 - w^2)/4 :=
  optimal hD hw hwc hm left right (ls w) (rs w)

/-- At a half-diameter budget the horizontal drift at gap z is at most
z/2. For a block of 2k steps, bound its span by both path types. -/
theorem half_even {k c z span : ℝ} (hk : 1 ≤ k)
    (steps : 2*k*z ≤ span+z) (skips : k*c ≤ span+z) :
    (2*k-1)*c/2 ≤ span := by
  by_cases hz : z ≤ c/2
  · linarith
  · have hm : 0 ≤ (2*k-1)*(z-c/2) :=
      mul_nonneg (by linarith) (by linarith)
    linarith

/-- For an odd number of steps the last single step cancels the drift. -/
theorem half_odd {k c z span : ℝ} (path : k*c+z ≤ span+z) :
    k*c ≤ span := by
  linarith

/-- At gap c/2 a block meeting the span condition has enough space
after the two endpoint shifts. -/
theorem half_fit {r c span : ℝ} (h : (r-1)*c/2 ≤ span) :
    r*(c/2) ≤ span+c/2 := by
  linarith

/-- Anchors at -a, 0 and a, with no row restriction. The middle center
moves to (x,y). If r ≤ c, the triangle inequality puts that center at
distance at least c-r from each outer anchor. -/
theorem triple_bound {a c r x y : ℝ}
    (mid : x^2+y^2 ≤ r^2)
    (left : (c-r)^2 ≤ (x+a)^2+y^2)
    (right : (c-r)^2 ≤ (x-a)^2+y^2) :
    c^2-a^2 ≤ 2*c*r := by
  nlinarith

/-- A necessary affine inequality for two freely moving centers at
anchors 0 and d. A failed chain of such inequalities can rule out a
movement budget without choosing any rows or assuming a drawing order. -/
theorem free_pair {d c R u v p q t A : ℝ} (ht : 0 < t)
    (first : u^2+p^2 ≤ R^2) (second : v^2+q^2 ≤ R^2)
    (clear : c^2 ≤ (d+v-u)^2+(q-p)^2) :
    t*c^2 ≤ t*d^2+(t+1)^2*R^2+A^2-2*t*(d+A)*u+2*(t*d-A)*v := by
  have a := mul_le_mul_of_nonneg_left first (show 0 ≤ t*(t+1) by positivity)
  have b := mul_le_mul_of_nonneg_left second (show 0 ≤ t+1 by positivity)
  have e := mul_le_mul_of_nonneg_left clear ht.le
  linarith only [a, b, e, sq_nonneg (t*p+q), sq_nonneg (t*u+v-A)]

end DotRow.Rails

import Init.Data.Nat.Bitwise.Lemmas
import Init.Omega

namespace Fp5

-- Constants and mask transcribed from MuncleUscles/pq-evm-blueprints
-- 228432a314d98b8da7e27be35ec46505bfd7c094
-- baselines/evm-leanpcs-verifier/contracts/LeanPcs8288Verifier.sol
-- (MIT, pq-evm-blueprints baseline contributors).
abbrev P : Nat := 2130706433
abbrev B : Nat := 2^32
abbrev U : Nat := 2^256
abbrev D : Nat := 0x00ffffff
def bias5 : Nat := 0x00000000000000000000000000ffffff00ffffff00ffffff00ffffff00ffffff
def sign5 : Nat := 0x0000000000000000000000008000000080000000800000008000000080000000

def lane (w j : Nat) : Nat := w / B^j % B
def mask (w : Nat) : Nat := (w &&& sign5) ||| (((w + bias5) % U) &&& sign5)

private theorem sign_support (i : Nat) :
    sign5.testBit i = true ↔ ∃ j < 5, i = 32*j+31 := by
  have hs : sign5 = (2^31 ||| 2^63 ||| 2^95 ||| 2^127 ||| 2^159) := by decide
  rw [hs]
  simp only [Nat.testBit_or, Nat.testBit_two_pow, Bool.or_eq_true, decide_eq_true_eq]
  constructor
  · intro h
    rcases h with (((h | h) | h) | h) | h
    · exact ⟨0, by decide, by omega⟩
    · exact ⟨1, by decide, by omega⟩
    · exact ⟨2, by decide, by omega⟩
    · exact ⟨3, by decide, by omega⟩
    · exact ⟨4, by decide, by omega⟩
  · rintro ⟨j, hj, hi⟩
    omega

private theorem masked_zero (w : Nat) :
    w &&& sign5 = 0 ↔ ∀ j < 5, w.testBit (32*j+31) = false := by
  rw [Nat.eq_iff_testBit_eq]
  simp only [Nat.testBit_and, Nat.zero_testBit]
  constructor
  · intro h j hj
    have hs := (sign_support _).2 ⟨j, hj, rfl⟩
    simpa [hs] using h (32*j+31)
  · intro h i
    cases hs : sign5.testBit i
    · simp
    · obtain ⟨j, hj, rfl⟩ := (sign_support i).1 hs
      simp [h j hj]

private theorem lane_sign (w j : Nat) :
    w.testBit (32*j+31) = false ↔ lane w j < 2^31 := by
  have hp : B^j = 2^(32*j) := by rw [Nat.pow_mul]
  have hb : (lane w j).testBit 31 = w.testBit (32*j+31) := by
    unfold lane
    rw [Nat.testBit_mod_two_pow, hp, Nat.testBit_div_two_pow]
    simp [Nat.add_comm]
  rw [← hb]
  constructor
  · intro h
    have hlt : lane w j < 2^32 := Nat.mod_lt _ (by decide)
    by_cases hn : lane w j < 2^31
    · exact hn
    · have htrue : (lane w j).testBit 31 = true :=
        Nat.testBit_of_two_pow_le_and_two_pow_add_one_gt (by omega) hlt
      simp [h] at htrue
  · exact Nat.testBit_lt_two_pow

private theorem lane_succ (w j : Nat) : lane w (j+1) = lane (w / B) j := by
  simp only [lane, Nat.div_div_eq_div_mul, Nat.pow_succ']

private def repeatBias : Nat → Nat
  | 0 => 0
  | n+1 => D + B * repeatBias n

-- Low sign bits clear imply that bias addition can be divided lane by lane.
private theorem lane_bias (n w : Nat)
    (h : ∀ j < n, lane w j < 2^31) (j : Nat) (hj : j < n) :
    lane (w + repeatBias n) j = lane w j + D := by
  induction n generalizing w j with
  | zero => omega
  | succ n ih =>
    have h0 : w % B < 2^31 := by simpa [lane] using h 0 (by omega)
    have hcarry : w % B + D < B := by
      simp only [B, D] at *
      omega
    have he : w + repeatBias (n+1) = (w % B + D) + B * (w / B + repeatBias n) := by
      have hw := Nat.mod_add_div w B
      simp only [repeatBias, Nat.mul_add, B, D] at *
      omega
    cases j with
    | zero =>
      simp only [he, lane, Nat.pow_zero, Nat.div_one, Nat.add_mul_mod_self_left]
      exact Nat.mod_eq_of_lt hcarry
    | succ j =>
      rw [lane_succ, he, Nat.add_mul_div_left _ _ (by decide),
        Nat.div_eq_of_lt hcarry, Nat.zero_add, lane_succ]
      exact ih (w / B) (fun k hk => lane_succ w k ▸ h (k+1) (by omega)) j (by omega)

theorem mask_iff (w : Nat) : mask w = 0 ↔ ∀ j < 5, lane w j < P := by
  have hb : bias5 = repeatBias 5 := by decide
  rw [mask, Nat.or_eq_zero_iff, masked_zero, masked_zero]
  have wrapped (j : Nat) (hj : j < 5) :
      ((w+bias5)%U).testBit (32*j+31) = (w+bias5).testBit (32*j+31) := by
    unfold U
    rw [Nat.testBit_mod_two_pow]
    have hi : 32*j+31 < 256 := by omega
    simp [hi]
  constructor
  · rintro ⟨raw, biased⟩ j hj
    have h k hk := (lane_sign w k).1 (raw k hk)
    have ht := biased j hj
    rw [wrapped j hj, lane_sign, hb, lane_bias 5 w h j hj] at ht
    simp only [P, D] at *
    omega
  · intro canonical
    have h (j : Nat) (hj : j < 5) : lane w j < 2^31 := by
      have := canonical j hj
      simp only [P] at *
      omega
    refine ⟨fun j hj => (lane_sign w j).2 (h j hj), ?_⟩
    intro j hj
    rw [wrapped j hj, lane_sign, hb, lane_bias 5 w h j hj]
    have := canonical j hj
    simp only [P, D] at *
    omega

theorem fp5_mask_iff (u : Nat) :
    mask (u >>> 96) = 0 ↔ ∀ j < 5, lane (u / 2^96) j < P := by
  rw [Nat.shiftRight_eq_div_pow]
  exact mask_iff _

end Fp5

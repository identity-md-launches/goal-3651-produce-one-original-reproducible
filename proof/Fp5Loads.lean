import Fp5Lanes

namespace Fp5

abbrev Bytes := Nat → UInt8

def calldata (a : List UInt8) : Bytes := fun i => a[i]?.getD 0

def be (bytes : Bytes) (ptr n : Nat) : Nat :=
  Nat.rec (motive := fun _ => Nat → Nat)
    (fun _ => 0)
    (fun i tail p => (bytes p).toNat * 256^i + tail (p+1))
    n ptr

@[simp] theorem be_zero (bytes : Bytes) (ptr : Nat) : be bytes ptr 0 = 0 := rfl

theorem be_succ (bytes : Bytes) (ptr n : Nat) :
    be bytes ptr (n+1) = (bytes ptr).toNat * 256^n + be bytes (ptr+1) n := rfl

theorem be_congr (x y : Bytes) (ptr n : Nat)
    (h : ∀ i, ptr ≤ i → i < ptr+n → x i = y i) : be x ptr n = be y ptr n := by
  induction n generalizing ptr with
  | zero => rfl
  | succ n ih =>
    rw [be_succ, be_succ, h ptr (by omega) (by omega), ih (ptr+1)]
    intro i hl hr
    exact h i (by omega) (by omega)

theorem be_bound (bytes : Bytes) (ptr n : Nat) : be bytes ptr n < 256^n := by
  induction n generalizing ptr with
  | zero => simp
  | succ n ih =>
    have hbyte : (bytes ptr).toNat + 1 ≤ 256 := (bytes ptr).toFin.isLt
    have h := ih (ptr+1)
    calc
      be bytes ptr (n+1) < ((bytes ptr).toNat + 1) * 256^n := by
        rw [be_succ, Nat.add_mul, Nat.one_mul]
        omega
      _ ≤ 256 * 256^n := Nat.mul_le_mul_right _ hbyte
      _ = 256^(n+1) := (Nat.pow_succ' ..).symm

theorem be_split (bytes : Bytes) (ptr m n : Nat) :
    be bytes ptr (m+n) = be bytes ptr m * 256^n + be bytes (ptr+m) n := by
  induction m generalizing ptr with
  | zero => simp
  | succ m ih =>
    rw [show m+1+n = (m+n)+1 by omega, be_succ, be_succ, ih (ptr+1),
      Nat.pow_add, ← Nat.mul_assoc, Nat.add_mul, Nat.add_assoc]
    simp only [Nat.add_assoc, Nat.add_comm 1 m]

-- SHR(96, CALLDATALOAD/ MLOAD) at the pinned Solidity source extracts the
-- first 20 bytes, even if the last 12 bytes differ. See Fp5Lanes for the pin.
def loadWord (bytes : Bytes) (ptr : Nat) : Nat := be bytes ptr 32 >>> 96

theorem loadWord_eq (bytes : Bytes) (ptr : Nat) : loadWord bytes ptr = be bytes ptr 20 := by
  have h := be_bound bytes (ptr+20) 12
  unfold loadWord
  rw [Nat.shiftRight_eq_div_pow, show 32 = 20+12 by decide, be_split,
    show (2:Nat)^96 = 256^12 by decide, Nat.add_comm,
    Nat.add_mul_div_right _ _ (by decide), Nat.div_eq_of_lt h, Nat.zero_add]

theorem loadWord_congr (x y : Bytes) (ptr : Nat)
    (h : ∀ i, ptr ≤ i → i < ptr+20 → x i = y i) :
    loadWord x ptr = loadWord y ptr := by
  simpa only [loadWord_eq] using be_congr x y ptr 20 h

theorem lane_be (bytes : Bytes) (ptr j : Nat) (hj : j < 5) :
    lane (be bytes ptr 20) j = be bytes (ptr+(16-4*j)) 4 := by
  let pre := 16-4*j
  let post := 4*j
  have hlen : 20 = (pre+4)+post := by dsimp [pre, post]; omega
  have hradix : B^j = 256^post := by
    change (2^32)^j = (256:Nat)^(4*j)
    rw [Nat.pow_mul]
  have hpost := be_bound bytes (ptr+(pre+4)) post
  have hlimb : be bytes (ptr+pre) 4 < B := be_bound bytes (ptr+pre) 4
  unfold lane
  rw [hradix, hlen, be_split bytes ptr (pre+4) post, Nat.add_comm,
    Nat.add_mul_div_right _ _ (Nat.pow_pos (by decide)), Nat.div_eq_of_lt hpost, Nat.zero_add,
    be_split bytes ptr pre 4, Nat.add_comm, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt hlimb]

def copyBytes (mem src : Bytes) (dst start count : Nat) : Bytes :=
  fun i => if dst ≤ i ∧ i < dst+count then src (start+(i-dst)) else mem i

def storeWord (mem : Bytes) (dst word : Nat) : Bytes :=
  fun i => if dst ≤ i ∧ i < dst+32
           then UInt8.ofNat (word / 256^(31-(i-dst)))
           else mem i

theorem storeWord_outside (mem : Bytes) (dst word i : Nat)
    (h : i < dst ∨ dst+32 ≤ i) : storeWord mem dst word i = mem i := by
  unfold storeWord
  split
  · omega
  · rfl

theorem loadWord_copy (mem src : Bytes) (dst start count off : Nat)
    (h : off+20 ≤ count) :
    loadWord (copyBytes mem src dst start count) (dst+off) = be src (start+off) 20 := by
  rw [loadWord_eq]
  let translated : Bytes := fun i => src (start+(i-dst))
  have hmem : be (copyBytes mem src dst start count) (dst+off) 20 =
      be translated (dst+off) 20 := by
    apply be_congr
    intro i hlo hhi
    have hin : dst ≤ i ∧ i < dst+count := by omega
    simp [copyBytes, hin, translated]
  rw [hmem]
  have translate (p n : Nat) (hp : dst ≤ p) :
      be translated p n = be src (start+(p-dst)) n := by
    induction n generalizing p with
    | zero => rfl
    | succ n ih =>
      rw [be_succ, be_succ, ih (p+1) (by omega)]
      have he : start+(p+1-dst) = start+(p-dst)+1 := by omega
      simp only [translated, he]
  simpa using translate (dst+off) 20 (by omega)


theorem decode_be_byte (data : Bytes) (ptr n j : Nat) (hj : j < n) :
    UInt8.ofNat (be data ptr n / 256^(n-1-j)) = data (ptr+j) := by
  let post := n-1-j
  have hn : n = (j+1)+post := by dsimp [post]; omega
  have hpost := be_bound data (ptr+(j+1)) post
  change UInt8.ofNat (be data ptr n / 256^post) = data (ptr+j)
  have hword : be data ptr n = be data ptr (j+1) * 256^post + be data (ptr+(j+1)) post :=
    hn ▸ be_split data ptr (j+1) post
  rw [hword, Nat.add_comm, Nat.add_mul_div_right _ _ (Nat.pow_pos (by decide)),
    Nat.div_eq_of_lt hpost, Nat.zero_add, be_split data ptr j 1]
  apply UInt8.toNat_inj.1
  simp [be_succ, Nat.add_comm]

end Fp5

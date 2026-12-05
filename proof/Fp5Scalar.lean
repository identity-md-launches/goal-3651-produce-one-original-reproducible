import Fp5Loads

namespace Fp5

def canonical (bytes : Bytes) (ptr : Nat) : Prop :=
  ∀ j : Fin 5, be bytes (ptr+(16-4*j.val)) 4 < P

theorem word_canonical (bytes : Bytes) (ptr : Nat) :
    mask (be bytes ptr 20) = 0 ↔ canonical bytes ptr := by
  rw [mask_iff]
  unfold canonical
  exact ⟨fun h j => lane_be bytes ptr j.val j.isLt ▸ h j.val j.isLt,
         fun h j hj => (lane_be bytes ptr j hj).symm ▸ h ⟨j, hj⟩⟩

instance (bytes : Bytes) (ptr : Nat) : Decidable (canonical bytes ptr) :=
  Nat.decidableForallFin (fun j : Fin 5 => be bytes (ptr+(16-4*j.val)) 4 < P)

-- Pinned readFp5 (w, nextPtr, good); both unassigned returns start at zero.
def readFp5 (a : List UInt8) (ptr endPtr : Nat) : Nat × Nat × Nat :=
  let nextPtr := (ptr+20) % U
  if nextPtr > endPtr then (0, nextPtr, 0)
  else
    let w := loadWord (calldata a) ptr
    (w, nextPtr, if mask w = 0 then 1 else 0)

def referenceRead (bytes : Bytes) (ptr endPtr : Nat) : Nat × Nat × Nat :=
  if ptr+20 > endPtr then (0, ptr+20, 0)
  else (be bytes ptr 20, ptr+20, if canonical bytes ptr then 1 else 0)

theorem readFp5_spec (a : List UInt8) (ptr endPtr : Nat) (hwrap : ptr+20 < U) :
    readFp5 a ptr endPtr = referenceRead (calldata a) ptr endPtr := by
  simp only [readFp5, referenceRead, Nat.mod_eq_of_lt hwrap, loadWord_eq, word_canonical]

theorem readFp5_suffix (a b : List UInt8) (ptr endPtr : Nat) (hwrap : ptr+20 < U)
    (h : ∀ i, ptr ≤ i → i < ptr+20 → calldata a i = calldata b i) :
    readFp5 a ptr endPtr = readFp5 b ptr endPtr := by
  simp only [readFp5, Nat.mod_eq_of_lt hwrap, loadWord_congr _ _ _ h]

end Fp5

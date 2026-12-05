import Fp5Certificate

namespace Fp5

-- Non-vacuity witness for Fp5.fp5_parser_certificate (finding F05).
-- Input: ptr = 0, endPtr = 20*N, N*20 zero calldata bytes, q = 0, zero memory.

def zeroSetup : Setup := ⟨0, 0, 0, 0, 0⟩

def zeroMemory : Bytes := fun _ => 0

def zeroCalldata (b : Block) : List UInt8 := List.replicate b.bytes 0

-- Every BlockContract hypothesis holds, the pass condition holds, and parseBlock succeeds.
def BlockWitness (b : Block) (setup : Setup) (mem : Bytes) (a : List UInt8)
    (ptr endPtr : Nat) : Prop :=
  setup.q < 56 ∧ ptr ≤ endPtr ∧ endPtr ≤ a.length ∧ a.length < U ∧ ptr+b.bytes < U ∧
    ptr+b.bytes ≤ endPtr ∧ (∀ s : Fin b.count, canonical (calldata a) (ptr+20*s.val)) ∧
    (parseBlock b setup mem a ptr endPtr).isSome = true

def ParserWitness : Prop :=
  Block.leaf.count = 16 ∧ Block.productionCoefficients.count = 64 ∧
    BlockWitness Block.leaf zeroSetup zeroMemory (zeroCalldata Block.leaf) 0 320 ∧
    BlockWitness Block.productionCoefficients zeroSetup zeroMemory
      (zeroCalldata Block.productionCoefficients) 0 1280

theorem calldata_replicate_zero (n i : Nat) : calldata (List.replicate n 0) i = 0 := by
  unfold calldata
  by_cases h : i < n
  · simp [h]
  · simp [h]

theorem be_zero_bytes (n ptr : Nat) : be (fun _ => (0 : UInt8)) ptr n = 0 := by
  induction n generalizing ptr with
  | zero => rfl
  | succ n ih => rw [be_succ, ih]; simp

theorem zero_canonical (n ptr : Nat) : canonical (calldata (List.replicate n 0)) ptr := by
  intro j
  have hc : calldata (List.replicate n 0) = fun _ => (0 : UInt8) :=
    funext (calldata_replicate_zero n)
  rw [hc, be_zero_bytes]
  decide

theorem Block.bytes_le (b : Block) : b.bytes ≤ 1280 := by
  revert b
  decide

theorem zero_block_witness (b : Block) :
    BlockWitness b zeroSetup zeroMemory (zeroCalldata b) 0 b.bytes := by
  have hb := b.bytes_le
  have hlen : (zeroCalldata b).length = b.bytes := List.length_replicate ..
  have hwrap : 0+b.bytes < U := by unfold U; omega
  have hcan : ∀ s : Fin b.count, canonical (calldata (zeroCalldata b)) (0+20*s.val) :=
    fun _ => zero_canonical _ _
  refine ⟨by decide, Nat.zero_le _, by omega, by unfold U; omega, hwrap,
    by omega, hcan, ?_⟩
  exact (parseBlock_pass b zeroSetup zeroMemory (zeroCalldata b) 0 b.bytes hwrap).2
    ⟨by omega, hcan⟩

theorem parser_witness : ParserWitness :=
  ⟨rfl, rfl, zero_block_witness Block.leaf, zero_block_witness Block.productionCoefficients⟩

theorem fp5_parser_with_witness :
    (MaskContract ∧ ReadContract ∧ BlockContract) ∧ ParserWitness :=
  ⟨fp5_parser_certificate, parser_witness⟩

end Fp5

#check @Fp5.fp5_parser_with_witness
#print axioms Fp5.fp5_parser_with_witness

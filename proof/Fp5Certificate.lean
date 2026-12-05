import Fp5Blocks

namespace Fp5

def MaskContract : Prop :=
  ∀ u : Nat, u < U → (mask (u >>> 96) = 0 ↔ ∀ j < 5, lane (u / 2^96) j < P)

def ReadContract : Prop :=
  ∀ (a : List UInt8) (ptr endPtr : Nat),
    ptr ≤ endPtr → endPtr ≤ a.length → a.length < U → ptr+20 < U →
    readFp5 a ptr endPtr = referenceRead (calldata a) ptr endPtr ∧
    ∀ b : List UInt8,
      (∀ i, ptr ≤ i → i < ptr+20 → calldata a i = calldata b i) →
      readFp5 a ptr endPtr = readFp5 b ptr endPtr

def BlockContract : Prop :=
  ∀ (b : Block) (setup : Setup) (mem : Bytes) (a : List UInt8) (ptr endPtr : Nat),
    setup.q < 56 → ptr ≤ endPtr → endPtr ≤ a.length → a.length < U → ptr+b.bytes < U →
    ((parseBlock b setup mem a ptr endPtr).isSome = true ↔
      ptr+b.bytes ≤ endPtr ∧ ∀ s : Fin b.count, canonical (calldata a) (ptr+20*s.val)) ∧
    ∀ out, parseBlock b setup mem a ptr endPtr = some out →
      out.nextPtr = ptr+b.bytes ∧
      out.words = (List.range' 0 b.count).map (fun s => be (calldata a) (ptr+20*s) 20) ∧
      ∀ s < b.count, ∀ k < 32, out.memory (b.dst+32*s+k) =
        if k < 12 then 0 else calldata a (ptr+20*s+(k-12))

theorem fp5_parser_certificate : MaskContract ∧ ReadContract ∧ BlockContract := by
  refine ⟨fun u _ => fp5_mask_iff u, ?_, ?_⟩
  · intro a ptr endPtr _ _ _ hwrap
    exact ⟨readFp5_spec a ptr endPtr hwrap, fun b h => readFp5_suffix a b ptr endPtr hwrap h⟩
  · intro b setup mem a ptr endPtr _ _ _ _ hwrap
    refine ⟨parseBlock_pass b setup mem a ptr endPtr hwrap, ?_⟩
    intro out hout
    obtain ⟨hnext, hwords, hmem⟩ := parseBlock_output b setup mem a ptr endPtr hwrap out hout
    refine ⟨hnext, hwords, ?_⟩
    intro s hs k hk
    rw [hmem s hs k hk]
    by_cases h : k < 12
    · simp [h, leading_store_zero (calldata a) (ptr+20*s) k h]
    · have hpost : 31-k = 20-1-(k-12) := by omega
      simp only [h, ↓reduceIte, hpost]
      exact decode_be_byte (calldata a) (ptr+20*s) 20 (k-12) (by omega)

end Fp5

#print axioms Fp5.fp5_parser_certificate
